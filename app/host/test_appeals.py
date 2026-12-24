from datetime import timedelta
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from moderation.models import ModerationCase, UnbanJob

from .models import (
    DiscordAccount,
    DiscordAppeal,
    DiscordAppealNotice,
    DiscordAppealReviewer,
    DiscordBanCase,
    Member,
)

GUILD = "123456789012345671"
SUBJECT = "123456789012345672"
OWNER = "123456789012345673"
REVIEWER = "123456789012345674"
OTHER = "123456789012345675"
KEY = "a" * 43
INTAKE = "/appeal/"


@override_settings(
    DISCORD_GUILD_ID=GUILD,
    DISCORD_APPEAL_KEY=KEY,
    DISCORD_MODERATION_KEY="m" * 43,
    APPEAL_OAUTH_CLIENT_ID=GUILD,
    APPEAL_OAUTH_CLIENT_SECRET="fake-oauth-secret",
)
class AppealTests(TestCase):
    def api(self, action, key=KEY, host="testserver", **data):
        return self.client.post(
            f"/api/discord/v1/appeals/{action}/",
            {"guild_id": GUILD, **data},
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {key}",
            HTTP_HOST=host,
        )

    def case(self, subject=SUBJECT, issuer=OWNER, number=1):
        now = timezone.now()
        ModerationCase.objects.create(
            guild_id=GUILD, number=number, subject_id=subject, actor_id=issuer,
            action="ban", status="applied", created_at=now, revision=1,
            reason="Private moderation reason",
        )
        return DiscordBanCase.objects.create(
            guild_id=GUILD,
            case_number=number,
            subject_id=subject,
            issuer_id=issuer,
            applied_at=timezone.now(),
        )

    def applicant(self, subject=SUBJECT, csrf=False):
        anon = Client(enforce_csrf_checks=csrf)
        sign_in = anon.get("/appeal/discord/")
        query = parse_qs(urlsplit(sign_in["Location"]).query)
        self.assertEqual(query["scope"], ["identify"])
        with patch("host.appeal_oauth.identify", return_value=subject) as provider:
            result = anon.get(
                "/appeal/callback/", {"state": query["state"][0], "code": "mock-code"}
            )
        self.assertRedirects(result, INTAKE)
        provider.assert_called_once_with("mock-code")
        return anon

    def submit(self, anon=None, case=None):
        anon = anon or self.applicant()
        return anon.post(
            INTAKE,
            {"statement": "Please review why the ban happened.", "case": case.pk if case else ""},
        )

    def reviewer(self, identity, *, staff=False, eligible=True, mfa=True):
        user = get_user_model().objects.create_user(identity, is_staff=staff)
        member = Member.objects.create(
            user=user,
            verified_on=timezone.now(),
            encrypted_totp=b"fixture",
        )
        DiscordAccount.objects.create(member=member, discord_id=identity)
        if eligible and not staff:
            DiscordAppealReviewer.objects.create(member=member)
        client = Client()
        client.force_login(user)
        session = client.session
        session.update(
            {
                "member_version": member.session_version,
                "owner_mfa": mfa and staff,
                "appeal_mfa": mfa and eligible and not staff,
            }
        )
        session.save()
        return client

    def review(self, client, path, decision="accepted", note=""):
        return client.post(
            path,
            {
                "action": "review",
                "decision": decision,
                "reason": "The evidence was reviewed.",
                "fallback_note": note,
            },
        )

    def test_disabled_by_default_and_blog_host_isolated(self):
        with override_settings(APPEAL_OAUTH_CLIENT_SECRET="", DISCORD_APPEAL_KEY=""):
            self.assertEqual(self.client.get(INTAKE).status_code, 404)
            self.assertEqual(self.api("claim").status_code, 404)
        self.assertEqual(self.api("claim", host="blog.evanescent.cool").status_code, 404)

    def test_oauth_state_mismatch_and_replay(self):
        sign_in = self.client.get("/appeal/discord/")
        state = parse_qs(urlsplit(sign_in["Location"]).query)["state"][0]
        with patch("host.appeal_oauth.identify") as provider:
            self.assertEqual(
                self.client.get(
                    "/appeal/callback/", {"state": "wrong", "code": "mock"}
                ).status_code,
                400,
            )
            self.assertEqual(
                self.client.get("/appeal/callback/", {"state": state, "code": "mock"}).status_code,
                400,
            )
            provider.assert_not_called()

    def test_private_submission_ownership_csrf_and_duplicate(self):
        own = self.case()
        other = self.case(subject=OTHER, number=2)
        browser = self.applicant(csrf=True)
        self.assertNotContains(browser.get(INTAKE), "Case #2")
        self.assertEqual(self.submit(browser, own).status_code, 403)
        browser = self.applicant()
        self.assertEqual(self.submit(browser, other).status_code, 400)
        self.assertRedirects(self.submit(browser, own), INTAKE)
        self.assertEqual(self.submit(browser).status_code, 409)
        self.assertNotContains(self.applicant(OTHER).get(INTAKE), "Please review why")
        self.assertEqual(DiscordAppealNotice.objects.count(), 1)

    def test_case_ingestion_idempotency_and_owner_notification_contract(self):
        case = {
            "case_number": 5,
            "subject_id": SUBJECT,
            "issuer_id": OWNER,
            "applied_at": timezone.now().isoformat(),
        }
        self.assertEqual(self.api("case", key="b" * 43, **case).status_code, 401)
        self.assertTrue(self.api("case", **case).json()["created"])
        self.assertFalse(self.api("case", **case).json()["created"])
        self.assertEqual(self.api("case", **{**case, "subject_id": OTHER}).status_code, 409)
        self.assertIsNone(self.api("claim").json()["notification"])
        self.submit(case=DiscordBanCase.objects.get())
        notice = self.api("claim").json()["notification"]
        self.assertEqual(set(notice), {"id", "receipt", "url", "case_number"})
        self.assertIn("/admin/appeals/", notice["url"])
        self.assertNotIn(SUBJECT, notice["url"])
        self.assertIsNone(self.api("claim").json()["notification"])
        ack = {"id": notice["id"], "receipt": notice["receipt"], "outcome": "failed"}
        self.assertEqual(self.api("ack", **ack).status_code, 200)
        self.assertEqual(self.api("ack", **ack).status_code, 409)
        self.assertContains(self.reviewer(OWNER, staff=True).get("/admin/appeals/"), "Case #5")

    def test_owner_needs_mfa_and_second_reviewer_is_independent(self):
        self.submit(case=self.case())
        row = DiscordAppeal.objects.get()
        path = f"/admin/appeals/{row.reference}/"
        self.assertEqual(self.reviewer(OTHER, mfa=False).get(path).status_code, 302)
        self.assertEqual(self.reviewer(SUBJECT, eligible=False).get(path).status_code, 404)
        owner = self.reviewer(OWNER, staff=True)
        second = self.reviewer(REVIEWER)
        self.assertRedirects(self.review(owner, path), path)
        row.refresh_from_db()
        self.assertEqual(row.status, DiscordAppeal.Status.SECOND)
        self.assertEqual(row.public_reason, "")
        self.assertEqual(self.review(owner, path).status_code, 409)
        self.assertRedirects(self.review(second, path, decision="denied"), path)
        row.refresh_from_db()
        self.assertEqual(row.status, DiscordAppeal.Status.DENIED)
        self.assertEqual(row.reviews.filter(finalized=True).count(), 1)

    def test_manual_case_requires_verification_and_fallback(self):
        self.submit()
        row = DiscordAppeal.objects.get()
        path = f"/admin/appeals/{row.reference}/"
        owner = self.reviewer(OWNER, staff=True)
        self.assertEqual(self.review(owner, path).status_code, 409)
        self.assertRedirects(owner.post(path, {"action": "verify", "confirmed_ban": "yes"}), path)
        self.assertEqual(self.review(owner, path).status_code, 400)
        failed = self.review(owner, path, note="There is no second moderator.")
        self.assertEqual(failed.status_code, 409)
        row.refresh_from_db()
        self.assertEqual(row.status, DiscordAppeal.Status.SUBMITTED)
        self.assertFalse(row.reviews.exists())
        self.assertFalse(UnbanJob.objects.exists())
        self.assertRedirects(self.review(owner, path, decision="denied",
                                         note="There is no second moderator."), path)
        self.assertTrue(row.reviews.get().fallback_note)

    def test_expired_notice_becomes_uncertain_without_resend(self):
        self.submit()
        notice = self.api("claim").json()["notification"]
        DiscordAppealNotice.objects.filter(pk=notice["id"]).update(
            started_at=timezone.now() - timedelta(minutes=3),
        )
        self.assertIsNone(self.api("claim").json()["notification"])
        self.assertEqual(DiscordAppealNotice.objects.get().state, "uncertain")

    def test_fallback_after_second_reviewer_is_removed_keeps_initial_review(self):
        self.submit(case=self.case(issuer=OTHER))
        row = DiscordAppeal.objects.get()
        path = f"/admin/appeals/{row.reference}/"
        owner = self.reviewer(OWNER, staff=True)
        self.reviewer(REVIEWER)
        self.assertRedirects(self.review(owner, path), path)
        DiscordAppealReviewer.objects.all().delete()
        self.assertRedirects(self.review(owner, path, note="The other reviewer was removed."), path)
        row.refresh_from_db()
        self.assertEqual(row.status, DiscordAppeal.Status.ACCEPTED)
        self.assertEqual(row.reviews.count(), 2)
        self.assertEqual(row.reviews.filter(finalized=True).count(), 1)

    def test_final_independent_acceptance_queues_one_matching_unban(self):
        self.submit(case=self.case())
        row = DiscordAppeal.objects.get()
        path = f"/admin/appeals/{row.reference}/"
        owner = self.reviewer(OWNER, staff=True)
        second = self.reviewer(REVIEWER)
        self.assertRedirects(self.review(owner, path), path)
        self.assertFalse(UnbanJob.objects.exists())
        self.assertRedirects(self.review(second, path), path)
        job = UnbanJob.objects.get()
        self.assertEqual(job.case.subject_id, SUBJECT)
        self.assertEqual(job.source, "appeal")
        self.assertEqual(job.requested_by.username, REVIEWER)
        self.assertEqual(self.review(second, path).status_code, 409)
        self.assertEqual(UnbanJob.objects.count(), 1)

    def test_denied_and_superseded_cases_never_queue_unban(self):
        self.submit(case=self.case(issuer=OTHER))
        row = DiscordAppeal.objects.get()
        path = f"/admin/appeals/{row.reference}/"
        owner = self.reviewer(OWNER, staff=True)
        self.case(issuer=OTHER, number=2)
        reason = "No independent reviewer is enrolled."
        self.assertEqual(self.review(owner, path, note=reason).status_code, 409)
        self.assertFalse(UnbanJob.objects.exists())
        self.assertRedirects(self.review(owner, path, decision="denied", note=reason), path)
        self.assertFalse(UnbanJob.objects.exists())

    def test_owner_navigation_and_reviewer_scope(self):
        owner = self.reviewer(OWNER, staff=True)
        reviewer = self.reviewer(REVIEWER)
        page = owner.get("/admin/appeals/")
        self.assertContains(page, 'aria-label="Discord sections"')
        self.assertContains(page, 'href="/admin/bot/"')
        self.assertContains(page, 'href="/admin/bot/cases/"')
        self.assertContains(page, 'href="/admin/appeals/" aria-current="page"')
        self.assertContains(page, "No pending appeals.")
        restricted = reviewer.get("/admin/appeals/")
        self.assertNotContains(restricted, 'aria-label="Discord sections"')
        self.assertNotContains(restricted, 'href="/admin/bot/"')
        self.assertNotContains(restricted, 'href="/admin/bot/cases/"')
