"""Anonymous entry point and Discord-verified appeal submission."""

from hmac import compare_digest

from django.conf import settings
from django.db import transaction
from django.db.models import OuterRef, Subquery
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from moderation.models import UnbanJob

from . import appeal_api, appeal_oauth
from .discord_bridge import SECRET, discord_id
from .models import DiscordAppeal, DiscordAppealNotice, DiscordBanCase
from .security import claim_cooldown, digest, limit, new_secret

STATE_LIFE = 600
IDENTITY_LIFE = 1800
SESSION_STATE = "appeal_oauth_state"
SESSION_IDENTITY = "appeal_identity"
OPEN = (DiscordAppeal.Status.SUBMITTED, DiscordAppeal.Status.SECOND)


def clock():
    return int(timezone.now().timestamp())


def enabled():
    return bool(
        appeal_api.configured()
        and discord_id(settings.APPEAL_OAUTH_CLIENT_ID)
        and settings.APPEAL_OAUTH_CLIENT_SECRET
    )


def applicant(request):
    identity = request.session.get(SESSION_IDENTITY)
    if (
        not identity
        or identity["until"] <= clock()
        or identity["guild"] != settings.DISCORD_GUILD_ID
    ):
        return None
    return identity["subject"]


def show(request, message="", status=200):
    subject = applicant(request)
    prior = DiscordAppeal.objects.none()
    cases = DiscordBanCase.objects.none()
    if subject:
        prior = DiscordAppeal.objects.filter(guild_id=settings.DISCORD_GUILD_ID, subject_id=subject)
        cases = DiscordBanCase.objects.filter(
            guild_id=settings.DISCORD_GUILD_ID, subject_id=subject, discordappeal__isnull=True
        ).order_by("-applied_at")[:10]
    return render(
        request,
        "appeal_public.html",
        {
            "identified": bool(subject),
            "open_appeal": prior.filter(status__in=OPEN).exists(),
            "prior": prior.order_by("-submitted_at")[:10],
            "cases": cases,
            "appeal_error": message,
        },
        status=status,
    )


@require_GET
@limit("appeal-oauth-start", 20, 300)
def start(request):
    if not enabled():
        raise Http404
    state = new_secret()
    request.session.pop(SESSION_IDENTITY, None)
    request.session[SESSION_STATE] = {
        "hash": digest("appeal-oauth", state),
        "until": clock() + STATE_LIFE,
    }
    return redirect(appeal_oauth.authorize_url(state))


@require_GET
@limit("appeal-oauth-callback", 25, 300)
def callback(request):
    if not enabled():
        raise Http404
    stored = request.session.pop(SESSION_STATE, None)
    state, code = request.GET.get("state", ""), request.GET.get("code", "")
    if (
        not stored
        or stored["until"] <= clock()
        or not SECRET.fullmatch(state)
        or not compare_digest(stored["hash"], digest("appeal-oauth", state))
        or not 1 <= len(code) <= 512
        or not claim_cooldown("appeal-oauth-consumed", stored["hash"], STATE_LIFE)
    ):
        return show(request, "Discord sign-in expired or was canceled. Please try again.", 400)
    try:
        subject = appeal_oauth.identify(code)
    except appeal_oauth.ERRORS:
        return show(request, "Could not confirm your Discord account. Please try again.", 400)
    request.session.cycle_key()
    request.session[SESSION_IDENTITY] = {
        "subject": subject,
        "guild": settings.DISCORD_GUILD_ID,
        "until": clock() + IDENTITY_LIFE,
    }
    return redirect("appeal_public")


@require_POST
def clear(request):
    request.session.pop(SESSION_IDENTITY, None)
    request.session.pop(SESSION_STATE, None)
    return redirect("appeal_public")


@require_http_methods(["GET", "POST"])
@limit("appeal-public", 50, 300)
def entry(request):
    if not enabled():
        raise Http404
    if request.method == "GET":
        return show(request)
    subject = applicant(request)
    if not subject:
        return show(request, "Sign in with Discord first.", 403)
    statement = request.POST.get("statement", "").strip()
    selected = request.POST.get("case", "")
    if not 10 <= len(statement) <= 3000:
        return show(request, "Enter an appeal between 10 and 3,000 characters.", 400)
    case = None
    guild = settings.DISCORD_GUILD_ID
    if selected:
        if len(selected) > 19 or not selected.isascii() or not selected.isdecimal():
            return show(request, "Choose a case shown on this page.", 400)
        case = DiscordBanCase.objects.filter(
            pk=selected, guild_id=guild, subject_id=subject, discordappeal__isnull=True
        ).first()
        if case is None:
            return show(request, "Choose a case shown on this page.", 400)
    with transaction.atomic():
        if DiscordAppeal.objects.filter(
            guild_id=guild, subject_id=subject, status__in=OPEN
        ).exists():
            return show(request, "You already have an appeal awaiting review.", 409)
        if not claim_cooldown("appeal-submit", f"{guild}:{subject}", 300):
            return show(request, "Wait five minutes before sending another appeal.", 429)
        row = DiscordAppeal.objects.create(
            reference=new_secret(),
            guild_id=guild,
            subject_id=subject,
            statement=statement,
            case=case,
        )
        DiscordAppealNotice.objects.create(appeal=row)
    return redirect("appeal_public")


def navigation(_request):
    return {"appeals_enabled": enabled()}
