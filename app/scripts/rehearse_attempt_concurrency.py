"""Run synthetic login/MFA requests concurrently against disposable file-backed SQLite.

No service is contacted. This script always creates its own temporary local state.
"""

import os
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
from unittest.mock import patch


def main():
    with tempfile.TemporaryDirectory(prefix="media-attempt-concurrency-") as state:
        os.environ["SHAREX_ENV"] = "local"
        os.environ["SHAREX_STATE"] = state
        os.environ["DJANGO_SETTINGS_MODULE"] = "host.settings"
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import django

        django.setup()
        import pyotp
        from cryptography.fernet import Fernet
        from django.conf import settings
        from django.contrib.auth import get_user_model
        from django.core.management import call_command
        from django.db import close_old_connections
        from django.test import Client, override_settings
        from django.utils import timezone

        from host.models import Member

        assert not settings.PROD and Path(settings.STATE) == Path(state)
        call_command("migrate", verbosity=0)

        def concurrent_requests(total, data, first_ip):
            ready = Barrier(total)

            def request(index):
                close_old_connections()
                try:
                    ready.wait(timeout=10)
                    response = Client().post(
                        "/login/", data, REMOTE_ADDR=f"192.0.2.{first_ip + index}"
                    )
                    return response.status_code
                finally:
                    close_old_connections()

            with ThreadPoolExecutor(max_workers=total) as workers:
                return Counter(workers.map(request, range(total)))

        # Stub only credential checking so the race is at the real HTTP admission,
        # database and response gates, not parallel memory-hard password hashing.
        with patch("host.account_views.authenticate", return_value=None):
            login = concurrent_requests(
                16, {"email": "synthetic@example.test", "password": "test"}, 1
            )
        assert login == Counter({400: 12, 429: 4}), login

        owner = get_user_model().objects.create_user(username="owner@example.test", is_staff=True)
        token = pyotp.random_base32()
        key = Fernet.generate_key()
        Member.objects.create(
            user=owner,
            verified_on=timezone.now(),
            encrypted_totp=Fernet(key).encrypt(token.encode()),
        )
        import time

        interval = int(time.time() // 30)
        wrong = next(
            f"{number:06d}"
            for number in range(10)
            if all(
                not pyotp.TOTP(token).verify(f"{number:06d}", for_time=(interval + step) * 30)
                for step in (-1, 0, 1, 2)
            )
        )
        with (
            override_settings(TOTP_KEY=key),
            patch("host.account_views.authenticate", return_value=owner),
        ):
            mfa = concurrent_requests(
                8, {"email": owner.username, "password": "test", "otp": wrong}, 50
            )
        assert mfa == Counter({400: 5, 429: 3}), mfa
        print(
            "PASS: 16 simultaneous login requests admitted exactly 12, blocked 4; "
            "8 simultaneous MFA requests admitted exactly 5, blocked 3."
        )
        close_old_connections()


if __name__ == "__main__":
    main()
