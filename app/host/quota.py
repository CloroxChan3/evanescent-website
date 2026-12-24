"""Storage accounting and invitation capacity."""

from django.db.models import Sum
from django.utils import timezone

from .models import Invite, Media, Member, StoragePolicy, VaultRemoval
from .security import MEMBER_CAP, OWNER_CAP


def totals(member=None):
    live = Media.objects.filter(deleted_at=None)
    if member is not None:
        live = live.filter(owner=member)
    return live.aggregate(n=Sum("size"))["n"] or 0


def legacy_total():
    return StoragePolicy.objects.values_list("legacy_bytes", flat=True).first() or 0


def pending_purge_bytes(**filters):
    return VaultRemoval.objects.filter(**filters).aggregate(n=Sum("size"))["n"] or 0


def pool_total(staff=False):
    live = (
        Media.objects.filter(deleted_at=None, owner__user__is_staff=staff).aggregate(n=Sum("size"))[
            "n"
        ]
        or 0
    )
    return live + pending_purge_bytes(owner_pool=staff)


def shared_total():
    return totals() + legacy_total() + pending_purge_bytes()


def member_count():
    return Member.objects.filter(user__is_staff=False).count()


def pending_invites():
    return Invite.objects.filter(revoked_at=None, claimed_by=None, expires_at__gt=timezone.now())


def account_used(member):
    # Pre-account uploads are charged to the owner, not the member pool.
    return (
        totals(member)
        + pending_purge_bytes(owner=member)
        + (legacy_total() if member.user.is_staff else 0)
    )


def account_cap(member):
    return min(member.cap_bytes, OWNER_CAP if member.user.is_staff else MEMBER_CAP)
