"""Remove expired, inactive member accounts after the recovery window."""

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from host.models import Audit, Invite, Media, Member, VaultRemoval
from host.security import prune_expired_attempts
from host.vault_cleanup import VAULT_NAME, queue_removal, remove_queued_blobs


def expired_members(now):
    return Member.objects.filter(user__is_staff=False, user__is_active=False, delete_after__lte=now)


@transaction.atomic
def purge_member(pk, now):
    # Recheck under the database transaction so recovery and purge cannot both win.
    member = expired_members(now).select_related("user").filter(pk=pk).first()
    if member is None:
        return False
    media = Media.objects.filter(owner=member)
    # Already-deleted media was queued when hidden (including historical
    # tombstones via migration). Only live rows need a new removal record.
    blobs = list(media.filter(deleted_at=None))
    if any(not VAULT_NAME.fullmatch(blob.private_id) for blob in blobs):
        raise CommandError(f"Member {pk} has an unexpected vault filename. Nothing was purged.")
    for blob in blobs:
        queue_removal(blob)

    user = member.user
    media.delete()
    Invite.objects.filter(claimed_by=user).delete()
    if user.email:
        Invite.objects.filter(email__iexact=user.email, claimed_by=None).delete()
    Audit.objects.filter(actor=user).delete()
    user.delete()
    return True


class Command(BaseCommand):
    help = "List or purge expired non-owner accounts and retry queued vault removals."

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply", action="store_true", help="Permanently remove expired accounts."
        )

    def handle(self, *args, **options):
        now = timezone.now()
        ids = list(expired_members(now).order_by("pk").values_list("pk", flat=True))
        if not options["apply"]:
            self.stdout.write(
                f"{len(ids)} expired account(s); {VaultRemoval.objects.count()} queued vault "
                "removal(s). No changes without --apply."
            )
            return
        prune_expired_attempts()
        count = sum(purge_member(pk, now) for pk in ids)
        failed = remove_queued_blobs()
        self.stdout.write(f"Purged {count} expired account(s).")
        if failed:
            raise CommandError(f"{failed} vault file(s) remain queued for retry.")
