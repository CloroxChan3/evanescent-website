"""Validate uploaded image bytes and enforce storage limits atomically."""

import io
import re
import warnings

from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from PIL import Image, ImageOps, UnidentifiedImageError

from .models import Media, UploadKey
from .quota import account_cap, account_used, legacy_total, pool_total, shared_total
from .security import MAX_FILE, MEMBER_POOL_CAP, OWNER_CAP, TOTAL_CAP, digest, limit, new_secret

FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp", "GIF": "image/gif"}
Image.MAX_IMAGE_PIXELS = 20_000_000


class UploadRejected(ValueError):
    pass


def sanitized(upload):
    if upload.size > MAX_FILE:
        raise UploadRejected("File exceeds 10 MiB.")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Image.DecompressionBombWarning)
        with Image.open(upload) as image:
            fmt = image.format
            if fmt not in FORMATS:
                raise UploadRejected("Only JPEG, PNG, WebP, and GIF are accepted.")
            if image.width * image.height * getattr(image, "n_frames", 1) > 24_000_000:
                raise UploadRejected("Image dimensions or frame count exceed the limit.")
            if getattr(image, "n_frames", 1) > 1:
                raise UploadRejected("Animated images are not supported in this release.")
            image.load()
            im = ImageOps.exif_transpose(image).convert("RGB" if fmt == "JPEG" else "RGBA")
            im.info.clear()
            out = io.BytesIO()
            im.save(out, format=fmt)
    if out.tell() > MAX_FILE:
        raise UploadRejected("The processed image exceeds 10 MiB.")
    return FORMATS[fmt], out.getvalue()


# ShareX authenticates with a bearer key; this endpoint does not use session cookies.
@csrf_exempt
@require_POST
@limit("upload", 45, 60)
def upload_api(request):
    auth = request.headers.get("Authorization", "")
    if not re.fullmatch(r"Bearer [A-Za-z0-9_-]{43}", auth):
        return JsonResponse({"error": "Upload key required"}, status=401)
    lookup = digest("sharex", auth[7:])

    def active_key():
        return (
            UploadKey.objects.select_related("member")
            .filter(
                digest=lookup,
                revoked_at=None,
                member__user__is_active=True,
                member__verified_on__isnull=False,
            )
            .first()
        )

    if not active_key():
        return JsonResponse({"error": "Invalid upload key"}, status=401)
    length = request.META.get("CONTENT_LENGTH", "")
    if length and (not length.isdigit() or int(length) > MAX_FILE + 65536):
        return JsonResponse({"error": "Request too large"}, status=413)
    upload = request.FILES.get("file")
    if not upload:
        return JsonResponse({"error": "No file received"}, status=400)
    try:
        kind, data = sanitized(upload)
    except (
        OSError,
        ValueError,
        UnidentifiedImageError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ):
        return JsonResponse({"error": "Unsupported, oversized, or invalid image"}, status=422)
    stored = None
    try:
        with transaction.atomic():
            key = active_key()
            if not key:
                return JsonResponse({"error": "Invalid upload key"}, status=401)
            staff = key.member.user.is_staff
            pool_used = pool_total(staff) + (legacy_total() if staff else 0)
            pool_cap = OWNER_CAP if staff else MEMBER_POOL_CAP
            if (
                account_used(key.member) + len(data) > account_cap(key.member)
                or pool_used + len(data) > pool_cap
                or shared_total() + len(data) > TOTAL_CAP
            ):
                return JsonResponse({"error": "Storage quota reached"}, status=507)
            private_id = new_secret()
            media = Media.objects.create(
                owner=key.member, private_id=private_id, content_type=kind, size=len(data)
            )
            with (settings.MEDIA_VAULT / private_id).open("xb") as out:
                stored = settings.MEDIA_VAULT / private_id
                out.write(data)
    except Exception:
        if stored:
            stored.unlink(missing_ok=True)
        raise
    return JsonResponse({"url": settings.ORIGIN + "/media/" + media.private_id + "/"}, status=201)
