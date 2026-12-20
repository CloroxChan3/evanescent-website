"""Remove expired, inactive member accounts after the recovery window."""

import re

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from host.models import Audit, Invite, Media, Member, VaultRemoval

VAULT_NAME = re.compile(r"[A-Za-z0-9_-]{1,48}")


def expired_members(now):
    return Member.objects.filter(user__is_staff=False, user__is_active=False, delete_after__lte=now)


@transaction.atomic
def purge_member(pk, now):
    # Recheck under the database transaction so recovery and purge cannot both win.
    member = expired_members(now).select_related("user").filter(pk=pk).first()
    if member is None:
        return False
    media = Media.objects.filter(owner=member)
    blobs = list(media.values_list("private_id", "size"))
    if any(not VAULT_NAME.fullmatch(name) for name, _ in blobs):
        raise CommandError(f"Member {pk} has an unexpected vault filename. Nothing was purged.")
    VaultRemoval.objects.bulk_create(
        [VaultRemoval(private_id=name, size=size) for name, size in blobs]
    )

    user = member.user
    media.delete()
    Invite.objects.filter(claimed_by=user).delete()
    if user.email:
        Invite.objects.filter(email__iexact=user.email, claimed_by=None).delete()
    Audit.objects.filter(actor=user).delete()
    user.delete()
    return True


def remove_queued_blobs():
    failed = 0
    for blob in VaultRemoval.objects.order_by("pk").iterator():
        try:
            # Retry safely if a prior run unlinked the file but did not clear its removal record.
            if not VAULT_NAME.fullmatch(blob.private_id):
                raise OSError("Invalid vault filename")
            (settings.MEDIA_VAULT / blob.private_id).unlink(missing_ok=True)
        except OSError:
            failed += 1
        else:
            blob.delete()
    return failed


class Command(BaseCommand):
    help = "List or purge inactive non-owner Media accounts past the 30-day recovery window."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply", action="store_true", help="Permanently remove expired accounts."
        )

    def handle(self, *args, **options):
        now = timezone.now()
        ids = list(expired_members(now).order_by("pk").values_list("pk", flat=True))
        if not options["apply"]:
            self.stdout.write(f"{len(ids)} expired account(s). No changes without --apply.")
            return
        count = sum(purge_member(pk, now) for pk in ids)
        failed = remove_queued_blobs()
        self.stdout.write(f"Purged {count} expired account(s).")
        if failed:
            raise CommandError(f"{failed} vault file(s) remain queued for retry.")
