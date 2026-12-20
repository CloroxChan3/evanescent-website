import hashlib
import hmac
import secrets
import time
from functools import wraps

from django.conf import settings
from django.db import transaction
from django.http import HttpResponse

from .models import RateBucket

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


def limit(kind, count, window):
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
                if row.hits >= count:
                    return HttpResponse(
                        "Try again later.", status=429, headers={"Retry-After": str(window)}
                    )
                row.hits += 1
                row.save(update_fields=["hits"])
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
