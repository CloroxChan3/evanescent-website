from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from .bot_configuration import defaults
from .models import DiscordBotConfiguration, Member

GUILD = "123456789012345671"
CONFIG = "c" * 43


@override_settings(DISCORD_GUILD_ID=GUILD, DISCORD_MEMBER_KEY="a"*43,
                   DISCORD_PUBLISHER_KEY="b"*43, DISCORD_CONFIG_KEY=CONFIG)
class DashboardTests(TestCase):
    def login(self, staff=True, mfa=True):
        user = get_user_model().objects.create_user("person", is_staff=staff)
        member = Member.objects.create(user=user, handle="person", verified_on=timezone.now())
        self.client.force_login(user)
        session = self.client.session
        session["member_version"] = member.session_version
        session["owner_mfa"] = mfa
        session.save()

    def api(self, key=CONFIG, guild=GUILD):
        return self.client.post("/api/discord/v1/config/", {"guild_id": guild},
                                content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {key}")

    def test_owner_and_mfa_required(self):
        self.login(staff=False)
        self.assertEqual(self.client.get("/admin/bot/").status_code, 404)

    def test_missing_mfa(self):
        self.login(mfa=False)
        self.assertEqual(self.client.get("/admin/bot/").status_code, 302)

    def test_key_scope_and_guild(self):
        self.assertEqual(self.api("a"*43).status_code, 401)
        self.assertEqual(self.api(guild="123456789012345672").status_code, 403)
        response = self.api()
        self.assertEqual(response.json(), defaults())
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertIsNotNone(DiscordBotConfiguration.objects.get(pk=GUILD).last_poll)

    def test_owner_updates_config(self):
        self.login()
        self.assertContains(self.client.get("/admin/bot/"), "Discord bot")
        response = self.client.post("/admin/bot/", {"module_utilities":"on", "spam_limit":"6", "raid_limit":"10"})
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/admin/bot/")
        self.assertContains(page, 'class="bot-save-notice" role="status"')
        self.assertContains(page, "Configuration saved.")
        self.assertContains(page, "next successful sync")
        self.assertNotContains(self.client.get("/admin/bot/"), "Configuration saved.")
        self.assertTrue(self.api().json()["modules"]["utilities"])
        self.assertFalse(self.api().json()["modules"]["moderation"])

    def test_csrf_required(self):
        self.login()
        client = Client(enforce_csrf_checks=True)
        client.cookies = self.client.cookies
        self.assertEqual(client.post("/admin/bot/", {}).status_code, 403)

    def test_invalid_config_not_applied(self):
        self.login()
        response = self.client.post("/admin/bot/", {"module_utilities":"on", "log_channel":"bad", "spam_limit":"6", "raid_limit":"10"})
        self.assertEqual(response.status_code, 400)
        self.assertNotContains(response, "Configuration saved.", status_code=400)
        self.assertEqual(self.api().json(), defaults())
