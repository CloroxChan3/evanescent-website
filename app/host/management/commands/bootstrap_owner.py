import os
import re
import subprocess
from getpass import getpass
from pathlib import Path

import pyotp
from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.db import transaction
from django.utils import timezone

from host.models import Member


class Command(BaseCommand):
    help = (
        "Create the first owner using an interactive terminal. No secrets are passed as arguments."
    )

    def add_arguments(self, parser):
        parser.add_argument("email")

    def handle(self, *args, **options):
        user_model = get_user_model()
        email = options["email"].strip().lower()
        validate_email(email)
        if len(email) > 150 or user_model.objects.filter(is_staff=True).exists():
            raise CommandError("Owner unavailable or already bootstrapped.")
        if not settings.TOTP_KEY:
            raise CommandError("Set SHAREX_TOTP_KEY before enrollment.")
        password = getpass("Owner password: ")
        if password != getpass("Repeat owner password: ") or len(password) > 256:
            raise CommandError("Passwords did not match or were too long.")
        validate_password(password, user_model(username=email, email=email))
        secret = pyotp.random_base32()
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(name=email, issuer_name="Evanescent Media")
        qr = Path(settings.STATE) / "owner-enrollment.png"
        fd = os.open(qr, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        try:
            subprocess.run(
                ["/usr/bin/qrencode", "-t", "PNG", "-s", "10", "-m", "4", "-o", str(qr)],
                input=uri,
                text=True,
                check=True,
            )
            qr.chmod(0o600)
            self.stdout.write(
                "Private QR PNG is ready. Open it from your PC using the SCP command provided in chat."
            )
            self.stdout.flush()
            otp = getpass("Current six-digit authenticator code: ")
        finally:
            qr.unlink(missing_ok=True)
        if not re.fullmatch(r"[0-9]{6}", otp) or not totp.verify(otp, valid_window=1):
            raise CommandError("Authenticator enrollment was not verified.")
        with transaction.atomic():
            if user_model.objects.filter(is_staff=True).exists():
                raise CommandError("Owner already bootstrapped.")
            user = user_model.objects.create_user(email, email, password, is_staff=True)
            Member.objects.create(
                user=user,
                verified_on=timezone.now(),
                cap_bytes=2_000_000_000,
                encrypted_totp=Fernet(settings.TOTP_KEY).encrypt(secret.encode()),
            )
        self.stdout.write("Owner account created.")
