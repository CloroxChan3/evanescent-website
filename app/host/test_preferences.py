import re
from datetime import timedelta
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import Client, TestCase
from django.utils import timezone

from .models import EmbedPreference, Media, Member, PendingEmailChange, RateBucket

User = get_user_model()
PASSWORD = "Example only: preference account 647!"


class PreferenceTests(TestCase):
    def setUp(self):
        self.alice = self.member("alice@example.test", "alice")
        self.bob = self.member("bob@example.test", "bob")
        self.client = self.sign_in(self.alice)
        self.other = self.sign_in(self.bob)
        self.upload = Media.objects.create(
            owner=self.alice,
            private_id="alice-private",
            share_id="alice-shared",
            content_type="image/png",
            size=42,
        )
        self.other_upload = Media.objects.create(
            owner=self.bob,
            private_id="bob-private",
            share_id="bob-shared",
            content_type="image/png",
            size=42,
        )

    def member(self, email, handle):
        user = User.objects.create_user(email, email, PASSWORD)
        return Member.objects.create(user=user, handle=handle, verified_on=timezone.now())

    def sign_in(self, member):
        client = Client()
        self.assertEqual(
            client.post("/login/", {"email": member.user.email, "password": PASSWORD}).status_code,
            302,
        )
        return client

    def start_change(self, email="alice-new@example.test", password=PASSWORD):
        return self.client.post(
            "/settings/", {"action": "email", "email": email, "password": password}
        )

    def change_link(self):
        return urlsplit(re.search(r"https?://\S+", mail.outbox[-1].body).group()).path

    def test_settings_access_and_registry(self):
        self.assertRedirects(Client().get("/settings/"), "/login/")
        page = self.client.get("/settings/")
        for slot in ("card", "button", "input", "label"):
            self.assertContains(page, f'data-slot="{slot}"')
        self.assertContains(page, 'type="color"')
        self.assertContains(page, 'type="password"')
        self.assertContains(page, 'data-midone="field"')
        self.assertContains(page, 'data-midone="input"')
        self.assertContains(page, 'value="reset_embed" formnovalidate')
        self.assertContains(page, "alice@example.test")
        self.assertNotContains(page, "bob@example.test")
        self.assertNotContains(page, "<script")
        self.assertContains(self.client.get("/media/"), "/settings/")

    def test_member_embed_isolated_and_escaped(self):
        path = "/s/alice-shared/"
        self.assertContains(Client().get(path), 'content="Evanescent"')
        values = {
            "action": "embed",
            "site_name": "Alice",
            "title": 'Quote " <script>',
            "description": "My clips",
            "image_alt": "My picture",
            "color": "#FF00aa",
            "member": self.bob.pk,
        }
        self.assertEqual(self.client.post("/settings/", values).status_code, 302)
        self.assertEqual(EmbedPreference.objects.get().member, self.alice)
        page = Client().get(path)
        self.assertContains(page, 'content="Alice"')
        self.assertContains(page, 'content="#ff00aa"')
        self.assertContains(page, 'content="Quote &quot; &lt;script&gt;"')
        self.assertContains(page, 'content="My clips"')
        self.assertContains(page, 'content="My picture"')
        self.assertContains(page, "/s/alice-shared/file/")
        self.assertNotContains(page, "<script>")
        self.assertContains(Client().get("/s/bob-shared/"), 'content="Evanescent"')
        self.assertNotContains(self.client.get("/media/alice-private/"), "og:image")
        self.assertEqual(
            self.client.post("/settings/", {**values, "color": "red; script"}).status_code, 400
        )
        self.assertEqual(EmbedPreference.objects.get().color, "#ff00aa")
        self.client.post("/settings/", {"action": "reset_embed"})
        self.assertContains(Client().get(path), 'content="Evanescent"')
        self.assertEqual(Media.objects.count(), 2)

    def test_email_change_security_and_session_revocation(self):
        old_email = self.alice.user.email
        second = self.sign_in(self.alice)
        self.assertEqual(self.start_change(password="bad").status_code, 400)
        self.assertEqual(self.start_change(email="bob@example.test").status_code, 400)
        self.assertEqual(len(mail.outbox), 0)
        self.assertContains(self.start_change(), "Verification sent")
        self.assertEqual(mail.outbox[-1].to, ["alice-new@example.test"])
        self.assertEqual(self.alice.user.email, old_email)
        change = PendingEmailChange.objects.get(member=self.alice)
        link = self.change_link()
        self.assertNotIn(change.token_digest, link)
        self.assertEqual(self.start_change(email="another@example.test").status_code, 429)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(self.other.get(link).status_code, 404)
        self.assertEqual(self.other.post(link).status_code, 404)
        self.assertEqual(Client().get(link).status_code, 302)
        self.assertContains(self.client.get(link), "Confirm new email")
        self.alice.user.refresh_from_db()
        self.assertEqual(self.alice.user.email, old_email)
        self.assertContains(self.client.post(link), "Email updated")
        self.alice.user.refresh_from_db()
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.user.email, "alice-new@example.test")
        self.assertEqual(self.alice.user.username, "alice-new@example.test")
        self.assertEqual(self.alice.handle, "alice")
        self.assertEqual(self.alice.session_version, 1)
        self.assertEqual(mail.outbox[-1].to, [old_email])
        self.assertRedirects(second.get("/settings/"), "/login/")
        self.assertEqual(PendingEmailChange.objects.count(), 0)
        self.assertEqual(self.sign_in(self.alice).get(link).status_code, 404)
        self.assertEqual(self.other.get("/settings/").status_code, 200)

    def test_expired_cancelled_and_password_changed_tokens(self):
        self.start_change()
        link = self.change_link()
        PendingEmailChange.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.post(link).status_code, 404)
        RateBucket.objects.update(expires=0)
        self.start_change()
        link = self.change_link()
        self.client.post("/settings/", {"action": "cancel_email"})
        self.assertEqual(self.client.post(link).status_code, 404)
        RateBucket.objects.update(expires=0)
        self.start_change()
        link = self.change_link()
        self.alice.user.set_password("Another long example password 2026")
        self.alice.user.save()
        fresh = Client()
        fresh.post(
            "/login/",
            {"email": self.alice.user.email, "password": "Another long example password 2026"},
        )
        self.assertEqual(fresh.post(link).status_code, 404)

    def test_password_reset_rolling_cooldown_and_generic_responses(self):
        client = Client()

        def reset(address, ip):
            return client.post("/reset/", {"email": address}, REMOTE_ADDR=ip)

        known = reset("alice@example.test", "127.0.0.2")
        unknown = reset("nobody@example.test", "127.0.0.3")
        self.assertEqual(known.url, unknown.url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(reset("ALICE@EXAMPLE.TEST", "127.0.0.4").url, known.url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(reset("bob@example.test", "127.0.0.5").url, known.url)
        self.assertEqual(len(mail.outbox), 2)
        RateBucket.objects.update(expires=0)
        self.assertEqual(reset("alice@example.test", "127.0.0.6").url, known.url)
        self.assertEqual(len(mail.outbox), 3)
