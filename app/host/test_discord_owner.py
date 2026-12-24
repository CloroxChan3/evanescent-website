import re
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from .models import DiscordAccount, DiscordOwnerApproval, Invite, Media, Member, UploadKey
from .test_discord_bridge import GUILD, MEMBER_KEY, OWNER, OWNER_KEY, PUBLISHER_KEY, USER


@override_settings(
    DISCORD_GUILD_ID=GUILD,
    DISCORD_OWNER_ID=OWNER,
    DISCORD_OWNER_KEY=OWNER_KEY,
    DISCORD_MEMBER_KEY=MEMBER_KEY,
    DISCORD_PUBLISHER_KEY=PUBLISHER_KEY,
    DEFAULT_FROM_EMAIL="no-reply@evanescent.cool",
)
class DiscordOwnerTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        owner = user_model.objects.create_user("owner", email="owner@example.test", is_staff=True)
        target = user_model.objects.create_user("member", email="member@example.test")
        self.owner = Member.objects.create(user=owner, verified_on=timezone.now())
        self.target = Member.objects.create(user=target, verified_on=timezone.now(), handle="m")
        DiscordAccount.objects.create(member=self.owner, discord_id=OWNER)
        DiscordAccount.objects.create(member=self.target, discord_id=USER)

    def rpc(self, action, user_id=OWNER, **data):
        scope = "member" if action == "storage" else "owner"
        key = MEMBER_KEY if scope == "member" else OWNER_KEY
        return self.client.post(
            f"/api/discord/v1/{scope}/{action}/",
            {"guild_id": GUILD, "user_id": user_id, **data},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {key}",
        )

    def request_code(self, action, **data):
        response = self.rpc("owner-request", operation=action, **data)
        self.assertEqual(response.status_code, 200, response.content)
        message = mail.outbox[-1]
        self.assertEqual(message.from_email, "no-reply@evanescent.cool")
        self.assertEqual(message.to, ["owner@example.test"])
        code = re.search(r"Code: ([0-9]{8})", message.body).group(1)
        self.assertNotContains(response, code)
        return code

    def test_invite_requires_code_and_is_only_created_once(self):
        denied = self.rpc("owner-request", USER, operation="invite", email="new@example.test")
        self.assertEqual(denied.status_code, 403)
        code = self.request_code("invite", email="new@example.test")
        self.assertFalse(Invite.objects.exists())
        self.assertEqual(self.rpc("owner-confirm", USER, code=code).status_code, 403)
        reply = self.rpc("owner-confirm", code=code)
        self.assertIn("/signup/?code=", reply.json()["invite_url"])
        self.assertEqual(Invite.objects.get().email, "new@example.test")
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 400)
        self.assertEqual(Invite.objects.count(), 1)
        self.assertEqual(len(mail.outbox), 1)

    def test_different_linked_staff_id_cannot_use_owner_actions(self):
        other_id = "123456789012345679"
        user = get_user_model().objects.create_user("other-staff", is_staff=True)
        member = Member.objects.create(user=user, verified_on=timezone.now())
        DiscordAccount.objects.create(member=member, discord_id=other_id)
        for action in ("host", "owner-request", "owner-confirm", "channel"):
            self.assertEqual(self.rpc(action, other_id).status_code, 403)
        self.assertEqual(self.rpc("storage", other_id).status_code, 200)
        self.assertFalse(DiscordOwnerApproval.objects.exists())

    def test_unset_id_fails_closed_and_changing_it_invalidates_old_owner_code(self):
        code = self.request_code("invite", email="new@example.test")
        with override_settings(DISCORD_OWNER_ID=""):
            self.assertEqual(self.rpc("host").status_code, 403)
            self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 403)
            self.assertEqual(self.rpc("storage").status_code, 200)
        with override_settings(DISCORD_OWNER_ID="123456789012345679"):
            self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 403)
        self.assertFalse(Invite.objects.exists())

    def test_wrong_codes_expire_after_five_attempts(self):
        code = self.request_code("suspend", member_id=self.target.pk)
        wrong = "00000000" if code != "00000000" else "00000001"
        for _ in range(5):
            self.assertEqual(self.rpc("owner-confirm", code=wrong).status_code, 400)
        self.assertFalse(DiscordOwnerApproval.objects.exists())
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 400)
        self.target.user.refresh_from_db()
        self.assertTrue(self.target.user.is_active)

    def test_expired_code_cannot_suspend(self):
        code = self.request_code("suspend", member_id=self.target.pk)
        DiscordOwnerApproval.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 400)
        self.target.user.refresh_from_db()
        self.assertTrue(self.target.user.is_active)

    def test_deletion_disables_share_and_defers_purge(self):
        media = Media.objects.create(
            owner=self.target, private_id="sample", share_id="public-id", size=28
        )
        key = UploadKey.objects.create(member=self.target, digest="key")
        code = self.request_code("delete", member_id=self.target.pk)
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 200)
        self.target.refresh_from_db()
        media.refresh_from_db()
        key.refresh_from_db()
        self.assertFalse(self.target.user.is_active)
        self.assertIsNone(media.share_id)
        self.assertIsNone(media.deleted_at)
        self.assertIsNotNone(key.revoked_at)
        self.assertGreater(self.target.delete_after, timezone.now() + timedelta(days=29))
        self.assertEqual(self.client.get("/s/public-id/").status_code, 404)
        with tempfile.TemporaryDirectory() as path, override_settings(MEDIA_VAULT=Path(path)):
            file_path = Path(path) / "sample"
            file_path.write_bytes(b"fixture")
            call_command("purge_deleted_members", apply=True, stdout=StringIO())
            self.assertTrue(file_path.exists())
            Member.objects.filter(pk=self.target.pk).update(delete_after=timezone.now())
            call_command("purge_deleted_members", stdout=StringIO())
            self.assertTrue(file_path.exists())
            call_command("purge_deleted_members", apply=True, stdout=StringIO())
            self.assertFalse(file_path.exists())
            self.assertFalse(Member.objects.filter(pk=self.target.pk).exists())

    def test_restore_preserves_private_files_and_keeps_old_links_off(self):
        from .owner_accounts import change_access

        media = Media.objects.create(
            owner=self.target, private_id="sample", share_id="public-id", size=28
        )
        change_access(self.owner.user, self.target.pk, "delete")
        code = self.request_code("restore", member_id=self.target.pk)
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 200)
        self.target.refresh_from_db()
        media.refresh_from_db()
        self.assertTrue(self.target.user.is_active)
        self.assertIsNone(self.target.delete_after)
        self.assertIsNone(media.share_id)

    def test_target_change_invalidates_pending_owner_approval(self):
        from .owner_accounts import change_access

        code = self.request_code("delete", member_id=self.target.pk)
        change_access(self.owner.user, self.target.pk, "suspend")
        self.assertEqual(self.rpc("owner-confirm", code=code).status_code, 409)
        self.target.refresh_from_db()
        self.assertIsNone(self.target.delete_after)

    def test_failed_blob_cleanup_keeps_retry_record_and_charges_quota(self):
        from unittest.mock import patch

        from django.core.management.base import CommandError

        from .models import VaultRemoval
        from .quota import shared_total

        self.target.user.is_active = False
        self.target.user.save(update_fields=["is_active"])
        self.target.delete_after = timezone.now()
        self.target.save(update_fields=["delete_after"])
        Media.objects.create(owner=self.target, private_id="retry", size=10)
        with tempfile.TemporaryDirectory() as path, override_settings(MEDIA_VAULT=Path(path)):
            file_path = Path(path) / "retry"
            file_path.write_bytes(b"fixture")
            with patch.object(Path, "unlink", side_effect=PermissionError):
                with self.assertRaises(CommandError):
                    call_command("purge_deleted_members", apply=True, stdout=StringIO())
            self.assertTrue(VaultRemoval.objects.filter(private_id="retry").exists())
            self.assertEqual(shared_total(), 10)
            self.assertTrue(file_path.exists())
            call_command("purge_deleted_members", apply=True, stdout=StringIO())
            self.assertFalse(file_path.exists())
            self.assertEqual(shared_total(), 0)
