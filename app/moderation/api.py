"""Bot-only snapshot and queue endpoints, scoped to one configured server."""

from datetime import timezone
from hmac import compare_digest

from django.conf import settings
from django.db import transaction
from django.http import Http404, JsonResponse
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from host.discord_bridge import SECRET, discord_id, payload

from .models import ModerationCase
from .queue import TERMINAL_OUTCOMES, ack_unban, claim_unban

RECORD_FIELDS = {
    "guild_id", "number", "subject_id", "actor_id", "action", "status", "reason",
    "created_at", "revision",
}
SNAPSHOT_FIELDS = ("subject_id", "actor_id", "action", "created_at")
MAX_INTEGER = (1 << 53) - 1


def available():
    key = settings.DISCORD_MODERATION_KEY
    other_keys = (
        settings.DISCORD_MEMBER_KEY,
        settings.DISCORD_PUBLISHER_KEY,
        settings.DISCORD_CONFIG_KEY,
        settings.DISCORD_APPEAL_KEY,
    )
    return bool(discord_id(settings.DISCORD_GUILD_ID) and SECRET.fullmatch(key)
                and key not in other_keys)


def positive_integer(value):
    return type(value) is int and 1 <= value <= MAX_INTEGER


def revision_number(value):
    return type(value) is int and 0 <= value <= MAX_INTEGER


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def parse_record(data):
    if set(data) != RECORD_FIELDS:
        return None
    try:
        created_at = parse_datetime(data["created_at"])
    except (OverflowError, TypeError, ValueError):
        return None
    reason = data["reason"]
    if (
        not positive_integer(data["number"])
        or not revision_number(data["revision"])
        or not discord_id(data["subject_id"])
        or not discord_id(data["actor_id"])
        or data["action"] not in ModerationCase.Action.values
        or data["status"] not in ModerationCase.Status.values
        or not isinstance(reason, str)
        or not 1 <= len(reason.strip()) <= 400
        or any(ord(c) < 32 and c not in "\n\t" for c in reason)
        or not created_at
        or created_at.utcoffset() is None
    ):
        return None
    if data["action"] == ModerationCase.Action.WARN and data["status"] != "applied":
        return None
    try:
        reason.encode("utf-8")
        created_at = created_at.astimezone(timezone.utc)
    except (UnicodeEncodeError, OverflowError):
        return None
    return {**data, "created_at": created_at, "reason": reason.strip()}


@transaction.atomic
def record(data):
    value = parse_record(data)
    if value is None:
        return error("Invalid case snapshot.")
    key = {name: value.pop(name) for name in ("guild_id", "number")}
    case, created = ModerationCase.objects.select_for_update().get_or_create(**key, defaults=value)
    if created:
        return JsonResponse({"ok": True})
    if any(getattr(case, field) != value[field] for field in SNAPSHOT_FIELDS):
        return error("Case identity differs from the saved case.", 409)
    if value["revision"] < case.revision:
        return JsonResponse({"ok": True})
    if value["revision"] == case.revision:
        if (case.reason, case.status) == (value["reason"], value["status"]):
            return JsonResponse({"ok": True})
        return error("Revision already recorded.", 409)
    if case.status in {"applied", "failed"} and case.status != value["status"]:
        return error("The definitive case outcome cannot be rewritten.", 409)
    if case.status == "unverified" and value["status"] == "pending":
        return error("The case cannot return to pending.", 409)
    ModerationCase.objects.filter(pk=case.pk, revision=case.revision).update(
        reason=value["reason"], status=value["status"], revision=value["revision"]
    )
    return JsonResponse({"ok": True})


@csrf_exempt
@require_POST
def moderation_api(request, action):
    if not available() or action not in {"record", "claim", "ack"}:
        raise Http404
    authorization = request.headers.get("Authorization", "")
    if not authorization.isascii() or not compare_digest(
        authorization, f"Bearer {settings.DISCORD_MODERATION_KEY}"
    ):
        return error("Unauthorized.", 401)
    data = payload(request)
    if data is None:
        return error("Invalid request or server.", 403)
    if action == "record":
        return record(data)
    if action == "claim":
        if set(data) != {"guild_id"}:
            return error("Invalid claim.")
        return JsonResponse({"job": claim_unban(data["guild_id"])})
    if set(data) != {"guild_id", "id", "receipt", "outcome"}:
        return error("Invalid acknowledgment.")
    receipt, outcome = data["receipt"], data["outcome"]
    if (
        not positive_integer(data["id"])
        or not isinstance(receipt, str)
        or not SECRET.fullmatch(receipt)
        or not isinstance(outcome, str)
        or outcome not in TERMINAL_OUTCOMES
    ):
        return error("Invalid acknowledgment.")
    if not ack_unban(
        guild_id=data["guild_id"], job_id=data["id"], receipt=receipt, outcome=outcome
    ):
        return error("No matching active claim.", 409)
    return JsonResponse({"ok": True})
