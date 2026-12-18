from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from host.models import Audit, Member

from .models import ModerationCase, UnbanJob

GUILD = "123456789012345671"
OTHER_GUILD = "123456789012345672"
ACTOR = "123456789012345673"
SUBJECT = "123456789012345674"
KEY = "d" * 43
DASHBOARD = "/admin/bot/cases/"


@override_settings(
    DISCORD_GUILD_ID=GUILD,
    DISCORD_MEMBER_KEY="a" * 43,
    DISCORD_PUBLISHER_KEY="b" * 43,
    DISCORD_CONFIG_KEY="c" * 43,
    DISCORD_MODERATION_KEY=KEY,
)
class ModerationTests(TestCase):
    def api(self, endpoint, *, key=KEY, client=None, **data):
        return (client or self.client).post(
            f"/api/discord/v1/moderation/{endpoint}/",
            {"guild_id": GUILD, **data},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {key}",
        )

    def record(self, number=1, **changes):
        values = {
            "number": number, "subject_id": SUBJECT, "actor_id": ACTOR, "action": "ban",
            "status": "applied", "reason": "Repeated spam",
            "created_at": "2026-12-18T00:00:00+00:00", "revision": 1,
        }
        return self.api("record", **{**values, **changes})

    def login(self, staff=True, mfa=True):
        user = get_user_model().objects.create_user("person", is_staff=staff)
        member = Member.objects.create(user=user, handle="person", verified_on=timezone.now())
        self.client.force_login(user)
        session = self.client.session
        session["member_version"] = member.session_version
        session["owner_mfa"] = mfa
        session.save()

    def unban(self, number=1, confirm="yes", client=None):
        return (client or self.client).post(f"{DASHBOARD}{number}/unban/", {"confirm": confirm})

    def test_private_pages_require_owner_and_mfa(self):
        self.assertRedirects(self.client.get(DASHBOARD), "/login/")
        self.login(staff=False)
        self.assertEqual(self.client.get(DASHBOARD).status_code, 404)
        self.assertEqual(self.unban().status_code, 404)
        self.assertFalse(UnbanJob.objects.exists())

    def test_staff_without_mfa_cannot_read_or_queue(self):
        self.login(mfa=False)
        self.assertRedirects(self.client.get(DASHBOARD), "/login/")
        self.assertEqual(self.unban().status_code, 302)
        self.assertFalse(UnbanJob.objects.exists())

    def test_unban_confirmation_and_csrf_are_required(self):
        self.assertEqual(self.record().status_code, 200)
        self.login()
        self.assertEqual(self.unban(confirm="no").status_code, 400)
        self.assertEqual(self.client.get(f"{DASHBOARD}1/unban/").status_code, 405)
        strict = Client(enforce_csrf_checks=True)
        strict.cookies = self.client.cookies
        self.assertEqual(self.unban(client=strict).status_code, 403)
        self.assertFalse(UnbanJob.objects.exists())

    def test_api_is_post_only_and_scoped_to_a_distinct_key_and_server(self):
        path = "/api/discord/v1/moderation/claim/"
        self.assertEqual(self.client.get(path).status_code, 405)
        self.assertEqual(self.api("claim", key="c" * 43).status_code, 401)
        self.assertEqual(self.api("claim", guild_id=OTHER_GUILD).status_code, 403)
        with self.settings(DISCORD_MODERATION_KEY="a" * 43):
            self.assertEqual(self.api("claim", key="a" * 43).status_code, 404)
        strict = Client(enforce_csrf_checks=True)
        self.assertEqual(self.api("claim", client=strict).json(), {"job": None})
        for body in ([], "not-json"):
            response = self.client.post(
                path, body, content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {KEY}",
            )
            self.assertEqual(response.status_code, 403)

    def test_record_schema_revision_and_case_identity(self):
        for attrs in (
            {"number": True}, {"revision": -1}, {"actor_id": "x"}, {"action": "unknown"},
            {"created_at": "2026-12-18T00:00:00"}, {"reason": ""}, {"reason": "a" * 401},
        ):
            self.assertEqual(self.record(**attrs).status_code, 400)
        self.assertEqual(self.record(status="pending").status_code, 200)
        self.assertEqual(self.record(revision=2).status_code, 200)
        self.assertEqual(self.record(status="pending", reason="Outdated reason").status_code, 200)
        self.assertEqual(self.record(revision=2, reason="Conflicting revision").status_code, 409)
        self.assertEqual(self.record(revision=3, subject_id=OTHER_GUILD).status_code, 409)
        self.assertEqual(self.record(revision=3, status="pending").status_code, 409)
        self.assertEqual(self.record(revision=3, reason="Corrected reason").status_code, 200)
        row = ModerationCase.objects.get()
        self.assertEqual((row.revision, row.reason, row.subject_id), (3, "Corrected reason", SUBJECT))
        self.assertFalse(UnbanJob.objects.exists())

    def test_filters_and_shadcn_html_escaped(self):
        self.record(reason="<script>alert(123)</script>")
        self.record(number=2, action="kick", reason="A different case")
        self.login()
        self.assertContains(self.client.get("/admin/bot/"), "Moderation &amp; Cases")
        response = self.client.post(DASHBOARD, {"q": "#1", "action": "ban"})
        self.assertContains(response, 'data-slot="card"')
        self.assertContains(response, f'action="{DASHBOARD}1/unban/"')
        self.assertContains(response, "&lt;script&gt;alert(123)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(123)</script>")
        self.assertNotContains(response, "A different case")
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertEqual(response["X-Robots-Tag"], "noindex, nofollow, noarchive")
        self.assertEqual(self.client.get(DASHBOARD, HTTP_HOST="blog.evanescent.cool").status_code, 404)

    def test_only_latest_applied_ban_in_scope_can_be_queued(self):
        self.record()
        self.record(number=2, action="kick")
        self.record(number=3, status="pending")
        self.login()
        for number in (1, 2, 3):
            self.assertEqual(self.unban(number).status_code, 409)
        self.assertEqual(self.unban(42).status_code, 404)
        self.assertEqual(self.unban(number=2**62).status_code, 404)
        self.assertFalse(UnbanJob.objects.exists())
        self.record(number=3, status="failed", revision=2)
        self.record(number=4)
        self.assertRedirects(self.unban(4), DASHBOARD)
        self.assertRedirects(self.unban(4), DASHBOARD)
        self.assertEqual(UnbanJob.objects.count(), 1)
        self.assertEqual(Audit.objects.filter(event="Discord unban requested").count(), 1)

    def test_claim_and_ack_are_single_delivery_and_idempotent(self):
        self.record()
        self.login()
        self.unban()
        job = self.api("claim").json()["job"]
        self.assertEqual((job["number"], job["subject_id"]), (1, SUBJECT))
        self.assertEqual(set(job), {"id", "number", "subject_id", "receipt"})
        row = UnbanJob.objects.get()
        self.assertNotEqual(row.receipt_digest, job["receipt"])
        self.assertEqual(self.api("claim").json(), {"job": None})
        self.assertEqual(self.api("ack", id=job["id"], receipt="z" * 43, outcome="sent").status_code, 409)
        arguments = {"id": job["id"], "receipt": job["receipt"], "outcome": "sent"}
        self.assertEqual(self.api("ack", **arguments).status_code, 200)
        self.assertEqual(self.api("ack", **arguments).status_code, 200)
        self.assertEqual(self.api("ack", **{**arguments, "outcome": "failed"}).status_code, 409)
        self.assertEqual(self.api("claim").json(), {"job": None})
        row.refresh_from_db()
        self.assertEqual(row.status, "sent")

    def test_expired_claim_is_uncertain_and_never_replayed(self):
        self.record()
        self.login()
        self.unban()
        job = self.api("claim").json()["job"]
        UnbanJob.objects.update(claimed_at=timezone.now() - timedelta(minutes=11))
        self.assertContains(self.client.get(DASHBOARD), "Needs manual verification")
        self.assertEqual(self.api("claim").json(), {"job": None})
        self.assertEqual(UnbanJob.objects.get().status, "uncertain")
        self.assertEqual(
            self.api("ack", id=job["id"], receipt=job["receipt"], outcome="sent").status_code, 409
        )
        self.unban()
        self.assertEqual(self.api("claim").json(), {"job": None})

    def test_new_case_makes_previously_queued_job_stale(self):
        self.record()
        self.login()
        self.unban()
        self.record(number=2)
        self.assertEqual(self.api("claim").json(), {"job": None})
        self.assertEqual(UnbanJob.objects.get().status, "stale")
