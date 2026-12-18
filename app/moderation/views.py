"""Owner-facing case search and explicit confirmation for ban reversal."""

from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Exists, OuterRef, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from host.access import protect

from .api import MAX_INTEGER, available
from .models import ModerationCase, UnbanJob
from .queue import CLAIM_WINDOW, enqueue_unban


@protect(owner=True)
@require_http_methods(["GET", "POST"])
def dashboard(request):
    guild_id = settings.DISCORD_GUILD_ID
    newer_ban = ModerationCase.objects.filter(
        guild_id=guild_id,
        subject_id=OuterRef("subject_id"),
        number__gt=OuterRef("number"),
        action=ModerationCase.Action.BAN,
    ).exclude(status=ModerationCase.Status.FAILED)
    cases = (
        ModerationCase.objects.filter(guild_id=guild_id)
        .annotate(superseded=Exists(newer_ban))
        .select_related("unban_job")
        .order_by("-number")
    )
    # A reason search can contain sensitive details; do not put it in the URL.
    term = request.POST.get("q", "").strip()[:100]
    if term:
        match = Q(subject_id=term) | Q(actor_id=term) | Q(reason__icontains=term)
        number = term.removeprefix("#")
        if number.isascii() and number.isdecimal() and int(number) <= MAX_INTEGER:
            match |= Q(number=int(number))
        cases = cases.filter(match)
    selected_action = request.POST.get("action", "")
    if selected_action in ModerationCase.Action.values:
        cases = cases.filter(action=selected_action)
    else:
        selected_action = ""
    return render(request, "moderation/cases.html", {
        "cases": Paginator(cases, 20).get_page(request.POST.get("page")),
        "configured": available(),
        "guild_id": guild_id,
        "term": term,
        "actions": ModerationCase.Action.choices,
        "selected_action": selected_action,
        "claim_cutoff": timezone.now() - CLAIM_WINDOW,
    })


@protect(owner=True)
@require_POST
def request_unban(request, number):
    if not available() or not 1 <= number <= MAX_INTEGER:
        raise Http404
    case = get_object_or_404(ModerationCase, guild_id=settings.DISCORD_GUILD_ID, number=number)
    if request.POST.get("confirm") != "yes":
        return render(request, "moderation/unban_error.html", {
            "error": "Confirm this request before queuing an unban.",
        }, status=400)
    try:
        enqueue_unban(case=case, actor=request.user, source=UnbanJob.Source.MANUAL)
    except ValueError as exc:
        return render(request, "moderation/unban_error.html", {"error": str(exc)}, status=409)
    return redirect("moderation_cases")
