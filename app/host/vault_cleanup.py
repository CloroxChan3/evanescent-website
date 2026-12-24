"""Durable vault removal: hide immediately, charge quota until the blob is removed."""

import logging
import re

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .models import Media, VaultRemoval

LOG = logging.getLogger(__name__)
VAULT_NAME = re.compile(r"[A-Za-z0-9_-]{1,48}")


def queue_removal(media):
    """Enqueue inside the transaction that hides the file or removes its account."""
    # Even a malformed historical filename can be hidden and charged. The
    # processor validates names before touching disk and leaves bad rows for review.
    return VaultRemoval.objects.get_or_create(
        private_id=media.private_id,
        defaults={
            "size": media.size,
            "owner": media.owner,
            "owner_pool": media.owner.user.is_staff,
        },
    )[0]


def remove_queued_blob(pk):
    """Retry is idempotent even if unlink succeeded before a process crash."""
    blob = VaultRemoval.objects.filter(pk=pk).first()
    if blob is None:
        return True
    try:
        if not VAULT_NAME.fullmatch(blob.private_id):
            LOG.warning(
                "Vault removal record %s has an invalid filename; operator review required.",
                blob.pk,
            )
            return False
        (settings.MEDIA_VAULT / blob.private_id).unlink(missing_ok=True)
    except OSError:
        LOG.warning("Vault removal remains queued for retry (record %s).", blob.pk)
        return False
    blob.delete()
    return True


def remove_queued_blobs():
    failed = 0
    last_pk = 0
    high_water = VaultRemoval.objects.order_by("-pk").values_list("pk", flat=True).first() or 0
    while last_pk < high_water:
        batch = list(
            VaultRemoval.objects.filter(pk__gt=last_pk, pk__lte=high_water)
            .order_by("pk")
            .values_list("pk", flat=True)[:100]
        )
        if not batch:
            return failed
        for pk in batch:
            failed += not remove_queued_blob(pk)
        last_pk = batch[-1]
    return failed


def hide_and_queue(media):
    """Call inside the caller's transaction; never unlink before commit."""
    blob = queue_removal(media)
    Media.objects.filter(pk=media.pk).update(share_id=None, deleted_at=timezone.now())
    transaction.on_commit(lambda: remove_queued_blob(blob.pk), robust=True)
