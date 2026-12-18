"""Member gallery, private file access, and explicit sharing."""

from django.conf import settings
from django.db import transaction
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .access import protect
from .models import Media, UploadKey
from .preference_views import preferences
from .quota import account_cap, account_used
from .security import new_secret


@protect()
@require_GET
def gallery(request):
    files = Media.objects.filter(owner=request.member, deleted_at=None).order_by("-created_at")[
        :100
    ]
    keys = UploadKey.objects.filter(member=request.member, revoked_at=None).order_by("-created_at")
    return render(
        request,
        "gallery.html",
        {
            "files": files,
            "keys": keys,
            "used": account_used(request.member),
            "cap": account_cap(request.member),
            "handle": request.member.handle,
        },
    )


def owned(request, private_id):
    return get_object_or_404(Media, owner=request.member, private_id=private_id, deleted_at=None)


def image_file(media):
    try:
        return FileResponse(
            (settings.MEDIA_VAULT / media.private_id).open("rb"),
            content_type=media.content_type,
            headers={"Cache-Control": "private, no-store", "Content-Disposition": "inline"},
        )
    except FileNotFoundError:
        raise Http404


@require_GET
@protect()
def private_item(request, private_id):
    return render(
        request,
        "image.html",
        {"image_url": "/media/" + owned(request, private_id).private_id + "/file/"},
    )


@require_GET
@protect()
def private_file(request, private_id):
    return image_file(owned(request, private_id))


@require_POST
@protect()
def share(request, private_id):
    with transaction.atomic():
        media = owned(request, private_id)
        if not media.share_id:
            media.share_id = new_secret()
            media.save(update_fields=["share_id"])
    return redirect("media")


@require_POST
@protect()
def unshare(request, private_id):
    Media.objects.filter(pk=owned(request, private_id).pk).update(share_id=None)
    return redirect("media")


@require_POST
@protect()
def remove(request, private_id):
    if request.POST.get("confirm") != "delete":
        return HttpResponse("Deletion requires confirmation.", status=400)
    with transaction.atomic():
        media = owned(request, private_id)
        Media.objects.filter(pk=media.pk).update(share_id=None, deleted_at=timezone.now())
        transaction.on_commit(lambda: (settings.MEDIA_VAULT / private_id).unlink(missing_ok=True))
    return redirect("media")


@require_GET
def shared_preview(request, share_id):
    media = get_object_or_404(
        Media, share_id=share_id, deleted_at=None, owner__user__is_active=True
    )
    image_url = "/s/" + media.share_id + "/file/"
    return render(
        request,
        "image.html",
        {
            "image_url": image_url,
            "og_image": settings.ORIGIN + image_url,
            "embed": preferences(media.owner),
        },
    )


@require_GET
def shared_file(request, share_id):
    return image_file(
        get_object_or_404(Media, share_id=share_id, deleted_at=None, owner__user__is_active=True)
    )
