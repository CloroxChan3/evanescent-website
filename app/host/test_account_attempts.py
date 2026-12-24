"""Security review regression cases for sliding login/MFA budgets and safe cleanup."""

import tempfile
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, TestCase
from django.utils import timezone

from .account_views import LOGIN_ATTEMPTS, LOGIN_WINDOW
from .models import AccountAttemptWindow, Media, Member, RateBucket, VaultRemoval
from .security import NS_PER_SECOND, claim_account_attempt, clear_account_attempt, digest
from .tests import PASSWORD

BASE_NS = 100_000 * NS_PER_SECOND


class AccountWindowTests(TestCase):
    def claim(self, seconds, kind="login", count=12, identity="synthetic@example.test"):
        with patch("host.security.time.time_ns", return_value=BASE_NS + seconds * NS_PER_SECOND):
            return claim_account_attempt(kind, identity, count, 900)

    def test_strict_sliding_window_releases_only_the_oldest_attempt(self):
        for kind, count in (("login", 12), ("mfa", 5)):
            self.assertIsNotNone(self.claim(0, kind, count).token)
            for _ in range(count - 1):
                self.assertIsNotNone(self.claim(899, kind, count).token)
            blocked = self.claim(899, kind, count)
            self.assertIsNone(blocked.token)
            self.assertEqual(blocked.retry_after, 1)
            self.assertIsNotNone(self.claim(900, kind, count).token)
            denied = self.claim(900, kind, count)
            self.assertIsNone(denied.token)
            self.assertEqual(denied.retry_after, 899)
            # Denied requests do not extend the wait.
            self.assertEqual(self.claim(901, kind, count).retry_after, 898)

    def test_success_only_clears_through_its_own_admission(self):
        first = self.claim(0, count=3)
        successful = self.claim(1, count=3)
        newer = self.claim(2, count=3)
        self.assertIsNotNone(first.token)
        clear_account_attempt("login", "synthetic@example.test", successful.token)
        row = AccountAttemptWindow.objects.get()
        self.assertEqual([entry[1] for entry in row.attempts], [newer.token])
        clear_account_attempt("login", "synthetic@example.test", successful.token)
        self.assertEqual(AccountAttemptWindow.objects.get().attempts, row.attempts)
        self.assertIsNotNone(self.claim(3, count=3).token)
        self.assertIsNotNone(self.claim(4, count=3).token)
        self.assertIsNone(self.claim(5, count=3).token)
        self.assertIsNotNone(self.claim(902, count=3).token)

    def test_optimistic_revision_conflict_fails_closed(self):
        from django.db.models.query import QuerySet

        self.claim(0, count=3)
        original = QuerySet.update

        def conflict(query, **kwargs):
            if query.model is AccountAttemptWindow and "revision" in kwargs:
                return 0
            return original(query, **kwargs)

        with patch.object(QuerySet, "update", conflict):
            denied = self.claim(1, count=3)
        self.assertIsNone(denied.token)
        self.assertEqual(denied.retry_after, 1)
        self.assertEqual(len(AccountAttemptWindow.objects.get().attempts), 1)

    def test_scheduled_cleanup_prunes_only_expired_records(self):
        RateBucket.objects.create(key="expired", expires=99_999)
        RateBucket.objects.create(key="live", expires=100_001)
        AccountAttemptWindow.objects.create(key="expired", expires_ns=BASE_NS - 1)
        AccountAttemptWindow.objects.create(key="live", expires_ns=BASE_NS + 1)
        with patch("host.security.time.time_ns", return_value=BASE_NS):
            call_command("purge_deleted_members", stdout=StringIO())
            self.assertEqual(RateBucket.objects.count(), 2)
            self.assertEqual(AccountAttemptWindow.objects.count(), 2)
            call_command("purge_deleted_members", apply=True, stdout=StringIO())
        self.assertEqual(list(RateBucket.objects.values_list("key", flat=True)), ["live"])
        self.assertEqual(list(AccountAttemptWindow.objects.values_list("key", flat=True)), ["live"])

    def test_login_retry_after_matches_actual_window_and_keeps_generic_form(self):
        c = Client()
        payload = {"email": "generic@example.test", "password": "test-only"}
        with patch("host.account_views.authenticate", return_value=None):
            with patch("host.security.time.time_ns", return_value=BASE_NS):
                for i in range(LOGIN_ATTEMPTS):
                    self.assertEqual(
                        c.post("/login/", payload, REMOTE_ADDR=f"192.0.2.{i + 1}").status_code, 400
                    )
            with patch("host.security.time.time_ns", return_value=BASE_NS + 899 * NS_PER_SECOND):
                blocked = c.post("/login/", payload, REMOTE_ADDR="192.0.2.30")
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(blocked["Retry-After"], "1")
        self.assertContains(blocked, "Too many sign-in attempts", status_code=429)
        self.assertContains(blocked, 'type="password"', status_code=429)
        self.assertNotContains(blocked, "generic@example.test", status_code=429)

    def test_ip_retry_after_matches_fixed_bin(self):
        c = Client()
        with patch("host.security.time.time", return_value=LOGIN_WINDOW * 3 + LOGIN_WINDOW - 1):
            for _ in range(LOGIN_ATTEMPTS):
                self.assertEqual(c.get("/login/", REMOTE_ADDR="192.0.2.60").status_code, 200)
            blocked = c.get("/login/", REMOTE_ADDR="192.0.2.60")
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(blocked["Retry-After"], "1")
        self.assertContains(blocked, 'type="password"', status_code=429)

    def test_initial_mfa_prompt_does_not_consume_code_attempt(self):
        user = get_user_model().objects.create_user(
            username="owner@example.test", password=PASSWORD, is_staff=True
        )
        import pyotp
        from cryptography.fernet import Fernet

        key = Fernet.generate_key()
        member = Member.objects.create(
            user=user,
            verified_on=timezone.now(),
            encrypted_totp=Fernet(key).encrypt(pyotp.random_base32().encode()),
        )
        with self.settings(TOTP_KEY=key):
            response = Client().post("/login/", {"email": user.username, "password": PASSWORD})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            AccountAttemptWindow.objects.filter(
                key=digest("account-rate", f"mfa:{member.pk}")
            ).exists()
        )
        self.assertTrue(
            AccountAttemptWindow.objects.filter(
                key=digest("account-rate", f"login:{user.username}")
            ).exists()
        )

    def test_verification_delivery_failure_still_reserves_cooldown(self):
        user = get_user_model().objects.create_user(
            username="pending@example.test", email="pending@example.test"
        )
        Member.objects.create(user=user)
        c = Client()
        with patch(
            "host.account_views.verify_message", side_effect=OSError("synthetic SMTP failure")
        ) as send:
            with self.assertLogs("host.account_views", level="WARNING"):
                self.assertEqual(
                    c.post("/resend/", {"email": user.email}, REMOTE_ADDR="192.0.2.70").status_code,
                    200,
                )
            self.assertEqual(
                c.post("/resend/", {"email": user.email}, REMOTE_ADDR="192.0.2.71").status_code, 200
            )
            send.assert_called_once_with(user)
        # A genuine retry after the cooldown is allowed, no immediate mail burst.
        RateBucket.objects.filter(key=digest("cooldown", f"verify-resend:{user.pk}")).update(
            expires=0
        )
        with patch("host.account_views.verify_message") as send:
            self.assertEqual(
                c.post("/resend/", {"email": user.email}, REMOTE_ADDR="192.0.2.72").status_code, 200
            )
            send.assert_called_once_with(user)

    def test_malformed_vault_name_is_hidden_and_never_read_or_unlinked(self):
        user = get_user_model().objects.create_user(username="owner", is_staff=True)
        member = Member.objects.create(user=user, verified_on=timezone.now())
        client = Client()
        client.force_login(user)
        session = client.session
        session["member_version"] = member.session_version
        session["owner_mfa"] = True
        session.save()
        with tempfile.TemporaryDirectory() as directory:
            outside = Path(directory) / "outside"
            outside.write_bytes(b"untouched")
            vault = Path(directory) / "vault"
            vault.mkdir()
            with self.settings(MEDIA_VAULT=vault):
                media = Media.objects.create(
                    owner=member, private_id="../outside", size=9, share_id="old-link"
                )
                self.assertEqual(
                    client.post(
                        f"/admin/media/{media.pk}/inspect/", {"reason": "Synthetic check"}
                    ).status_code,
                    404,
                )
                self.assertEqual(Client().get("/s/old-link/file/").status_code, 404)
                with self.captureOnCommitCallbacks(execute=True):
                    response = client.post(
                        f"/admin/media/{media.pk}/delete/",
                        {"reason": "Synthetic check", "confirm": "delete"},
                    )
                    self.assertEqual(response.status_code, 302)
                self.assertEqual(outside.read_bytes(), b"untouched")
                self.assertTrue(
                    VaultRemoval.objects.filter(private_id="../outside", owner=member).exists()
                )
                media.refresh_from_db()
                self.assertIsNotNone(media.deleted_at)
                self.assertIsNone(media.share_id)
                with self.assertRaises(CommandError):
                    call_command("retry_vault_removals", apply=True, stdout=StringIO())
                self.assertEqual(outside.read_bytes(), b"untouched")
