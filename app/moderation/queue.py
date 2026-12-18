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
