"""Email approval for owner actions initiated in Discord."""

import re
import secrets
from datetime import timedelta
from hmac import compare_digest

from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import DiscordOwnerApproval, Member
from .owner_accounts import OwnerActionError, change_access, invite_email, make_invite
from .security import claim_cooldown, digest, new_secret

ACCOUNT_ACTIONS = {"suspend", "restore", "delete"}
CODE_LIFE = timedelta(minutes=5)
MAX_ATTEMPTS = 5


def still_linked_owner(owner, discord_user):
    if not settings.DISCORD_OWNER_ID or discord_user != settings.DISCORD_OWNER_ID:
        return False
    return Member.objects.filter(
        pk=owner.pk,
        user__is_active=True,
        user__is_staff=True,
        user__email=owner.user.email,
        verified_on__isnull=False,
        session_version=owner.session_version,
        discordaccount__discord_id=discord_user,
        discordaccount__session_version=owner.session_version,
    ).exists()


def request_approval(owner, discord_user, data):
    action = data.get("operation")
    target_version = None
    if action == "invite":
        target = invite_email(data.get("email"))
        description = f"Create an invitation for {target}."
    elif isinstance(action, str) and action in ACCOUNT_ACTIONS:
        target_id = data.get("member_id")
        if type(target_id) is not int or not 0 < target_id < 2**63:
            raise OwnerActionError("Choose a non-owner member ID.")
        member = Member.objects.filter(pk=target_id, user__is_staff=False).first()
        if member is None:
            raise OwnerActionError("Choose a non-owner member ID.", 404)
        target = str(member.pk)
        target_version = member.session_version
        description = f"{action.capitalize()} {member.handle or 'member'} (ID {target})."
        if action == "delete":
            description += " Turn off shared links now and keep private files for 30 days."
    else:
        raise OwnerActionError("Choose an owner action.")

    if not claim_cooldown("discord-owner-email", str(owner.pk), 60):
        raise OwnerActionError("Wait one minute before requesting another code.", 429)
    if not owner.user.email:
        raise OwnerActionError("Set a verified Media email first.", 409)

    nonce = new_secret()
    code = f"{secrets.randbelow(100_000_000):08d}"
    with transaction.atomic():
        if not still_linked_owner(owner, discord_user):
            raise OwnerActionError("Link your owner account again.", 403)
        approval, _ = DiscordOwnerApproval.objects.update_or_create(
            owner=owner,
            defaults={
                "discord_id": discord_user,
                "guild_id": settings.DISCORD_GUILD_ID,
                "operation": action,
                "target": target,
                "target_version": target_version,
                "email": owner.user.email,
                "session_version": owner.session_version,
                "nonce": nonce,
                "code_digest": digest("discord-owner-code", f"{nonce}:{code}"),
                "expires_at": timezone.now() + CODE_LIFE,
                "attempts": 0,
            },
        )
    try:
        sent = send_mail(
            "Confirm your Evanescent owner action",
            f"{description}\n\nCode: {code}\n\n"
            "Enter this code in the Discord /host-confirm command within five minutes. "
            "If you did not request this, do not share the code.",
            settings.DEFAULT_FROM_EMAIL,
            [owner.user.email],
        )
    except Exception:
        sent = 0
    if not sent:
        DiscordOwnerApproval.objects.filter(pk=approval.pk, nonce=nonce).delete()
        raise OwnerActionError("Media couldn't send the confirmation email.", 503)
    return {"pending": True, "operation": action, "description": description}


def confirm_approval(owner, discord_user, raw_code):
    if not isinstance(raw_code, str) or not re.fullmatch(r"[0-9]{8}", raw_code):
        raise OwnerActionError("Enter the eight-digit code.")
    with transaction.atomic():
        if not still_linked_owner(owner, discord_user):
            return None
        approval = DiscordOwnerApproval.objects.filter(
            owner=owner,
            discord_id=discord_user,
            guild_id=settings.DISCORD_GUILD_ID,
            email=owner.user.email,
            session_version=owner.session_version,
            expires_at__gt=timezone.now(),
        ).first()
        if approval is None:
            return None
        incoming = digest("discord-owner-code", f"{approval.nonce}:{raw_code}")
        if not compare_digest(incoming, approval.code_digest):
            approval.attempts += 1
            if approval.attempts >= MAX_ATTEMPTS:
                approval.delete()
            else:
                approval.save(update_fields=["attempts"])
            return None
        operation, target = approval.operation, approval.target
        target_version = approval.target_version
        # Consume the code even if the requested action can no longer be performed.
        approval.delete()
        try:
            if operation == "invite":
                token = make_invite(owner.user, target)
                result = {
                    "operation": operation,
                    "invite_url": f"{settings.ORIGIN}/signup/?code={token}",
                }
            else:
                current = Member.objects.filter(
                    pk=int(target), user__is_staff=False, session_version=target_version
                ).exists()
                if not current:
                    raise OwnerActionError("The member changed. Request a new code.", 409)
                delete_after = change_access(
                    owner.user, int(target), operation, source="Discord email approval"
                )
                result = {"operation": operation, "member_id": int(target)}
                if delete_after:
                    result["delete_after"] = delete_after.isoformat()
        except OwnerActionError as exc:
            result = exc
    if isinstance(result, OwnerActionError):
        raise result
    return result
