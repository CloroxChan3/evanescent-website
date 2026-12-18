"""Account preferences and verified email changes."""

import logging
import re
import secrets
import unicodedata
from datetime import timedelta

from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.forms import PasswordResetForm
from django.contrib.auth.views import PasswordResetView
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .access import protect
from .discord_bridge import configured as discord_configured
from .models import Audit, EmbedPreference, Member, PendingEmailChange
from .security import claim_cooldown, digest, limit, new_secret

User = get_user_model()
LOG = logging.getLogger(__name__)
RESET_COOLDOWN = 300
EMAIL_CHANGE_TTL = 1800


class EmbedForm(forms.ModelForm):
    color = forms.RegexField(
        r"\A#[0-9a-fA-F]{6}\Z",
        max_length=7,
        widget=forms.TextInput(attrs={"type": "color"}),
        label="Accent color",
    )

    class Meta:
        model = EmbedPreference
        fields = ("site_name", "title", "description", "image_alt", "color")
        labels = {
            "site_name": "Site / author label",
            "title": "Title",
            "description": "Description",
            "image_alt": "Image alternative text",
        }
        widgets = {"description": forms.TextInput()}

    def clean_color(self):
        return self.cleaned_data["color"].lower()


class EmailChangeForm(forms.Form):
    email = forms.EmailField(
        max_length=150,
        label="New email address",
        widget=forms.EmailInput(attrs={"autocomplete": "email"}),
    )
    password = forms.CharField(
        max_length=256,
        strip=False,
        label="Current password",
        widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}),
    )

    def clean_email(self):
        return self.cleaned_data["email"].strip().lower()


def preferences(member):
    return EmbedPreference.objects.filter(member=member).first() or EmbedPreference(member=member)


def settings_page(
    request, *, embed_form=None, email_form=None, error=None, notice=None, status=200
):
    pending = PendingEmailChange.objects.filter(
        member=request.member, expires_at__gt=timezone.now()
    ).first()
    return render(
        request,
        "settings.html",
        {
            "embed_form": embed_form or EmbedForm(instance=preferences(request.member)),
            "email_form": email_form or EmailChangeForm(),
            "pending_email": pending,
            "discord_enabled": discord_configured(),
            "error": error,
            "notice": notice,
        },
        status=status,
    )


@protect()
@require_http_methods(["GET", "POST"])
@limit("settings", 30, 900)
def account_settings(request):
    if request.method == "GET":
        return settings_page(request)
    action = request.POST.get("action")
    if action == "embed":
        form = EmbedForm(request.POST, instance=preferences(request.member))
        if not form.is_valid():
            return settings_page(request, embed_form=form, status=400)
        # One record per member; never trust a member identifier from a form.
        EmbedPreference.objects.update_or_create(member=request.member, defaults=form.cleaned_data)
        return redirect(reverse("account_settings") + "?saved=embed")
    if action == "reset_embed":
        EmbedPreference.objects.filter(member=request.member).delete()
        return redirect(reverse("account_settings") + "?saved=embed")
    if action == "cancel_email":
        PendingEmailChange.objects.filter(member=request.member).delete()
        return redirect("account_settings")
    if action != "email":
        return settings_page(request, error="Unknown settings action.", status=400)
    return request_email_change(request)


def address_available(email, user):
    return (
        not User.objects.exclude(pk=user.pk).filter(email__iexact=email).exists()
        and not User.objects.exclude(pk=user.pk).filter(username__iexact=email).exists()
    )


def credential_digest(user):
    return digest("email-change-auth", user.get_session_auth_hash())


def request_email_change(request):
    form = EmailChangeForm(request.POST)
    if not form.is_valid():
        return settings_page(request, email_form=form, status=400)
    email = form.cleaned_data["email"]
    password = form.cleaned_data["password"]
    user = request.user
    if not user.check_password(password):
        return settings_page(
            request, email_form=form, error="Current password is incorrect.", status=400
        )
    if email == user.email.lower() or not address_available(email, user):
        return settings_page(
            request,
            email_form=form,
            error="Choose a different available email address.",
            status=400,
        )
    if not claim_cooldown("email-change", str(request.member.pk), RESET_COOLDOWN):
        return settings_page(
            request,
            error="Please wait five minutes before requesting another verification email.",
            status=429,
        )
    token = new_secret()
    token_digest = digest("email-change", token)
    PendingEmailChange.objects.update_or_create(
        member=request.member,
        defaults={
            "previous_email": user.email,
            "new_email": email,
            "token_digest": token_digest,
            "auth_digest": credential_digest(user),
            "session_version": request.member.session_version,
            "expires_at": timezone.now() + timedelta(seconds=EMAIL_CHANGE_TTL),
        },
    )
    link = settings.ORIGIN + reverse("confirm_email_change", args=[token])
    try:
        send_mail(
            "Confirm your new Evanescent Media email",
            "Sign in to your existing account and confirm this change within 30 minutes:\n" + link,
            settings.DEFAULT_FROM_EMAIL,
            [email],
        )
    except Exception:
        PendingEmailChange.objects.filter(member=request.member, token_digest=token_digest).delete()
        LOG.warning("Account email change message could not be sent")
        return settings_page(
            request,
            error="Verification email could not be sent. Try again in five minutes.",
            status=503,
        )
    return settings_page(
        request,
        notice="Verification sent. Your existing email will stay active until you confirm the new one.",
    )


@protect()
@require_http_methods(["GET", "POST"])
@limit("email-change-confirm", 12, 900)
def confirm_email_change(request, token):
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        raise Http404
    token_digest = digest("email-change", token)

    def pending_change():
        change = PendingEmailChange.objects.filter(
            member=request.member,
            token_digest=token_digest,
            expires_at__gt=timezone.now(),
            session_version=request.member.session_version,
            previous_email=request.user.email,
        ).first()
        if not change or not secrets.compare_digest(
            change.auth_digest, credential_digest(request.user)
        ):
            raise Http404
        return change

    if request.method == "GET":
        change = pending_change()
        return render(request, "confirm_email_change.html", {"new_email": change.new_email})
    try:
        with transaction.atomic():
            change = pending_change()
            user = request.user
            if not address_available(change.new_email, user):
                return settings_page(
                    request, error="That address is no longer available.", status=400
                )
            old_email = user.email
            updated = User.objects.filter(
                pk=user.pk, email=old_email, password=user.password, is_active=True
            ).update(email=change.new_email, username=change.new_email)
            if not updated or not Member.objects.filter(
                pk=request.member.pk, session_version=change.session_version
            ).update(session_version=change.session_version + 1, verified_on=timezone.now()):
                raise Http404
            change.delete()
            Audit.objects.create(
                actor=user, event="account email changed", subject=str(request.member.pk)
            )
    except IntegrityError:
        return settings_page(request, error="That address is no longer available.", status=400)
    # Email is a login and recovery identifier. End all web sessions; upload keys stay valid.
    logout(request)
    try:
        send_mail(
            "Your Evanescent Media email changed",
            "Your account email was changed. If you did not make this change, contact the site owner immediately.",
            settings.DEFAULT_FROM_EMAIL,
            [old_email],
        )
    except Exception:
        LOG.warning("Account email change notification could not be sent")
    return render(request, "email_change_complete.html")


class CooldownResetForm(PasswordResetForm):
    def get_users(self, email):
        for user in super().get_users(email):
            if Member.objects.filter(user=user, verified_on__isnull=False).exists():
                yield user


class CooldownResetView(PasswordResetView):
    form_class = CooldownResetForm

    def form_valid(self, form):
        # Apply the same rolling cooldown to known and unknown addresses.
        email = unicodedata.normalize("NFKC", form.cleaned_data["email"].strip()).casefold()
        if claim_cooldown("password-reset-email", email, RESET_COOLDOWN):
            return super().form_valid(form)
        return redirect("password_reset_done")
