"""Disposable synthetic-data checks. No live host, credentials, or mail."""

from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings

from . import tests as workflow
from .models import DiscordAccount, Media, UploadKey
from .quota import shared_total
from .test_discord_bridge import GUILD, MEMBER_KEY, OWNER, OWNER_KEY, PUBLISHER_KEY


@override_settings(
    TOTP_KEY=workflow.FERNET,
    DISCORD_GUILD_ID=GUILD,
    DISCORD_MEMBER_KEY=MEMBER_KEY,
    DISCORD_PUBLISHER_KEY=PUBLISHER_KEY,
    DISCORD_OWNER_ID=OWNER,
    DISCORD_OWNER_KEY=OWNER_KEY,
)
class MockSecurityAudit(TestCase):
    setUp = workflow.WorkflowTests.setUp
    make_member = workflow.WorkflowTests.make_member
    sign_in = workflow.WorkflowTests.sign_in
    png = workflow.WorkflowTests.png
    issue = workflow.WorkflowTests.issue
    upload = workflow.WorkflowTests.upload

    def fixture_upload(self):
        key = self.issue(self.site)
        res = self.upload(key)
        self.assertEqual(res.status_code, 201)
        return key, urlsplit(res.json()["url"]).path, Media.objects.get()

    def test_cross_account_delete_and_unshare_denied(self):
        _, path, media = self.fixture_upload()
        self.site.post(path + "share/")
        bob = Client()
        self.sign_in(bob, self.bob)
        self.assertEqual(bob.post(path + "delete/", {"confirm": "delete"}).status_code, 404)
        self.assertEqual(bob.post(path + "unshare/").status_code, 404)
        media.refresh_from_db()
        self.assertIsNone(media.deleted_at)
        self.assertIsNotNone(media.share_id)

    def test_other_account_cannot_revoke_device(self):
        key, _, _ = self.fixture_upload()
        bob = Client()
        self.sign_in(bob, self.bob)
        bob.post(f"/keys/{UploadKey.objects.get().pk}/revoke/")
        self.assertIsNone(UploadKey.objects.get().revoked_at)
        self.assertEqual(self.upload(key).status_code, 201)

    def test_revoked_device_and_disabled_member_denied(self):
        key, _, _ = self.fixture_upload()
        self.site.post(f"/keys/{UploadKey.objects.get().pk}/revoke/")
        self.assertEqual(self.upload(key).status_code, 401)
        fresh = self.issue(self.site)
        self.alice.user.is_active = False
        self.alice.user.save(update_fields=["is_active"])
        self.assertEqual(self.upload(fresh).status_code, 401)

    def test_non_image_upload_rejected(self):
        key = self.issue(self.site)
        self.assertEqual(
            self.upload(
                key,
                SimpleUploadedFile("sample.png", b"synthetic plain text", content_type="image/png"),
            ).status_code,
            422,
        )
        self.assertEqual(Media.objects.count(), 0)

    def test_failed_member_deletion_retains_storage_accounting(self):
        _, path, media = self.fixture_upload()
        size = media.size
        blob = settings.MEDIA_VAULT / media.private_id
        self.assertTrue(blob.exists())
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            self.site.post(path + "delete/", {"confirm": "delete"})
        self.assertEqual(len(callbacks), 1)
        with patch.object(Path, "unlink", side_effect=PermissionError("simulated disk error")):
            try:
                callbacks[0]()
            except PermissionError:
                pass
        self.assertTrue(blob.exists())
        self.assertEqual(self.site.get(path + "file/").status_code, 404)
        self.assertGreaterEqual(shared_total(), size, "retained blob must remain charged to quota")

    def test_member_service_key_cannot_access_owner_summary(self):
        # Security boundary expectation: a member-scoped service credential
        # must not be sufficient for an owner-only API, even with an owner ID.
        DiscordAccount.objects.create(member=self.owner, discord_id=OWNER)
        response = Client().post(
            "/api/discord/v1/member/host/",
            {"guild_id": GUILD, "user_id": OWNER},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {MEMBER_KEY}",
        )
        self.assertIn(response.status_code, (401, 403), "member service key reached owner summary")

    def test_same_client_login_rate_limit(self):
        c = Client()
        for _ in range(12):
            self.assertEqual(
                c.post(
                    "/login/",
                    {"email": "missing@example.test", "password": "invalid"},
                    REMOTE_ADDR="192.0.2.50",
                ).status_code,
                400,
            )
        self.assertEqual(
            c.post(
                "/login/",
                {"email": "missing@example.test", "password": "invalid"},
                REMOTE_ADDR="192.0.2.50",
            ).status_code,
            429,
        )

    def test_account_login_limit_shared_across_clients(self):
        # Synthetic request objects only; this tests whether the account
        # has an independent throttle beyond the existing client-IP guard.
        c = Client()
        statuses = [
            c.post(
                "/login/",
                {"email": self.alice.user.email, "password": "wrong-test-password"},
                REMOTE_ADDR=f"192.0.2.{i}",
            ).status_code
            for i in range(1, 14)
        ]
        self.assertIn(429, statuses, "account did not receive independent throttling")

    def test_verification_email_cooldown_across_clients(self):
        from django.core import mail

        pending = self.make_member("pending@example.test")
        pending.verified_on = None
        pending.save(update_fields=["verified_on"])
        c = Client()
        for ip in ("192.0.2.60", "192.0.2.61"):
            self.assertEqual(
                c.post("/resend/", {"email": pending.user.email}, REMOTE_ADDR=ip).status_code, 200
            )
        self.assertEqual(
            len(mail.outbox), 1, "a second verification email was sent within the cooldown interval"
        )

    def test_failed_delete_charges_all_quotas_until_retry(self):
        from io import StringIO

        from django.core.management import call_command
        from django.core.management.base import CommandError

        from .models import VaultRemoval
        from .quota import account_used, pool_total

        token, path, media = self.fixture_upload()
        self.site.post(path + "share/")
        media.refresh_from_db()
        public = f"/s/{media.share_id}/file/"
        blob = settings.MEDIA_VAULT / media.private_id
        self.alice.cap_bytes = media.size
        self.alice.save(update_fields=["cap_bytes"])
        with patch.object(Path, "unlink", side_effect=OSError("synthetic disk failure")):
            with self.captureOnCommitCallbacks(execute=True):
                self.assertEqual(
                    self.site.post(path + "delete/", {"confirm": "delete"}).status_code, 302
                )
            with self.assertRaises(CommandError):
                call_command("retry_vault_removals", apply=True, stdout=StringIO())
        self.assertTrue(blob.exists())
        self.assertTrue(
            VaultRemoval.objects.filter(private_id=media.private_id, owner=self.alice).exists()
        )
        self.assertEqual(self.site.get(path + "file/").status_code, 404)
        self.assertEqual(Client().get(public).status_code, 404)
        self.assertEqual(account_used(self.alice), media.size)
        self.assertEqual(pool_total(False), media.size)
        self.assertEqual(shared_total(), media.size)
        self.assertEqual(self.upload(token).status_code, 507)
        call_command("retry_vault_removals", apply=True, stdout=StringIO())
        self.assertFalse(blob.exists())
        self.assertEqual(account_used(self.alice), 0)
        self.assertEqual(pool_total(False), 0)
        self.assertEqual(shared_total(), 0)
        self.assertEqual(self.upload(token).status_code, 201)

    def test_owner_file_delete_and_admin_delete_retain_correct_pool(self):
        from io import StringIO

        from django.core.management import call_command

        from .models import Audit, VaultRemoval
        from .quota import account_used, pool_total

        admin = Client()
        admin.force_login(self.owner.user)
        session = admin.session
        session["member_version"] = self.owner.session_version
        session["owner_mfa"] = True
        session.save()
        own = Media.objects.create(owner=self.owner, private_id="ownerfixture", size=11)
        member = Media.objects.create(owner=self.alice, private_id="memberfixture", size=12)
        for row in (own, member):
            (settings.MEDIA_VAULT / row.private_id).write_bytes(b"fixture")
        with patch.object(Path, "unlink", side_effect=PermissionError):
            with self.captureOnCommitCallbacks(execute=True):
                self.assertEqual(
                    admin.post(
                        f"/media/{own.private_id}/delete/", {"confirm": "delete"}
                    ).status_code,
                    302,
                )
            with self.captureOnCommitCallbacks(execute=True):
                self.assertEqual(
                    admin.post(
                        f"/admin/media/{member.pk}/delete/",
                        {"reason": "Synthetic test", "confirm": "delete"},
                    ).status_code,
                    302,
                )
        self.assertTrue(VaultRemoval.objects.get(private_id=own.private_id).owner_pool)
        self.assertFalse(VaultRemoval.objects.get(private_id=member.private_id).owner_pool)
        self.assertEqual(account_used(self.owner), 11)
        self.assertEqual(account_used(self.alice), 12)
        self.assertEqual(pool_total(True), 11)
        self.assertEqual(pool_total(False), 12)
        self.assertEqual(shared_total(), 23)
        self.assertTrue(
            Audit.objects.filter(event="owner deleted media", subject=str(member.pk)).exists()
        )
        call_command("retry_vault_removals", apply=True, stdout=StringIO())
        self.assertEqual(shared_total(), 0)

    def test_unlink_success_database_failure_is_retryable(self):
        from io import StringIO

        from django.core.management import call_command
        from django.db import OperationalError

        from .models import VaultRemoval

        _, path, media = self.fixture_upload()
        with patch.object(
            VaultRemoval, "delete", side_effect=OperationalError("synthetic DB error")
        ):
            with self.assertLogs("django.test", level="ERROR"):
                with self.captureOnCommitCallbacks(execute=True):
                    self.assertEqual(
                        self.site.post(path + "delete/", {"confirm": "delete"}).status_code, 302
                    )
        self.assertFalse((settings.MEDIA_VAULT / media.private_id).exists())
        self.assertEqual(shared_total(), media.size)
        call_command("retry_vault_removals", apply=True, stdout=StringIO())
        self.assertEqual(shared_total(), 0)

    def test_purge_preserves_pending_member_removal_without_requeue(self):
        from io import StringIO

        from django.core.management import call_command
        from django.core.management.base import CommandError
        from django.utils import timezone

        from .models import VaultRemoval
        from .quota import pool_total

        _, path, media = self.fixture_upload()
        with patch.object(Path, "unlink", side_effect=PermissionError):
            with self.captureOnCommitCallbacks(execute=True):
                self.site.post(path + "delete/", {"confirm": "delete"})
            self.alice.user.is_active = False
            self.alice.user.save(update_fields=["is_active"])
            self.alice.delete_after = timezone.now()
            self.alice.save(update_fields=["delete_after"])
            with self.assertRaises(CommandError):
                call_command("purge_deleted_members", apply=True, stdout=StringIO())
        record = VaultRemoval.objects.get(private_id=media.private_id)
        self.assertIsNone(record.owner)
        self.assertEqual(pool_total(False), media.size)
        self.assertEqual(shared_total(), media.size)
        call_command("retry_vault_removals", apply=True, stdout=StringIO())
        self.assertEqual(shared_total(), 0)

    def test_account_aliases_share_attempt_budget_and_expire(self):
        import time

        self.alice.handle = "alice-test"
        self.alice.save(update_fields=["handle"])
        c = Client()
        for i in range(12):
            name = "ALICE-TEST" if i % 2 else self.alice.user.email.upper()
            self.assertEqual(
                c.post(
                    "/login/", {"email": name, "password": "wrong"}, REMOTE_ADDR=f"192.0.2.{i + 70}"
                ).status_code,
                400,
            )
        self.assertEqual(
            c.post(
                "/login/",
                {"email": self.alice.user.email, "password": workflow.PASSWORD},
                REMOTE_ADDR="192.0.2.83",
            ).status_code,
            429,
        )
        # Move the limiter clock beyond the retained attempts; OTP uses ordinary wall time.
        future = time.time_ns() + 901 * 1_000_000_000
        with patch("host.security.time.time_ns", return_value=future):
            self.assertEqual(
                c.post(
                    "/login/",
                    {"email": "alice-test", "password": workflow.PASSWORD},
                    REMOTE_ADDR="192.0.2.84",
                ).status_code,
                302,
            )

    def test_owner_mfa_attempts_share_budget_and_expire(self):
        import time

        import pyotp
        from cryptography.fernet import Fernet

        secret = pyotp.random_base32()
        self.owner.encrypted_totp = Fernet(workflow.FERNET).encrypt(secret.encode())
        self.owner.save(update_fields=["encrypted_totp"])
        correct = pyotp.TOTP(secret).now()
        candidate = next(
            f"{i:06d}"
            for i in range(10)
            if all(
                not pyotp.TOTP(secret).verify(
                    f"{i:06d}", for_time=(int(time.time()) // 30 + step) * 30
                )
                for step in (-1, 0, 1)
            )
        )
        c = Client()
        for i in range(5):
            self.assertEqual(
                c.post(
                    "/login/",
                    {
                        "email": self.owner.user.email,
                        "password": workflow.PASSWORD,
                        "otp": candidate,
                    },
                    REMOTE_ADDR=f"192.0.2.{i + 90}",
                ).status_code,
                400,
            )
        self.assertEqual(
            c.post(
                "/login/",
                {"email": self.owner.user.email, "password": workflow.PASSWORD, "otp": correct},
                REMOTE_ADDR="192.0.2.95",
            ).status_code,
            429,
        )
        # Move the limiter clock beyond the retained attempts; OTP uses ordinary wall time.
        future = time.time_ns() + 901 * 1_000_000_000
        with patch("host.security.time.time_ns", return_value=future):
            self.assertEqual(
                c.post(
                    "/login/",
                    {
                        "email": self.owner.user.email,
                        "password": workflow.PASSWORD,
                        "otp": pyotp.TOTP(secret).now(),
                    },
                    REMOTE_ADDR="192.0.2.96",
                ).status_code,
                302,
            )

    def test_verification_resend_generic_response_and_expiry(self):
        from django.core import mail

        from .models import RateBucket

        pending = self.make_member("cooldown@example.test")
        pending.verified_on = None
        pending.save(update_fields=["verified_on"])
        c = Client()
        first = c.post("/resend/", {"email": pending.user.email}, REMOTE_ADDR="192.0.2.100")
        duplicate = c.post(
            "/resend/", {"email": pending.user.email.upper()}, REMOTE_ADDR="192.0.2.101"
        )
        unknown = c.post("/resend/", {"email": "unknown@example.test"}, REMOTE_ADDR="192.0.2.102")
        import re

        def body(response):
            self.assertEqual(response.status_code, 200)
            return re.sub(
                rb'(name="csrfmiddlewaretoken" value=")[^"]+"', rb'\1masked"', response.content
            )

        self.assertEqual(body(first), body(duplicate))
        self.assertEqual(body(first), body(unknown))
        self.assertEqual(len(mail.outbox), 1)
        RateBucket.objects.update(expires=0)
        c.post("/resend/", {"email": pending.user.email}, REMOTE_ADDR="192.0.2.103")
        self.assertEqual(len(mail.outbox), 2)

    def test_owner_scope_requires_independent_key_and_verified_identity(self):
        DiscordAccount.objects.create(member=self.owner, discord_id=OWNER)
        c = Client()

        def request(scope, action, key, actor=OWNER):
            return c.post(
                f"/api/discord/v1/{scope}/{action}/",
                {"guild_id": GUILD, "user_id": actor},
                content_type="application/json",
                HTTP_AUTHORIZATION=f"Bearer {key}",
            )

        for action in ("host", "owner-request", "owner-confirm", "channel"):
            self.assertEqual(request("member", action, MEMBER_KEY).status_code, 403)
            self.assertEqual(request("owner", action, MEMBER_KEY).status_code, 401)
        self.assertEqual(request("owner", "host", OWNER_KEY).status_code, 200)
        self.assertEqual(
            request("owner", "host", OWNER_KEY, actor="123456789012345679").status_code, 403
        )
        self.assertEqual(request("member", "storage", OWNER_KEY).status_code, 401)
        self.assertEqual(request("owner", "storage", OWNER_KEY).status_code, 404)
        with override_settings(DISCORD_OWNER_KEY=""):
            self.assertEqual(request("owner", "host", OWNER_KEY).status_code, 404)
            self.assertEqual(request("member", "storage", MEMBER_KEY).status_code, 200)
        for scope in ("MEMBER", "PUBLISHER", "CONFIG", "APPEAL", "MODERATION"):
            with override_settings(**{f"DISCORD_{scope}_KEY": OWNER_KEY}):
                self.assertEqual(request("owner", "host", OWNER_KEY).status_code, 404)
