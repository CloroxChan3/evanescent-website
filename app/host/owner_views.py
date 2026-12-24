"""Owner-only invitations, quota changes, audit trail, and media administration."""

import re

from django.conf import settings
from django.core.paginator import Paginator
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .access import protect
from .media_views import image_file
from .models import Audit, Invite, Media, Member, UploadKey
from .owner_accounts import OwnerActionError, change_access, make_invite
from .quota import (
    account_used,
    legacy_total,
    member_count,
    pending_invites,
    pool_total,
    shared_total,
)
from .security import (
    MAX_MEMBERS,
    MEMBER_CAP,
    MEMBER_POOL_CAP,
    OWNER_CAP,
    TOTAL_CAP,
)
from .vault_cleanup import hide_and_queue


def audit(request, event, subject, reason=""):
    Audit.objects.create(actor=request.user, event=event, subject=str(subject), reason=reason)


@protect(owner=True)
@require_GET
def owner(request):
    """Show the owner dashboard, including a bounded page of audit entries."""
    members = (
        Member.objects.select_related("user")
        .exclude(user__is_staff=True)
        .order_by("user__email")[:250]
    )
    for row in members:
        row.used = account_used(row)
    audit_pages = Paginator(Audit.objects.order_by("-created_at", "-pk"), 10)
    audit_page = audit_pages.get_page(request.GET.get("audit_page"))
    return render(
        request,
        "owner.html",
        {
            "members": members,
            "invites": Invite.objects.order_by("-created_at")[:30],
            "used": shared_total(),
            "total_cap": TOTAL_CAP,
            "owner_used": pool_total(True) + legacy_total(),
            "owner_cap": OWNER_CAP,
            "member_used": pool_total(False),
            "member_pool_cap": MEMBER_POOL_CAP,
            "member_count": member_count(),
            "max_members": MAX_MEMBERS,
            "pending_count": pending_invites().count(),
            "audit": audit_page,
            "audit_page_range": audit_pages.get_elided_page_range(
                audit_page.number, on_each_side=1, on_ends=1
            ),
        },
    )


@protect(owner=True)
@require_POST
def create_invite(request):
    email = request.POST.get("email", "").strip().lower()
    try:
        token = make_invite(request.user, email)
    except OwnerActionError as exc:
        return HttpResponse(str(exc), status=exc.status)
    return render(
        request,
        "invite.html",
        {"code": token, "email": email, "invite_link": settings.ORIGIN + "/signup/?code=" + token},
    )


@protect(owner=True)
@require_POST
def revoke_invite(request, pk):
    with transaction.atomic():
        count = Invite.objects.filter(pk=pk, claimed_by=None, revoked_at=None).update(
            revoked_at=timezone.now()
        )
        if count:
            audit(request, "invite revoked", pk)
    return redirect("owner")


@protect(owner=True)
@require_POST
def manage_member(request, pk):
    member = get_object_or_404(Member.objects.select_related("user"), pk=pk, user__is_staff=False)
    action = request.POST.get("action")
    with transaction.atomic():
        if action in {"suspend", "restore"}:
            try:
                change_access(request.user, member.pk, action)
            except OwnerActionError as exc:
                return HttpResponse(str(exc), status=exc.status)
            return redirect("owner")
        elif action == "revoke_keys":
            UploadKey.objects.filter(member=member, revoked_at=None).update(
                revoked_at=timezone.now()
            )
        elif action == "set_cap":
            raw = request.POST.get("cap", "")
            if not re.fullmatch(r"[0-9]{1,4}", raw) or not 1 <= int(raw) <= MEMBER_CAP // 1_000_000:
                return HttpResponse("Enter a cap from 1 to 1000 MB.", status=400)
            member.cap_bytes = int(raw) * 1_000_000
            member.save(update_fields=["cap_bytes"])
        else:
            return HttpResponse("Unknown action.", status=400)
        audit(request, action, member.pk, str(member.cap_bytes) if action == "set_cap" else "")
    return redirect("owner")


@protect(owner=True)
@require_GET
def member_inventory(request, pk):
    member = get_object_or_404(Member.objects.select_related("user"), pk=pk, user__is_staff=False)
    files = Media.objects.filter(owner=member, deleted_at=None).order_by("-created_at")[:100]
    return render(request, "inspect.html", {"member": member, "files": files})


@protect(owner=True)
@require_POST
def inspect_file(request, pk):
    media = get_object_or_404(Media, pk=pk, deleted_at=None)
    reason = request.POST.get("reason", "").strip()[:200]
    if len(reason) < 5:
        return HttpResponse("Enter a reason before opening a private file.", status=400)
    audit(request, "owner previewed media", media.pk, reason)
    return image_file(media)


@protect(owner=True)
@require_POST
def admin_remove(request, pk):
    reason = request.POST.get("reason", "").strip()[:200]
    if len(reason) < 5 or request.POST.get("confirm") != "delete":
        return HttpResponse("A reason and explicit confirmation are required.", status=400)
    with transaction.atomic():
        media = get_object_or_404(Media, pk=pk, deleted_at=None)
        hide_and_queue(media)
        audit(request, "owner deleted media", media.pk, reason)
    return redirect("inventory", pk=media.owner_id)
