"""MFA-only appeal review with limited reviewer access and no Discord writes."""

from django.conf import settings
from django.db import transaction
from django.db.models import F, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods

from moderation.api import available as moderation_available
from moderation.queue import enqueue_approved_appeal

from .access import protect
from .appeal_public import OPEN, enabled
from .discord_bridge import discord_id
from .models import Audit, DiscordAccount, DiscordAppeal, DiscordAppealReview

Status = DiscordAppeal.Status


def reviewer_links():
    return DiscordAccount.objects.filter(
        Q(member__user__is_staff=True) | Q(member__discordappealreviewer__isnull=False),
        member__user__is_active=True,
        member__verified_on__isnull=False,
        member__encrypted_totp__isnull=False,
        session_version=F("member__session_version"),
    )


def permitted(request):
    if not enabled():
        raise Http404
    if request.user.is_staff:
        return bool(request.session.get("owner_mfa"))
    if not hasattr(request.member, "discordappealreviewer"):
        raise Http404
    return bool(request.session.get("appeal_mfa"))


@protect()
@require_GET
def inbox(request):
    if not permitted(request):
        return redirect("login")
    rows = DiscordAppeal.objects.filter(guild_id=settings.DISCORD_GUILD_ID).select_related("case")
    return render(
        request,
        "appeal_inbox.html",
        {
            "pending": rows.filter(status__in=OPEN).order_by("submitted_at")[:50],
            "closed": rows.exclude(status__in=OPEN).order_by("-submitted_at")[:20],
        },
    )


def decision_context(appeal, identity):
    issuer = appeal.case.issuer_id if appeal.case_id else appeal.manual_issuer_id
    alternatives = reviewer_links().exclude(discord_id__in=(identity, issuer, appeal.subject_id))
    return issuer, alternatives.exists()


def review_page(request, appeal, message="", status=200):
    link = reviewer_links().filter(member=request.member).first()
    identity = link.discord_id if link else ""
    issuer, independent = decision_context(appeal, identity)
    return render(
        request,
        "appeal_review.html",
        {
            "appeal": appeal,
            "reviews": appeal.reviews.order_by("pk"),
            "review_error": message,
            "reviewer_linked": bool(identity),
            "is_open": appeal.status in OPEN,
            "has_verification": bool(appeal.case_id or appeal.manually_verified_at),
            "can_attest": not independent if identity else False,
            "conflicted": issuer == identity and bool(issuer),
        },
        status=status,
    )


@protect()
@require_http_methods(["GET", "POST"])
def detail(request, reference):
    if not permitted(request):
        return redirect("login")
    with transaction.atomic():
        appeal = get_object_or_404(
            DiscordAppeal.objects.select_related("case"),
            reference=reference,
            guild_id=settings.DISCORD_GUILD_ID,
        )
        if request.method == "GET":
            return review_page(request, appeal)
        link = reviewer_links().filter(member=request.member).first()
        if link is None:
            return review_page(
                request, appeal, "Link your Discord account before making a decision.", 403
            )
        if appeal.status not in OPEN or link.discord_id == appeal.subject_id:
            return review_page(request, appeal, "You cannot change this appeal.", 409)
        if request.POST.get("action") == "verify":
            return verify_manual(request, appeal)
        return record_review(request, appeal, link.discord_id)


def verify_manual(request, appeal):
    if not request.user.is_staff or appeal.case_id or appeal.manually_verified_at:
        return review_page(request, appeal, "This verification is unavailable.", 409)
    raw_issuer = request.POST.get("issuer", "").strip()
    issuer = discord_id(raw_issuer) if raw_issuer else ""
    if issuer is None or request.POST.get("confirmed_ban") != "yes":
        return review_page(
            request, appeal, "Confirm the current ban in Discord before verifying.", 400
        )
    appeal.manually_verified_at = timezone.now()
    appeal.manual_issuer_id = issuer
    appeal.save(update_fields=["manually_verified_at", "manual_issuer_id"])
    Audit.objects.create(
        actor=request.user, event="Discord appeal ban verified", subject=str(appeal.pk)
    )
    return redirect("appeal_review", reference=appeal.reference)


def record_review(request, appeal, identity):
    if not (appeal.case_id or appeal.manually_verified_at):
        return review_page(request, appeal, "Verify the current ban before reviewing.", 409)
    decision = request.POST.get("decision", "")
    reason = request.POST.get("reason", "").strip()
    note = request.POST.get("fallback_note", "").strip()
    if decision not in {Status.ACCEPTED, Status.DENIED} or not 10 <= len(reason) <= 800:
        return review_page(
            request, appeal, "Enter a decision and a reason the applicant can read.", 400
        )
    issuer, another = decision_context(appeal, identity)
    first = appeal.reviews.order_by("pk").first()
    previous_reviewer = first and (
        first.reviewer_discord_id == identity or first.reviewer_id == request.member.pk
    )
    if first is None and another:
        finalize = False
    elif first and not previous_reviewer and identity != issuer:
        finalize = True
    elif another:
        return review_page(request, appeal, "A different, independent reviewer must decide.", 409)
    else:
        if not 10 <= len(note) <= 400:
            return review_page(
                request, appeal, "Explain why independent review is unavailable.", 400
            )
        finalize = True
    try:
        with transaction.atomic():
            review = DiscordAppealReview.objects.create(
                appeal=appeal, reviewer=request.member, reviewer_discord_id=identity, decision=decision,
                reason=reason,
                fallback_note=(
                    note if finalize and not another and
                    (first is None or previous_reviewer or identity == issuer) else ""
                ),
                finalized=finalize,
            )
            appeal.status = decision if finalize else Status.SECOND
            appeal.public_reason = reason if finalize else ""
            appeal.save(update_fields=["status", "public_reason"])
            if finalize and decision == Status.ACCEPTED:
                if not moderation_available():
                    raise ValueError("The unban connection is unavailable. The appeal was not decided.")
                enqueue_approved_appeal(review=review)
            Audit.objects.create(
                actor=request.user, event="Discord appeal decided" if finalize else "Discord appeal reviewed",
                subject=str(appeal.pk),
            )
    except ValueError as exc:
        appeal.refresh_from_db()
        return review_page(request, appeal, str(exc), 409)
    return redirect("appeal_review", reference=appeal.reference)
