"""Queue an owner decision once; never replay an attempted Discord action."""

from datetime import timedelta
from hmac import compare_digest

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from host.models import Audit
from host.security import digest, new_secret

from .models import ModerationCase, UnbanJob

CLAIM_WINDOW = timedelta(minutes=10)
TERMINAL_OUTCOMES = frozenset({"sent", "failed", "stale", "uncertain"})


def applicable(case):
    return (
        case.guild_id == settings.DISCORD_GUILD_ID
        and case.action == ModerationCase.Action.BAN
        and case.status == ModerationCase.Status.APPLIED
        and not ModerationCase.objects.filter(
            guild_id=case.guild_id,
            subject_id=case.subject_id,
            number__gt=case.number,
            action=ModerationCase.Action.BAN,
        ).exclude(status=ModerationCase.Status.FAILED).exists()
    )


@transaction.atomic
def enqueue_unban(*, case, actor, source):
    if not actor.is_staff or not actor.is_active or source not in UnbanJob.Source.values:
        raise ValueError("An active owner must approve this request.")
    case = ModerationCase.objects.select_for_update().get(pk=case.pk)
    if not applicable(case):
        raise ValueError("Only the latest applied ban for this server can be reversed.")
    return _write_unban(case, actor, source)


@transaction.atomic
def enqueue_approved_appeal(*, review):
    # Only an actual finalized acceptance with a matching verified case can authorize this.
    from host.models import DiscordAppeal, DiscordAppealReview

    review = DiscordAppealReview.objects.select_related(
        "appeal__case", "reviewer__user",
    ).get(pk=review.pk)
    appeal = review.appeal
    verified = appeal.case
    if (not review.finalized or review.decision != DiscordAppeal.Status.ACCEPTED
            or appeal.status != DiscordAppeal.Status.ACCEPTED
            or verified is None or review.reviewer is None or not review.reviewer.user.is_active
            or review.reviewer_discord_id == appeal.subject_id
            or verified.guild_id != appeal.guild_id or verified.subject_id != appeal.subject_id):
        raise ValueError("An accepted, verified ban case is required for automatic unban.")
    case = ModerationCase.objects.select_for_update().filter(
        guild_id=verified.guild_id, number=verified.case_number, subject_id=verified.subject_id,
        actor_id=verified.issuer_id,
    ).first()
    if case is None or not applicable(case):
        raise ValueError("The original ban is not ready to reverse. Check the case in Moderation & Cases.")
    return _write_unban(case, review.reviewer.user, UnbanJob.Source.APPEAL)


def _write_unban(case, actor, source):
    job, created = UnbanJob.objects.get_or_create(
        case=case, defaults={"requested_by": actor, "source": source}
    )
    if created:
        Audit.objects.create(
            actor=actor,
            event="Discord unban requested",
            subject=f"{case.guild_id}:{case.number}",
            reason=source,
        )
    return job, created


def expire_claims(guild_id, now):
    UnbanJob.objects.filter(
        case__guild_id=guild_id,
        status=UnbanJob.Status.CLAIMED,
        claimed_at__lte=now - CLAIM_WINDOW,
    ).update(status=UnbanJob.Status.UNCERTAIN, resolved_at=now, receipt_digest="")


@transaction.atomic
def claim_unban(guild_id):
    now = timezone.now()
    expire_claims(guild_id, now)
    pending = (
        UnbanJob.objects.filter(case__guild_id=guild_id, status=UnbanJob.Status.QUEUED)
        .select_related("case")
        .order_by("id")[:20]
    )
    for job in pending:
        candidate = UnbanJob.objects.filter(pk=job.pk, status=UnbanJob.Status.QUEUED)
        if not applicable(job.case):
            candidate.update(status=UnbanJob.Status.STALE, resolved_at=now)
            continue
        receipt = new_secret()
        if candidate.update(
            status=UnbanJob.Status.CLAIMED,
            claimed_at=now,
            receipt_digest=digest("discord-unban", receipt),
        ):
            return {
                "id": job.pk,
                "receipt": receipt,
                "number": job.case.number,
                "subject_id": job.case.subject_id,
            }
    return None


@transaction.atomic
def ack_unban(*, guild_id, job_id, receipt, outcome):
    now = timezone.now()
    expire_claims(guild_id, now)
    job = (
        UnbanJob.objects.select_for_update()
        .filter(pk=job_id, case__guild_id=guild_id)
        .first()
    )
    if not job or not compare_digest(job.receipt_digest, digest("discord-unban", receipt)):
        return False
    if job.status == outcome:
        return True
    if job.status != UnbanJob.Status.CLAIMED:
        return False
    job.status = outcome
    job.resolved_at = now
    job.save(update_fields=["status", "resolved_at"])
    return True
