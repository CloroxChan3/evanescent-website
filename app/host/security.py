import hashlib
import hmac
import secrets
import time
from dataclasses import dataclass
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse

from .models import AccountAttemptWindow, RateBucket

MAX_FILE = 10 * 1024**2
MEMBER_CAP = 1_000_000_000
OWNER_CAP = 2_000_000_000
MAX_MEMBERS = 15
MEMBER_POOL_CAP = MEMBER_CAP * MAX_MEMBERS
TOTAL_CAP = MEMBER_POOL_CAP + OWNER_CAP
PAGE_CSP = (
    "default-src 'none'; img-src 'self'; style-src 'self'; "
    "form-action 'self'; base-uri 'none'; frame-ancestors 'none'"
)


def new_secret():
    return secrets.token_urlsafe(32)


def digest(kind, value):
    return hmac.new(
        settings.TOKEN_KEY.encode(), (kind + "\0" + value).encode(), hashlib.sha256
    ).hexdigest()


def limit(kind, count, window, *, on_throttle=None):
    def outer(view):
        @wraps(view)
        def guard(request, *args, **kwargs):
            ip = (
                request.headers.get("X-ShareX-Client-IP", "")
                if settings.PROD
                else request.META.get("REMOTE_ADDR", "")
            )
            now = int(time.time())
            bin_id = now // window
            key = digest("rate", f"{kind}:{ip}:{bin_id}")
            with transaction.atomic():
                row, _ = RateBucket.objects.get_or_create(
                    key=key, defaults={"expires": (bin_id + 2) * window}
                )
                admitted = RateBucket.objects.filter(pk=row.pk, hits__lt=count).update(
                    hits=F("hits") + 1
                )
            if not admitted:
                retry_after = max(1, (bin_id + 1) * window - now)
                if on_throttle:
                    return on_throttle(request, retry_after)
                return HttpResponse(
                    "Try again later.", status=429, headers={"Retry-After": str(retry_after)}
                )
            return view(request, *args, **kwargs)

        return guard

    return outer


class HeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Cache-Control", "no-store")
        response.setdefault("Referrer-Policy", "same-origin")
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Robots-Tag", "noindex, nofollow, noarchive")
        response.setdefault(
            "Content-Security-Policy",
            PAGE_CSP,
        )
        return response


NS_PER_SECOND = 1_000_000_000


@dataclass(frozen=True)
class AttemptAdmission:
    token: str | None
    retry_after: int = 0


def claim_account_attempt(kind, identity, count, window):
    """Atomically reserve one slot in a strict sliding interval across client IPs."""
    key = digest("account-rate", f"{kind}:{identity}")
    span = window * NS_PER_SECOND
    # select_for_update serializes admissions on row-locking databases.
    # SQLite uses the configured IMMEDIATE write transaction. The revision
    # guard is an additional fail-closed check against a lost update.
    with transaction.atomic():
        row, _ = AccountAttemptWindow.objects.select_for_update().get_or_create(key=key)
        now = max(time.time_ns(), row.attempts[-1][0] if row.attempts else 0)
        active = [attempt for attempt in row.attempts if attempt[0] > now - span]
        if len(active) >= count:
            remaining = active[0][0] + span - now
            retry_after = max(1, (remaining + NS_PER_SECOND - 1) // NS_PER_SECOND)
            return AttemptAdmission(None, retry_after)
        token = secrets.token_urlsafe(16)
        active.append([now, token])
        changed = AccountAttemptWindow.objects.filter(pk=key, revision=row.revision).update(
            attempts=active, revision=F("revision") + 1, expires_ns=now + span
        )
        if not changed:
            # An unexpected admission conflict must never authorize an extra attempt.
            return AttemptAdmission(None, 1)
        return AttemptAdmission(token)


def clear_account_attempt(kind, identity, token):
    """After full authentication, clear through this admission, not newer attempts."""
    if token is None:
        return
    key = digest("account-rate", f"{kind}:{identity}")
    with transaction.atomic():
        row = AccountAttemptWindow.objects.select_for_update().filter(pk=key).first()
        if row is None:
            return
        for index, attempt in enumerate(row.attempts):
            if attempt[1] == token:
                remaining = row.attempts[index + 1 :]
                AccountAttemptWindow.objects.filter(pk=key, revision=row.revision).update(
                    attempts=remaining,
                    revision=F("revision") + 1,
                    expires_ns=row.expires_ns if remaining else 0,
                )
                return
        # A stale, expired or already-cleared admission cannot erase newer activity.


def prune_expired_attempts():
    """Discard expired keyed records only; called by daily maintenance."""
    now_ns = time.time_ns()
    with transaction.atomic():
        RateBucket.objects.filter(expires__lte=now_ns // NS_PER_SECOND).delete()
        AccountAttemptWindow.objects.filter(expires_ns__lte=now_ns).delete()


def claim_cooldown(kind, value, seconds):
    """Reserve a rolling interval, using a keyed digest instead of raw email."""
    now = int(time.time())
    key = digest("cooldown", f"{kind}:{value}")
    with transaction.atomic():
        row, created = RateBucket.objects.get_or_create(
            key=key, defaults={"hits": 1, "expires": now + seconds}
        )
        if created:
            return True
        return bool(
            RateBucket.objects.filter(pk=row.pk, expires__lte=now).update(
                hits=1, expires=now + seconds
            )
        )
