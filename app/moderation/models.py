"""Private mirror of Discord moderation cases and one-time reversal requests."""

from django.conf import settings
from django.db import models


class ModerationCase(models.Model):
    class Action(models.TextChoices):
        WARN = "warn", "Warning"
        KICK = "kick", "Kick"
        BAN = "ban", "Ban"

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPLIED = "applied", "Applied"
        FAILED = "failed", "Failed"
        UNVERIFIED = "unverified", "Unverified"

    guild_id = models.CharField(max_length=20)
    number = models.PositiveBigIntegerField()
    subject_id = models.CharField(max_length=20)
    actor_id = models.CharField(max_length=20)
    action = models.CharField(max_length=8, choices=Action.choices)
    status = models.CharField(max_length=12, choices=Status.choices)
    reason = models.CharField(max_length=400)
    created_at = models.DateTimeField()
    revision = models.PositiveBigIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("guild_id", "number"), name="mod_case_guild_number"),
        ]
        indexes = [
            models.Index(fields=("guild_id", "subject_id", "number"), name="mod_case_subject"),
        ]


class UnbanJob(models.Model):
    class Source(models.TextChoices):
        MANUAL = "manual", "Manual"
        APPEAL = "appeal", "Appeal"

    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        CLAIMED = "claimed", "Claimed"
        SENT = "sent", "Unbanned"
        FAILED = "failed", "Failed"
        STALE = "stale", "No action taken"
        UNCERTAIN = "uncertain", "Needs manual verification"

    case = models.OneToOneField(ModerationCase, related_name="unban_job", on_delete=models.PROTECT)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    source = models.CharField(max_length=8, choices=Source.choices)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.QUEUED)
    requested_at = models.DateTimeField(auto_now_add=True)
    claimed_at = models.DateTimeField(null=True)
    resolved_at = models.DateTimeField(null=True)
    receipt_digest = models.CharField(max_length=64, blank=True)

    class Meta:
        indexes = [models.Index(fields=("status", "id"), name="mod_unban_status_order")]
