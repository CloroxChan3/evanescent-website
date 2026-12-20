"""Trusted bot endpoints for applied bans and private owner notifications."""

from datetime import timedelta
from hmac import compare_digest

from django.conf import settings
from django.db import transaction
from django.http import Http404, JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .discord_bridge import SECRET, discord_id, error, payload
from .models import DiscordAppealNotice, DiscordBanCase
from .security import digest, limit, new_secret

State = DiscordAppealNotice.State


def configured():
    key = settings.DISCORD_APPEAL_KEY
    return bool(
        discord_id(settings.DISCORD_GUILD_ID)
        and SECRET.fullmatch(key)
        and key
        not in {
            settings.DISCORD_CONFIG_KEY,
            settings.DISCORD_MEMBER_KEY,
            settings.DISCORD_PUBLISHER_KEY,
        }
    )


@csrf_exempt
@require_POST
def endpoint(request, action):
    if not configured():
        raise Http404
    auth = request.headers.get("Authorization", "")
    if not auth.isascii() or not compare_digest(auth, f"Bearer {settings.DISCORD_APPEAL_KEY}"):
        return error("Unauthorized.", 401)
    return authorized_endpoint(request, action)


@limit("discord-appeals", 90, 60)
def authorized_endpoint(request, action):
    data = payload(request)
    if data is None:
        return error("Invalid request.")
    if action == "case":
        return register_case(data)
    if action == "claim":
        return claim() if set(data) == {"guild_id"} else error("Invalid claim.")
    if action == "ack":
        return acknowledge(data)
    raise Http404


@transaction.atomic
def register_case(data):
    number = data.get("case_number")
    subject = discord_id(data.get("subject_id"))
    issuer = discord_id(data.get("issuer_id"))
    timestamp = data.get("applied_at")
    try:
        applied = (
            parse_datetime(timestamp)
            if isinstance(timestamp, str) and len(timestamp) < 50
            else None
        )
    except (ValueError, OverflowError):
        applied = None
    if (
        type(number) is not int
        or not 0 < number < 2**63
        or not subject
        or not issuer
        or applied is None
        or timezone.is_naive(applied)
        or applied > timezone.now() + timedelta(minutes=5)
    ):
        return error("Invalid ban case.")
    case, created = DiscordBanCase.objects.get_or_create(
        guild_id=data["guild_id"],
        case_number=number,
        defaults={"subject_id": subject, "issuer_id": issuer, "applied_at": applied},
    )
    if not created and (case.subject_id, case.issuer_id, case.applied_at) != (
        subject,
        issuer,
        applied,
    ):
        return error("Ban case conflicts with the existing record.", 409)
    return JsonResponse({"case_id": case.pk, "created": created})


@transaction.atomic
def claim():
    now = timezone.now()
    notices = DiscordAppealNotice.objects.filter(appeal__guild_id=settings.DISCORD_GUILD_ID)
    notices.filter(state=State.SENDING, started_at__lte=now - timedelta(minutes=2)).update(
        state=State.UNCERTAIN
    )
    row = notices.filter(state=State.QUEUED).select_related("appeal__case").order_by("pk").first()
    if row is None:
        return JsonResponse({"notification": None})
    receipt = new_secret()
    row.state = State.SENDING
    row.receipt_digest = digest("appeal-notice", receipt)
    row.started_at = now
    row.save(update_fields=["state", "receipt_digest", "started_at"])
    path = reverse("appeal_review", args=[row.appeal.reference])
    return JsonResponse(
        {
            "notification": {
                "id": row.pk,
                "receipt": receipt,
                "url": f"{settings.ORIGIN}{path}",
                "case_number": row.appeal.case.case_number if row.appeal.case_id else None,
            }
        }
    )


@transaction.atomic
def acknowledge(data):
    pk, receipt, outcome = data.get("id"), data.get("receipt"), data.get("outcome")
    if (
        type(pk) is not int
        or not 0 < pk < 2**63
        or not isinstance(receipt, str)
        or not SECRET.fullmatch(receipt)
        or not isinstance(outcome, str)
        or outcome not in {State.SENT, State.FAILED, State.UNCERTAIN}
    ):
        return error("Invalid receipt.")
    updated = DiscordAppealNotice.objects.filter(
        pk=pk,
        appeal__guild_id=data["guild_id"],
        state__in=(State.SENDING, State.UNCERTAIN),
        receipt_digest=digest("appeal-notice", receipt),
    ).update(state=outcome, receipt_digest="")
    return JsonResponse({"recorded": True}) if updated else error("Unknown receipt.", 409)
