"""Discord identity linking, quota lookups, and the private announcement queue."""

import json
import re
from datetime import timedelta
from functools import wraps
from hmac import compare_digest

from django.conf import settings
from django.core.exceptions import RequestDataTooBig
from django.db import transaction
from django.db.models import F
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from .access import protect
from .discord_owner import confirm_approval, request_approval
from .models import (
    Audit,
    DiscordAccount,
    DiscordAnnouncement,
    DiscordDestination,
    DiscordLinkCode,
    DiscordOwnerApproval,
    Member,
)
from .owner_accounts import OwnerActionError
from .quota import account_cap, account_used, pending_invites, shared_total
from .security import MAX_MEMBERS, TOTAL_CAP, claim_cooldown, digest, limit, new_secret

SNOWFLAKE = re.compile(r"[1-9][0-9]{16,19}")
SECRET = re.compile(r"[A-Za-z0-9_-]{43}")
Status = DiscordAnnouncement.Status
OWNER_ACTIONS = frozenset({"host", "owner-request", "owner-confirm", "channel"})
SERVICE_SCOPES = ("member", "owner", "publisher", "config", "appeal", "moderation")


def discord_id(value):
    return value if isinstance(value, str) and SNOWFLAKE.fullmatch(value) else None


def service_key(scope):
    if scope not in SERVICE_SCOPES:
        raise ValueError("Unknown Discord service scope")
    return getattr(settings, f"DISCORD_{scope.upper()}_KEY")


def scope_configured(scope):
    key = service_key(scope)
    return bool(
        discord_id(settings.DISCORD_GUILD_ID)
        and SECRET.fullmatch(key)
        and all(key != service_key(other) for other in SERVICE_SCOPES if other != scope)
    )


def configured():
    # Owner operations have their own optional scope, independent of linking.
    return scope_configured("member") and scope_configured("publisher")


def error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def audit(member, event, subject):
    Audit.objects.create(actor=member.user, event=event, subject=str(subject))


def set_destination(member, channel):
    if channel:
        DiscordDestination.objects.update_or_create(
            guild_id=settings.DISCORD_GUILD_ID, defaults={"channel_id": channel}
        )
    else:
        DiscordDestination.objects.filter(pk=settings.DISCORD_GUILD_ID).delete()
    # Old posts must not appear in a new destination, even if a previous channel is reused.
    DiscordAnnouncement.objects.filter(
        guild_id=settings.DISCORD_GUILD_ID, status__in=(Status.QUEUED, Status.SENDING)
    ).exclude(channel_id=channel or "").update(status=Status.CANCELED, receipt_digest="")
    audit(member, "discord destination changed", channel or "disabled")


def render_settings(request, *, code=None, notice=None, status=200, submitted_channel=None):
    member = request.member
    account = DiscordAccount.objects.filter(member=member).first()
    context = {
        "code": code,
        "notice": notice,
        "account": account,
        "link_expired": account is not None and account.session_version != member.session_version,
    }
    if member.user.is_staff:
        destination = DiscordDestination.objects.filter(pk=settings.DISCORD_GUILD_ID).first()
        context["destination"] = destination
        context["channel_value"] = (
            submitted_channel
            if submitted_channel is not None
            else (destination.channel_id if destination else "")
        )
        context["announcements"] = (
            DiscordAnnouncement.objects.filter(guild_id=settings.DISCORD_GUILD_ID)
            .select_related("post")
            .order_by("-pk")[:12]
        )
    return render(request, "discord_settings.html", context, status=status)


@transaction.atomic
def issue_link_code(member):
    if DiscordAccount.objects.filter(member=member).exists():
        return None, "Unlink the current account first.", 409
    if not claim_cooldown("discord-link-code", str(member.pk), 10):
        return None, "Wait before requesting another code.", 429
    # The raw code is shown once and never put in a URL.
    code = new_secret()
    DiscordLinkCode.objects.update_or_create(
        member=member,
        defaults={
            "digest": digest("discord-link", code),
            "expires_at": timezone.now() + timedelta(minutes=5),
            "session_version": member.session_version,
        },
    )
    return code, None, 200


@protect()
@require_http_methods(["GET", "POST"])
def web_settings(request):
    if not configured():
        raise Http404
    if request.method == "GET":
        return render_settings(request)
    member = request.member
    action = request.POST.get("action")
    if action == "link":
        code, notice, status = issue_link_code(member)
        return render_settings(request, code=code, notice=notice, status=status)
    if action == "unlink":
        with transaction.atomic():
            DiscordAccount.objects.filter(member=member).delete()
            DiscordLinkCode.objects.filter(member=member).delete()
            DiscordOwnerApproval.objects.filter(owner=member).delete()
            audit(member, "discord account unlinked", member.pk)
        return redirect("discord_settings")
    if action not in {"channel", "disable"} or not member.user.is_staff:
        raise Http404
    channel = None
    if action == "channel":
        entered = request.POST.get("channel_id", "").strip()[:30]
        channel = discord_id(entered)
        if channel is None:
            return render_settings(
                request, notice="Enter a Discord channel ID.", status=400, submitted_channel=entered
            )
    with transaction.atomic():
        set_destination(member, channel)
    return redirect("discord_settings")


def api_key(scope):
    def wrap(view):
        @wraps(view)
        @require_POST
        def guarded(request, *args, **kwargs):
            if not configured() or not scope_configured(scope):
                raise Http404
            key = service_key(scope)
            auth = request.headers.get("Authorization", "")
            if not auth.isascii() or not compare_digest(auth, f"Bearer {key}"):
                return error("Unauthorized.", 401)
            return view(request, *args, **kwargs)

        # These endpoints never use browser cookies for authentication.
        return csrf_exempt(guarded)

    return wrap


def payload(request):
    if request.content_type != "application/json":
        return None
    try:
        body = request.body
        value = json.loads(body) if len(body) <= 2048 else None
    except (RequestDataTooBig, ValueError, RecursionError):
        return None
    if isinstance(value, dict) and value.get("guild_id") == settings.DISCORD_GUILD_ID:
        return value
    return None


def linked_member(identity):
    if not discord_id(identity):
        return None
    account = (
        DiscordAccount.objects.select_related("member__user")
        .filter(
            discord_id=identity,
            member__user__is_active=True,
            member__verified_on__isnull=False,
            session_version=F("member__session_version"),
        )
        .first()
    )
    return account.member if account else None


def usage(member):
    used, limit = account_used(member), account_cap(member)
    return {"used_bytes": used, "limit_bytes": limit, "free_bytes": max(0, limit - used)}


@api_key("member")
@limit("discord-member", 90, 60)
def member_api(request, action):
    data = payload(request)
    if data is None or not discord_id(data.get("user_id")):
        return error("Invalid request.")
    identity = data["user_id"]
    if action == "link":
        return redeem_link(identity, data.get("code"))
    if action in OWNER_ACTIONS:
        return error("Owner service access required.", 403)
    if action != "storage":
        raise Http404
    member = linked_member(identity)
    if member is None:
        return error("Link your Media account first.", 404)
    return JsonResponse(usage(member))


@api_key("owner")
@limit("discord-owner", 90, 60)
def owner_api(request, action):
    if action not in OWNER_ACTIONS:
        raise Http404
    data = payload(request)
    if data is None or not discord_id(data.get("user_id")):
        return error("Invalid request.")
    identity = data["user_id"]
    if not settings.DISCORD_OWNER_ID or identity != settings.DISCORD_OWNER_ID:
        return error("Owner access required.", 403)
    member = linked_member(identity)
    if member is None or not member.user.is_staff:
        return error("Owner access required.", 403)
    if action == "host":
        audit(member, "discord host storage viewed", settings.DISCORD_GUILD_ID)
        rows = Member.objects.select_related("user").order_by("pk")[: MAX_MEMBERS + 1]
        return JsonResponse(
            {
                "members": [
                    {
                        "id": row.pk,
                        "handle": row.handle or f"Member {row.pk}",
                        "active": row.user.is_active,
                        "owner": row.user.is_staff,
                        "delete_after": row.delete_after,
                        **usage(row),
                    }
                    for row in rows
                ],
                "used_bytes": shared_total(),
                "limit_bytes": TOTAL_CAP,
                "pending_invites": pending_invites().count(),
            }
        )
    if action in {"owner-request", "owner-confirm"}:
        try:
            result = (
                request_approval(member, identity, data)
                if action == "owner-request"
                else confirm_approval(member, identity, data.get("code"))
            )
        except OwnerActionError as exc:
            return error(str(exc), exc.status)
        return JsonResponse(result) if result is not None else error("Invalid or expired code.")
    if action == "channel":
        channel = discord_id(data.get("channel_id"))
        if channel is None:
            return error("Enter a Discord channel ID.")
        with transaction.atomic():
            set_destination(member, channel)
        return JsonResponse({"channel_id": channel})
    raise Http404


@transaction.atomic
def redeem_link(identity, code):
    if not isinstance(code, str) or not SECRET.fullmatch(code):
        return error("Invalid or expired code.", 400)
    candidate = (
        DiscordLinkCode.objects.select_related("member__user")
        .filter(digest=digest("discord-link", code), expires_at__gt=timezone.now())
        .first()
    )
    if (
        not candidate
        or not candidate.member.user.is_active
        or not candidate.member.verified_on
        or candidate.session_version != candidate.member.session_version
    ):
        return error("Invalid or expired code.")
    if (
        DiscordAccount.objects.filter(discord_id=identity).exists()
        or DiscordAccount.objects.filter(member=candidate.member).exists()
    ):
        return error("Unlink the current account first.", 409)
    DiscordAccount.objects.create(
        member=candidate.member, discord_id=identity, session_version=candidate.session_version
    )
    candidate.delete()
    return JsonResponse({"linked": True})


def queue_announcement(post):
    """Queue one notice per post, only for a channel set at publication."""
    if not configured() or not post.published_at or post.published_at > timezone.now():
        return
    destination = DiscordDestination.objects.filter(pk=settings.DISCORD_GUILD_ID).first()
    if destination:
        DiscordAnnouncement.objects.get_or_create(
            post=post,
            defaults={"guild_id": destination.guild_id, "channel_id": destination.channel_id},
        )


def cancel_announcement(post):
    DiscordAnnouncement.objects.filter(
        post=post, status__in=(Status.QUEUED, Status.SENDING)
    ).update(status=Status.CANCELED, receipt_digest="")


@api_key("publisher")
@limit("discord-publisher", 45, 60)
def publisher_api(request, action):
    data = payload(request)
    if data is None:
        return error("Invalid request.")
    if action == "claim":
        return claim_announcement()
    if action == "authorize":
        return authorize_announcement(data)
    if action == "finish":
        return finish_announcement(data)
    raise Http404


@transaction.atomic
def claim_announcement():
    now = timezone.now()
    guild = settings.DISCORD_GUILD_ID
    DiscordAnnouncement.objects.filter(
        guild_id=guild, status=Status.DISPATCHING, started_at__lte=now - timedelta(minutes=2)
    ).update(status=Status.UNCERTAIN)
    DiscordAnnouncement.objects.filter(
        guild_id=guild, status=Status.SENDING, started_at__lte=now - timedelta(minutes=2)
    ).update(status=Status.FAILED, receipt_digest="")
    destination = DiscordDestination.objects.filter(pk=guild).first()
    row = None
    if destination:
        row = (
            DiscordAnnouncement.objects.select_related("post")
            .filter(
                guild_id=guild,
                channel_id=destination.channel_id,
                status=Status.QUEUED,
                post__published_at__lte=now,
            )
            .order_by("pk")
            .first()
        )
    if not row:
        return JsonResponse({"announcement": None})
    receipt = new_secret()
    row.status = Status.SENDING
    row.started_at = now
    row.receipt_digest = digest("discord-receipt", receipt)
    row.save(update_fields=["status", "started_at", "receipt_digest"])
    return JsonResponse(
        {
            "announcement": {
                "id": row.pk,
                "receipt": receipt,
                "channel_id": row.channel_id,
            }
        }
    )


def receipt_rows(data):
    pk, receipt = data.get("id"), data.get("receipt")
    if (
        type(pk) is not int
        or not 0 < pk < 2**63
        or not isinstance(receipt, str)
        or not SECRET.fullmatch(receipt)
    ):
        return None
    return DiscordAnnouncement.objects.filter(
        pk=pk,
        guild_id=settings.DISCORD_GUILD_ID,
        receipt_digest=digest("discord-receipt", receipt),
    )


@transaction.atomic
def authorize_announcement(data):
    rows = receipt_rows(data)
    if rows is None:
        return error("Invalid receipt.")
    now = timezone.now()
    destination = DiscordDestination.objects.filter(pk=settings.DISCORD_GUILD_ID).first()
    if not destination:
        return error("Announcement canceled.", 409)
    row = (
        rows.select_related("post")
        .filter(
            status=Status.SENDING,
            channel_id=destination.channel_id,
            post__published_at__lte=now,
            started_at__gt=now - timedelta(minutes=2),
        )
        .first()
    )
    if row is None:
        return error("Announcement is no longer available.", 409)
    # Commit the handoff before the network call. A lost acknowledgement must not trigger a resend.
    row.status = Status.DISPATCHING
    row.started_at = now
    row.save(update_fields=["status", "started_at"])
    return JsonResponse(
        {
            "title": row.post.title,
            "summary": row.post.summary,
            "url": f"{settings.BLOG_ORIGIN}/posts/{row.post.slug}/",
        }
    )


@transaction.atomic
def finish_announcement(data):
    rows = receipt_rows(data)
    outcome = data.get("outcome")
    if (
        rows is None
        or not isinstance(outcome, str)
        or outcome not in {Status.SENT, Status.FAILED, Status.UNCERTAIN}
    ):
        return error("Invalid receipt.")
    message = discord_id(data.get("message_id"))
    if outcome == Status.SENT and not message:
        return error("Discord message ID required.")
    statuses = {
        Status.FAILED: (Status.DISPATCHING, Status.SENDING),
        Status.SENT: (Status.DISPATCHING, Status.UNCERTAIN),
        Status.UNCERTAIN: (Status.DISPATCHING,),
    }[outcome]
    updated = rows.filter(status__in=statuses).update(
        status=outcome, receipt_digest="", discord_message_id=message or ""
    )
    return JsonResponse({"recorded": True}) if updated else error("Unknown receipt.", 409)
