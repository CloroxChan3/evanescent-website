"""Owner-only invitations, quota changes, audit trail, and media administration."""

import re
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .access import protect
from .media_views import image_file
from .models import Audit, Invite, Media, Member, UploadKey
from .quota import legacy_total, member_count, pending_invites, pool_total, shared_total, totals
from .security import (
    MAX_MEMBERS,
    MEMBER_CAP,
    MEMBER_POOL_CAP,
    OWNER_CAP,
    TOTAL_CAP,
    digest,
    new_secret,
)

User = get_user_model()


def audit(request, event, subject, reason=""):
    Audit.objects.create(actor=request.user, event=event, subject=str(subject), reason=reason)


@protect(owner=True)
@require_GET
def owner(request):
    members = (
        Member.objects.select_related("user")
        .exclude(user__is_staff=True)
        .order_by("user__email")[:250]
    )
    for row in members:
        row.used = totals(row)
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
            "audit": Audit.objects.order_by("-created_at")[:30],
        },
    )


@protect(owner=True)
@require_POST
def create_invite(request):
    email = request.POST.get("email", "").strip().lower()
    try:
        if len(email) > 150:
            raise ValidationError("Too long")
        validate_email(email)
    except ValidationError:
        return HttpResponse("Enter a valid email.", status=400)
    token = new_secret()
    with transaction.atomic():
        if User.objects.filter(username=email).exists():
            return HttpResponse("This email already has an account.", status=409)
        if member_count() + pending_invites().exclude(email=email).count() >= MAX_MEMBERS:
            return HttpResponse(
                "All 15 member slots are occupied or reserved by pending invites.", status=409
            )
        Invite.objects.filter(email=email, revoked_at=None, claimed_by=None).update(
            revoked_at=timezone.now()
        )
        invite = Invite.objects.create(
            digest=digest("invite", token),
            email=email,
            expires_at=timezone.now() + timedelta(hours=48),
        )
        audit(request, "invite created", invite.pk)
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
            member.user.is_active = action == "restore"
            member.user.save(update_fields=["is_active"])
            if action == "suspend":
                member.session_version += 1
                member.save(update_fields=["session_version"])
                UploadKey.objects.filter(member=member, revoked_at=None).update(
                    revoked_at=timezone.now()
                )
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
        Media.objects.filter(pk=media.pk).update(share_id=None, deleted_at=timezone.now())
        audit(request, "owner deleted media", media.pk, reason)
        transaction.on_commit(
            lambda: (settings.MEDIA_VAULT / media.private_id).unlink(missing_ok=True)
        )
    return redirect("inventory", pk=media.owner_id)
