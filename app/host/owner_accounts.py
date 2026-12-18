"""Account and invite operations shared by the website and the Discord bridge."""

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from .models import Audit, Invite, Media, Member, UploadKey
from .quota import member_count, pending_invites
from .security import MAX_MEMBERS, digest, new_secret

User = get_user_model()


class OwnerActionError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def invite_email(value):
    email = value.strip().lower() if isinstance(value, str) else ""
    try:
        if len(email) > 150:
            raise ValidationError("Too long")
        validate_email(email)
    except ValidationError:
        raise OwnerActionError("Enter a valid email.") from None
    return email


@transaction.atomic
def make_invite(actor, email):
    email = invite_email(email)
    if User.objects.filter(username=email).exists():
        raise OwnerActionError("This email already has an account.", 409)
    if member_count() + pending_invites().exclude(email=email).count() >= MAX_MEMBERS:
        raise OwnerActionError("All 15 member slots are occupied or reserved.", 409)
    now = timezone.now()
    Invite.objects.filter(email=email, revoked_at=None, claimed_by=None).update(revoked_at=now)
    token = new_secret()
    invite = Invite.objects.create(
        digest=digest("invite", token), email=email, expires_at=now + timedelta(hours=48)
    )
    Audit.objects.create(actor=actor, event="invite created", subject=str(invite.pk))
    return token


@transaction.atomic
def change_access(actor, member_id, action, *, source="website"):
    member = (
        Member.objects.select_related("user").filter(pk=member_id, user__is_staff=False).first()
    )
    if member is None:
        raise OwnerActionError("Choose a non-owner member ID.", 404)
    now = timezone.now()
    if action == "restore":
        if member.delete_after and member.delete_after <= now:
            raise OwnerActionError("The 30-day recovery window has ended.", 409)
        member.user.is_active = True
        member.delete_after = None
    elif action in {"suspend", "delete"}:
        member.user.is_active = False
        UploadKey.objects.filter(member=member, revoked_at=None).update(revoked_at=now)
        if action == "delete" and member.delete_after is None:
            member.delete_after = now + timedelta(days=30)
            Media.objects.filter(owner=member, share_id__isnull=False).update(share_id=None)
    else:
        raise OwnerActionError("Unknown account action.")
    member.user.save(update_fields=["is_active"])
    member.session_version += 1
    member.save(update_fields=["session_version", "delete_after"])
    Audit.objects.create(actor=actor, event=action, subject=str(member.pk), reason=source)
    return member.delete_after
