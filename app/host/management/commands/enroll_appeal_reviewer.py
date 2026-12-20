"""Assign narrow appeal review access to an existing, verified Media member."""

from getpass import getpass

import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from host.models import DiscordAppealReviewer, Member


class Command(BaseCommand):
    help = "Enroll or remove an appeal reviewer without granting Media owner permissions."

    def add_arguments(self, parser):
        parser.add_argument("handle")
        parser.add_argument("--remove", action="store_true")

    def handle(self, handle, remove, **options):
        member = Member.objects.filter(
            handle=handle,
            user__is_staff=False,
            user__is_active=True,
            verified_on__isnull=False,
        ).first()
        if member is None:
            raise CommandError("Choose an active, verified non-owner Media member.")
        if remove:
            DiscordAppealReviewer.objects.filter(member=member).delete()
            self.stdout.write("Appeal review access removed.")
            return
        if not settings.TOTP_KEY:
            raise CommandError("Configure Media authenticator encryption first.")
        seed = getpass("Reviewer authenticator seed (hidden): ").strip().replace(" ", "").upper()
        code = getpass("Current six-digit code (hidden): ").strip()
        try:
            valid = (
                len(code) == 6
                and code.isascii()
                and code.isdecimal()
                and pyotp.TOTP(seed).verify(code, valid_window=1)
            )
        except (TypeError, ValueError):
            valid = False
        if not valid:
            raise CommandError("Couldn't verify the authenticator.")
        with transaction.atomic():
            member.encrypted_totp = Fernet(settings.TOTP_KEY).encrypt(seed.encode("ascii"))
            member.last_totp_window = -1
            member.session_version += 1
            member.save(update_fields=["encrypted_totp", "last_totp_window", "session_version"])
            DiscordAppealReviewer.objects.get_or_create(member=member)
        self.stdout.write("Reviewer enrolled. Sign in with MFA and relink Discord.")
