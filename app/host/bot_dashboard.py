"""Owner-only bot module settings and read-only service configuration."""
from hmac import compare_digest

from django.conf import settings
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST

from .access import protect
from .bot_configuration import CHANNELS, MODULES, RSS_FEEDS, TEXT, defaults, validate
from .discord_bridge import SECRET, configured, payload
from .models import Audit, DiscordBotConfiguration

LABELS = {
    "log_channel": "Moderation log channel ID",
    "welcome_channel": "Welcome channel ID",
    "farewell_channel": "Farewell channel ID",
    "voice_lobby": "Join-to-create voice channel ID",
    "ticket_category": "Private ticket category ID",
    "feed_channel": "Feed announcement channel ID",
    "auto_role": "Automatic member role ID",
    "self_role": "Self-service role ID",
    "raid_role": "Reserved raid role ID",
    "welcome_text": "Welcome message ({user})",
    "farewell_text": "Farewell message ({user})",
    "words": "Blocked terms (comma-separated)",
    "github_repo": "GitHub owner/repository",
}


def available():
    key = settings.DISCORD_CONFIG_KEY
    return bool(configured() and SECRET.fullmatch(key) and key not in {
        settings.DISCORD_MEMBER_KEY, settings.DISCORD_PUBLISHER_KEY
    })


def get_config():
    return DiscordBotConfiguration.objects.get_or_create(
        guild_id=settings.DISCORD_GUILD_ID, defaults={"data": defaults()}
    )[0]


def display(request, row, data, error=None, saved=False):
    return render(request, "bot_dashboard.html", {
        "modules": [(key, label, data["modules"][key]) for key, label in MODULES.items()],
        "ids": [(key, LABELS[key], data[key]) for key in CHANNELS if key != "raid_role"],
        "texts": [(key, LABELS[key], data[key], TEXT[key]) for key in TEXT if key != "rss_feed"],
        "feeds": RSS_FEEDS.items(), "data": data,
        "online": bool(row.last_poll and (timezone.now()-row.last_poll).total_seconds() < 90),
        "last_poll": row.last_poll, "guild_id": row.guild_id, "configured": available(),
        "error": error, "saved": saved,
    }, status=400 if error else 200)


@protect(owner=True)
@require_http_methods(["GET", "POST"])
def dashboard(request):
    if not available():
        return render(request, "bot_setup.html")
    row = get_config()
    if request.method == "GET":
        return display(request, row, row.data, saved=request.session.pop("bot_configuration_saved", False))
    data = defaults()
    data["modules"] = {key: request.POST.get(f"module_{key}") == "on" for key in MODULES}
    for field in (*CHANNELS, *TEXT):
        data[field] = request.POST.get(field, "").strip()
    data["block_links"] = request.POST.get("block_links") == "on"
    try:
        for name in ("spam_limit", "raid_limit"):
            data[name] = int(request.POST.get(name, ""))
        validate(data)
        if data["modules"]["automod"] and (not data["modules"]["logging"] or not data["log_channel"]):
            raise ValueError("Enable activity logs and configure a private log channel for join-rate alerts.")
    except ValueError as exc:
        return display(request, row, data, str(exc))
    with transaction.atomic():
        DiscordBotConfiguration.objects.filter(pk=row.pk).update(data=data, updated_at=timezone.now())
        Audit.objects.create(actor=request.user, event="discord bot configuration updated", subject=row.guild_id)
    request.session["bot_configuration_saved"] = True
    return redirect("bot_dashboard")


@csrf_exempt
@require_POST
def config_api(request):
    if not available():
        raise Http404
    authorization = request.headers.get("Authorization", "")
    if not authorization.isascii() or not compare_digest(authorization, f"Bearer {settings.DISCORD_CONFIG_KEY}"):
        return JsonResponse({"error": "Unauthorized."}, status=401)
    data = payload(request)
    if data != {"guild_id": settings.DISCORD_GUILD_ID}:
        return JsonResponse({"error": "Invalid guild."}, status=403)
    row = get_config()
    DiscordBotConfiguration.objects.filter(pk=row.pk).update(last_poll=timezone.now())
    response = JsonResponse(row.data)
    response["Cache-Control"] = "no-store"
    return response
