from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from .discord_bridge import queue_announcement
from .models import BlogPost, DiscordAccount, DiscordAnnouncement, Media, Member

GUILD = "123456789012345671"
USER = "123456789012345672"
OWNER = "123456789012345673"
CHANNEL = "123456789012345674"
OTHER_CHANNEL = "123456789012345675"
MESSAGE = "123456789012345676"
MEMBER_KEY = "a" * 43
PUBLISHER_KEY = "b" * 43
OWNER_KEY = "o" * 43


@override_settings(
    DISCORD_GUILD_ID=GUILD, DISCORD_MEMBER_KEY=MEMBER_KEY, DISCORD_PUBLISHER_KEY=PUBLISHER_KEY,
    DISCORD_OWNER_ID=OWNER, DISCORD_OWNER_KEY=OWNER_KEY
)
class DiscordBridgeTests(TestCase):
    def setUp(self):
        self.alice = self.create_member("Alice")
        self.bob = self.create_member("Bob")
        self.owner = self.create_member("Owner", staff=True)
        self.web = Client()

    def create_member(self, handle, staff=False):
        user = get_user_model().objects.create_user(handle, is_staff=staff)
        return Member.objects.create(user=user, handle=handle, verified_on=timezone.now())

    def login(self, member, mfa=False):
        self.web.force_login(member.user)
        session = self.web.session
        session["member_version"] = member.session_version
        session["owner_mfa"] = mfa
        session.save()

    def api(self, action, *, publisher=False, owner=False, key=None, host="testserver", **data):
        scope = "publisher" if publisher else "owner" if owner else "member"
        return self.client.post(
            f"/api/discord/v1/{scope}/{action}/",
            {"guild_id": GUILD, "user_id": USER, **data},
            content_type="application/json",
            HTTP_HOST=host,
            HTTP_AUTHORIZATION=f"Bearer {key or (PUBLISHER_KEY if publisher else OWNER_KEY if owner else MEMBER_KEY)}",
        )

    def set_channel(self, channel=CHANNEL):
        DiscordAccount.objects.get_or_create(member=self.owner, discord_id=OWNER)
        response = self.api("channel", owner=True, user_id=OWNER, channel_id=channel)
        self.assertEqual(response.status_code, 200, response.content)

    def post(self, slug, published_at=None):
        return BlogPost.objects.create(
            title=slug,
            slug=slug,
            summary="Preview",
            body="Keep this out of the response",
            published_at=published_at,
        )

    def test_disabled_and_cross_host_routes(self):
        self.assertEqual(self.api("storage", host="blog.evanescent.cool").status_code, 404)
        with override_settings(DISCORD_GUILD_ID=""):
            self.assertEqual(self.api("storage").status_code, 404)

    def test_tokens_are_scope_bound_and_other_guilds_fail(self):
        self.assertEqual(self.api("storage", key=PUBLISHER_KEY).status_code, 401)
        self.assertEqual(self.api("claim", publisher=True, key=MEMBER_KEY).status_code, 401)
        self.assertEqual(self.api("storage", guild_id=OTHER_CHANNEL).status_code, 400)

    def test_link_once_and_unlink(self):
        self.login(self.alice)
        code = self.web.post("/settings/discord/", {"action": "link"}).context["code"]
        self.assertNotContains(self.web.get("/settings/discord/"), code)
        self.assertEqual(self.api("link", code=code).status_code, 200)
        self.assertEqual(self.api("link", code=code).status_code, 400)
        self.assertEqual(self.api("storage").status_code, 200)
        self.web.post("/settings/discord/", {"action": "unlink"})
        self.assertEqual(self.api("storage").status_code, 404)

    def test_session_rotation_invalidates_pending_code(self):
        self.login(self.alice)
        code = self.web.post("/settings/discord/", {"action": "link"}).context["code"]
        Member.objects.filter(pk=self.alice.pk).update(session_version=1)
        self.assertEqual(self.api("link", code=code).status_code, 400)

    def test_storage_cannot_be_read_by_supplying_a_different_member(self):
        DiscordAccount.objects.create(member=self.alice, discord_id=USER)
        Media.objects.create(owner=self.alice, private_id="a", size=2100, content_type="image/png")
        Media.objects.create(owner=self.bob, private_id="b", size=4700, content_type="image/png")
        response = self.api("storage", member_id=self.bob.pk)
        self.assertEqual(response.json()["used_bytes"], 2100)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertEqual(self.api("host").status_code, 403)
        self.set_channel()
        self.assertEqual(self.api("host", owner=True, user_id=OWNER).json()["used_bytes"], 6800)
        self.alice.user.is_active = False
        self.alice.user.save()
        self.assertEqual(self.api("storage").status_code, 404)

    def test_website_channel_requires_owner_mfa_and_csrf(self):
        self.login(self.alice)
        self.assertEqual(
            self.web.post("/settings/discord/", {"action": "disable"}).status_code, 404
        )
        self.login(self.owner)
        self.assertRedirects(self.web.get("/settings/discord/"), "/login/")
        self.web = Client(enforce_csrf_checks=True)
        self.login(self.owner, mfa=True)
        response = self.web.post("/settings/discord/", {"action": "channel", "channel_id": CHANNEL})
        self.assertEqual(response.status_code, 403)
        self.assertContains(self.web.get("/settings/discord/"), "Save channel")

    def test_existing_publish_flow_queues_only_one_notice(self):
        self.set_channel()
        self.login(self.owner, mfa=True)
        form = {
            "title": "A real post",
            "summary": "Preview",
            "body": "Article",
            "action": "publish",
        }
        result = self.web.post("/admin/blog/new/", form)
        self.assertEqual(result.status_code, 302)
        row = DiscordAnnouncement.objects.get()
        self.web.post(f"/admin/blog/{row.post_id}/edit/", form)
        self.assertEqual(DiscordAnnouncement.objects.count(), 1)
        self.web.post(f"/admin/blog/{row.post_id}/edit/", {"action": "unpublish"})
        self.assertIsNone(self.api("claim", publisher=True).json()["announcement"])

    def test_notice_carries_only_public_post_data_and_receipt_is_single_use(self):
        self.set_channel()
        draft = self.post("draft")
        future = self.post("later", timezone.now() + timedelta(days=1))
        public = self.post("live", timezone.now())
        for post in [draft, future, public, public]:
            queue_announcement(post)
        self.assertEqual(DiscordAnnouncement.objects.count(), 1)
        row = self.api("claim", publisher=True).json()["announcement"]
        self.assertNotIn("title", row)
        post = self.api("authorize", publisher=True, id=row["id"], receipt=row["receipt"]).json()
        self.assertEqual(post["url"], "https://blog.evanescent.cool/posts/live/")
        self.assertNotIn("body", post)
        self.assertIsNone(self.api("claim", publisher=True).json()["announcement"])
        self.assertEqual(
            self.api(
                "finish",
                publisher=True,
                id=row["id"],
                receipt="b" * 43,
                outcome="sent",
                message_id=MESSAGE,
            ).status_code,
            409,
        )
        options = {
            "id": row["id"],
            "receipt": row["receipt"],
            "outcome": "sent",
            "message_id": MESSAGE,
        }
        self.assertEqual(self.api("finish", publisher=True, **options).status_code, 200)
        self.assertEqual(self.api("finish", publisher=True, **options).status_code, 409)
        self.assertEqual(DiscordAnnouncement.objects.get().discord_message_id, MESSAGE)

    def test_old_channel_jobs_cancel_and_uncertain_delivery_is_not_retried(self):
        self.set_channel()
        queue_announcement(self.post("first", timezone.now()))
        self.set_channel(OTHER_CHANNEL)
        self.assertIsNone(self.api("claim", publisher=True).json()["announcement"])
        queue_announcement(self.post("second", timezone.now()))
        row = self.api("claim", publisher=True).json()["announcement"]
        self.assertEqual(
            self.api("authorize", publisher=True, id=row["id"], receipt=row["receipt"]).status_code,
            200,
        )
        DiscordAnnouncement.objects.filter(pk=row["id"]).update(
            started_at=timezone.now() - timedelta(minutes=3)
        )
        self.assertIsNone(self.api("claim", publisher=True).json()["announcement"])
        self.assertEqual(DiscordAnnouncement.objects.get(pk=row["id"]).status, "uncertain")

    def test_channel_change_and_unpublish_cancel_claimed_notices(self):
        self.set_channel()
        public = self.post("changed-channel", timezone.now())
        queue_announcement(public)
        row = self.api("claim", publisher=True).json()["announcement"]
        self.set_channel(OTHER_CHANNEL)
        self.assertEqual(
            self.api("authorize", publisher=True, id=row["id"], receipt=row["receipt"]).status_code,
            409,
        )
        self.assertEqual(DiscordAnnouncement.objects.get(post=public).status, "canceled")

        public = self.post("unpublished-after-claim", timezone.now())
        queue_announcement(public)
        row = self.api("claim", publisher=True).json()["announcement"]
        self.login(self.owner, mfa=True)
        self.web.post(f"/admin/blog/{public.pk}/edit/", {"action": "unpublish"})
        self.assertEqual(
            self.api("authorize", publisher=True, id=row["id"], receipt=row["receipt"]).status_code,
            409,
        )

    def test_session_rotation_revokes_existing_discord_access(self):
        DiscordAccount.objects.create(member=self.alice, discord_id=USER)
        self.assertEqual(self.api("storage").status_code, 200)
        Member.objects.filter(pk=self.alice.pk).update(session_version=1)
        self.assertEqual(self.api("storage").status_code, 404)

    def test_invalid_channel_keeps_owner_on_settings_page(self):
        self.login(self.owner, mfa=True)
        result = self.web.post("/settings/discord/", {"action": "channel", "channel_id": "bad"})
        self.assertContains(result, 'role="alert"', status_code=400)
        self.assertContains(result, 'value="bad"', status_code=400)

    def test_discord_settings_navigation_is_owner_only(self):
        self.login(self.owner, mfa=True)
        page = self.web.get("/settings/discord/")
        self.assertContains(page, 'aria-label="Discord sections"')
        self.assertContains(page, 'href="/admin/bot/cases/"')
        self.assertContains(page, 'href="/settings/discord/" aria-current="page"')
        self.assertContains(page, 'class="discord-history"')
        self.login(self.alice)
        page = self.web.get("/settings/discord/")
        self.assertNotContains(page, 'aria-label="Discord sections"')
        self.assertNotContains(page, "Blog announcements")
