"""Invite-only signup, email verification, and sign-in."""

import logging
import re
import time

import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST

from .access import error
from .models import DiscordAppealReviewer, Invite, Member
from .quota import member_count
from .security import (
    MAX_MEMBERS,
    PAGE_CSP,
    claim_account_attempt,
    claim_cooldown,
    clear_account_attempt,
    digest,
    limit,
    new_secret,
)

User = get_user_model()
LOG = logging.getLogger(__name__)
LOGIN_WINDOW = 900
LOGIN_ATTEMPTS = 12
MFA_ATTEMPTS = 5
VERIFY_RESEND_COOLDOWN = 60


def send_verification(user):
    # Share the same cooldown with the initial registration send; responses
    # stay generic, including when a nonexistent account is submitted.
    if claim_cooldown("verify-resend", str(user.pk), VERIFY_RESEND_COOLDOWN):
        try:
            verify_message(user)
        except Exception:
            LOG.warning("Verification email delivery failed for a pending account")


def throttled(request, retry_after):
    response = _render_login(request, "Too many sign-in attempts. Try again later.")
    response.status_code = 429
    response["Retry-After"] = str(retry_after)
    return response


def verify_message(user):
    token = signing.dumps({"uid": user.pk, "email": user.email}, salt="sharex-verify")
    link = settings.ORIGIN + "/verify/" + token + "/"
    send_mail(
        "Verify your Evanescent account",
        "Open this link to confirm your email: " + link,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
    )


@require_http_methods(["GET", "POST"])
@limit("signup", 8, 900)
def signup(request):
    if request.method == "GET":
        return render(request, "signup.html", {"code": request.GET.get("code", "")[:120]})
    email = request.POST.get("email", "").strip().lower()
    code = request.POST.get("code", "").strip()
    password = request.POST.get("password", "")
    handle = request.POST.get("username", "").strip().lower()
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,31}", handle) or handle in {
        "admin",
        "owner",
        "root",
        "support",
        "evanescent",
        "no-reply",
    }:
        return error(
            request,
            "signup.html",
            "Choose a username of 3-32 letters, numbers, dots, hyphens or underscores.",
            code=code,
        )
    if len(email) > 150 or len(code) > 120 or len(password) > 256:
        return error(request, "signup.html", "Invalid signup details.")
    try:
        validate_email(email)
        validate_password(password, User(username=handle, email=email))
    except ValidationError as exc:
        return error(request, "signup.html", " ".join(exc.messages))
    try:
        with transaction.atomic():
            invite = Invite.objects.filter(
                digest=digest("invite", code),
                email=email,
                revoked_at=None,
                claimed_by=None,
                expires_at__gt=timezone.now(),
            ).first()
            if not invite or User.objects.filter(username=email).exists():
                return error(
                    request, "signup.html", "This invite is unavailable. Check the email and code."
                )
            if member_count() >= MAX_MEMBERS:
                return error(request, "signup.html", "All member slots are occupied.", code=code)
            if Member.objects.filter(handle=handle).exists():
                return error(request, "signup.html", "That username is unavailable.", code=code)
            user = User.objects.create_user(username=email, email=email, password=password)
            Member.objects.create(user=user, handle=handle)
            invite.claimed_by = user
            invite.save(update_fields=["claimed_by"])
    except IntegrityError:
        return error(request, "signup.html", "This invite is unavailable.")
    send_verification(user)
    return render(request, "sent.html")


@require_POST
@limit("resend", 5, 900)
def resend(request):
    email = request.POST.get("email", "").strip().lower()[:150]
    user = User.objects.filter(
        username=email, is_active=True, member__verified_on=None, is_staff=False
    ).first()
    if user:
        send_verification(user)
    return render(request, "sent.html")


@require_http_methods(["GET", "POST"])
@limit("verify", 12, 900)
def verify_email(request, token):
    try:
        data = signing.loads(token, salt="sharex-verify", max_age=48 * 3600)
    except signing.BadSignature:
        raise Http404
    member = get_object_or_404(
        Member,
        user_id=data["uid"],
        user__email=data["email"],
        user__is_active=True,
        verified_on=None,
    )
    if request.method == "POST":
        Member.objects.filter(pk=member.pk, verified_on=None).update(verified_on=timezone.now())
        return redirect("login")
    return render(request, "confirm_email.html")


def _render_login(request, message=None):
    nonce = new_secret()
    context = {"login_progress_nonce": nonce}
    if message is None:
        response = render(request, "login.html", context)
    else:
        response = error(request, "login.html", message, **context)
    response["Content-Security-Policy"] = f"{PAGE_CSP}; script-src 'nonce-{nonce}'"
    return response


@require_http_methods(["GET", "POST"])
@limit("login", 12, 900, on_throttle=throttled)
def login_view(request):
    if request.method == "GET":
        return _render_login(request)
    email = request.POST.get("email", "").strip().lower()
    password = request.POST.get("password", "")
    identifier = email
    if "@" not in identifier and re.fullmatch(r"[a-z0-9][a-z0-9_.-]{2,31}", identifier):
        identifier = (
            Member.objects.filter(handle=identifier, user__is_staff=False)
            .values_list("user__username", flat=True)
            .first()
            or identifier
        )
    # Email and the public handle resolve to one canonical username, and
    # nonexistent identifiers receive the same rate-limited response.
    if len(email) > 150 or len(password) > 256:
        return _render_login(
            request, "Could not sign in. Check your details and email verification."
        )
    account_identity = identifier.lower()
    login_admission = claim_account_attempt("login", account_identity, LOGIN_ATTEMPTS, LOGIN_WINDOW)
    if login_admission.token is None:
        return throttled(request, login_admission.retry_after)
    user = authenticate(request, username=identifier, password=password)
    member = Member.objects.filter(user=user, verified_on__isnull=False).first() if user else None
    if not member:
        return _render_login(
            request, "Could not sign in. Check your details and email verification."
        )
    appeal_reviewer = DiscordAppealReviewer.objects.filter(member=member).exists()
    mfa_admission = None
    if user.is_staff or appeal_reviewer:
        code = request.POST.get("otp", "")
        secret = settings.TOTP_KEY
        if not (secret and member.encrypted_totp and re.fullmatch(r"[0-9]{6}", code)):
            return _render_login(request, "This account requires your authenticator code.")
        # The password-only first submit is already accounted for in the login
        # budget, but must not consume an authenticator-code attempt.
        mfa_admission = claim_account_attempt("mfa", str(member.pk), MFA_ATTEMPTS, LOGIN_WINDOW)
        if mfa_admission.token is None:
            return throttled(request, mfa_admission.retry_after)
        totp = pyotp.TOTP(Fernet(secret).decrypt(member.encrypted_totp).decode())
        now = int(time.time() // 30)
        accepted = next(
            (n for n in (now, now - 1, now + 1) if totp.verify(code, for_time=n * 30)), None
        )
        if accepted is None or not Member.objects.filter(
            pk=member.pk, last_totp_window__lt=accepted
        ).update(last_totp_window=accepted):
            return _render_login(request, "Could not verify that code.")
    login(request, user)
    clear_account_attempt("login", account_identity, login_admission.token)
    if mfa_admission is not None:
        clear_account_attempt("mfa", str(member.pk), mfa_admission.token)
    request.session["member_version"] = member.session_version
    if user.is_staff:
        request.session["owner_mfa"] = True
    if appeal_reviewer:
        request.session["appeal_mfa"] = True
    if user.is_staff or appeal_reviewer:
        request.session.set_expiry(2 * 3600)
    return redirect("owner" if user.is_staff else "media")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")
