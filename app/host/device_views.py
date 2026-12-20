"""Issue and revoke ShareX upload credentials."""

import json

from django.conf import settings
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from .access import protect
from .models import UploadKey
from .security import digest, limit, new_secret


@protect()
@require_POST
@limit("issue-key", 15, 3600)
def issue_key(request):
    label = request.POST.get("label", "ShareX").strip()[:80] or "ShareX"
    token = new_secret()
    with transaction.atomic():
        if UploadKey.objects.filter(member=request.member, revoked_at=None).count() >= 5:
            return HttpResponse("Revoke a device key first.", status=409)
        UploadKey.objects.create(member=request.member, digest=digest("sharex", token), label=label)
    config = {
        "Version": "22.5.0",
        "Name": "Evanescent",
        "DestinationType": "ImageUploader",
        "RequestMethod": "POST",
        "RequestURL": settings.ORIGIN + "/api/upload/",
        "Headers": {"Authorization": "Bearer " + token},
        "Body": "MultipartFormData",
        "FileFormName": "file",
        "URL": "{json:url}",
    }
    return HttpResponse(
        json.dumps(config, indent=2),
        content_type="application/json",
        headers={"Content-Disposition": 'attachment; filename="Evanescent.sxcu"'},
    )


@protect()
@require_POST
def revoke_key(request, pk):
    UploadKey.objects.filter(pk=pk, member=request.member, revoked_at=None).update(
        revoked_at=timezone.now()
    )
    return redirect("media")
