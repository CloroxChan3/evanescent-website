from django.conf import settings
from django.db import models
from django.utils import timezone


class Member(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    verified_on = models.DateTimeField(null=True)
    cap_bytes = models.PositiveBigIntegerField(default=1_000_000_000)
    handle = models.CharField(max_length=32, unique=True, null=True, blank=True)
    encrypted_totp = models.BinaryField(null=True)
    last_totp_window = models.BigIntegerField(default=-1)
    session_version = models.PositiveIntegerField(default=0)
    delete_after = models.DateTimeField(null=True, blank=True, db_index=True)


class Invite(models.Model):
    digest = models.CharField(max_length=64, unique=True)
    email = models.EmailField()
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True)
    claimed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT)
    created_at = models.DateTimeField(default=timezone.now)


class UploadKey(models.Model):
    member = models.ForeignKey(Member, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64, unique=True)
    label = models.CharField(max_length=80)
    created_at = models.DateTimeField(default=timezone.now)
    revoked_at = models.DateTimeField(null=True)


class Media(models.Model):
    owner = models.ForeignKey(Member, on_delete=models.PROTECT)
    private_id = models.CharField(max_length=48, unique=True)
    share_id = models.CharField(max_length=48, unique=True, null=True)
    content_type = models.CharField(max_length=30)
    size = models.PositiveBigIntegerField()
    created_at = models.DateTimeField(default=timezone.now)
    deleted_at = models.DateTimeField(null=True)


class Audit(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    event = models.CharField(max_length=60)
    subject = models.CharField(max_length=128)
    reason = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(default=timezone.now)


class RateBucket(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    hits = models.PositiveIntegerField(default=0)
    expires = models.PositiveBigIntegerField(db_index=True)


class AccountAttemptWindow(models.Model):
    key = models.CharField(max_length=64, primary_key=True)
    # Bounded [epoch nanoseconds, random admission token] pairs; no raw identifiers.
    attempts = models.JSONField(default=list)
    revision = models.PositiveBigIntegerField(default=0)
    expires_ns = models.PositiveBigIntegerField(default=0, db_index=True)


class StoragePolicy(models.Model):
    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    legacy_bytes = models.PositiveBigIntegerField(default=0)


class EmbedPreference(models.Model):
    member = models.OneToOneField(
        Member, on_delete=models.CASCADE, related_name="embed_preferences"
    )
    title = models.CharField(max_length=256, blank=True, default="Evanescent")
    site_name = models.CharField(max_length=80, blank=True, default="evanescent.cool")
    description = models.CharField(max_length=512, blank=True, default="")
    image_alt = models.CharField(max_length=200, blank=True, default="Uploaded image")
    color = models.CharField(max_length=7, default="#3b82f6")


class PendingEmailChange(models.Model):
    member = models.OneToOneField(Member, on_delete=models.CASCADE)
    previous_email = models.EmailField(max_length=150)
    new_email = models.EmailField(max_length=150)
    token_digest = models.CharField(max_length=64, unique=True)
    auth_digest = models.CharField(max_length=64)
    session_version = models.PositiveIntegerField()
    expires_at = models.DateTimeField()


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=180, unique=True)
    summary = models.CharField(max_length=300, blank=True)
    category = models.CharField(max_length=50, blank=True)
    body = models.TextField(max_length=30000)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True, db_index=True)

    class Meta:
        ordering = ("-published_at", "-created_at")


class DiscordAccount(models.Model):
    member = models.OneToOneField(Member, on_delete=models.CASCADE)
    discord_id = models.CharField(max_length=20, unique=True)
    session_version = models.PositiveIntegerField(default=0)


class DiscordLinkCode(models.Model):
    member = models.OneToOneField(Member, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64, unique=True)
    expires_at = models.DateTimeField()
    session_version = models.PositiveIntegerField()


class DiscordDestination(models.Model):
    guild_id = models.CharField(max_length=20, primary_key=True)
    channel_id = models.CharField(max_length=20)


class DiscordAnnouncement(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued"
        SENDING = "sending"
        DISPATCHING = "dispatching"
        SENT = "sent"
        FAILED = "failed"
        CANCELED = "canceled"
        UNCERTAIN = "uncertain"

    post = models.OneToOneField(BlogPost, on_delete=models.CASCADE)
    guild_id = models.CharField(max_length=20)
    channel_id = models.CharField(max_length=20)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.QUEUED)
    receipt_digest = models.CharField(max_length=64, blank=True)
    discord_message_id = models.CharField(max_length=20, blank=True)
    started_at = models.DateTimeField(null=True)


class DiscordOwnerApproval(models.Model):
    owner = models.OneToOneField(Member, on_delete=models.CASCADE)
    discord_id = models.CharField(max_length=20)
    guild_id = models.CharField(max_length=20)
    operation = models.CharField(max_length=10)
    target = models.CharField(max_length=150)
    target_version = models.PositiveIntegerField(null=True)
    email = models.EmailField(max_length=150)
    session_version = models.PositiveIntegerField()
    nonce = models.CharField(max_length=43)
    code_digest = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)


class VaultRemoval(models.Model):
    private_id = models.CharField(max_length=48, unique=True)
    size = models.PositiveBigIntegerField()
    owner = models.ForeignKey(Member, null=True, on_delete=models.SET_NULL)
    owner_pool = models.BooleanField(default=False)


class DiscordBotConfiguration(models.Model):
    guild_id = models.CharField(max_length=20, primary_key=True)
    data = models.JSONField(default=dict)
    updated_at = models.DateTimeField(auto_now=True)
    last_poll = models.DateTimeField(null=True, blank=True)


class DiscordBanCase(models.Model):
    guild_id = models.CharField(max_length=20)
    case_number = models.PositiveBigIntegerField()
    subject_id = models.CharField(max_length=20)
    issuer_id = models.CharField(max_length=20)
    applied_at = models.DateTimeField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("guild_id", "case_number"), name="unique_appeal_ban_case"
            ),
        ]
        indexes = [models.Index(fields=["guild_id", "subject_id", "-applied_at"])]


class DiscordAppealReviewer(models.Model):
    member = models.OneToOneField(Member, on_delete=models.CASCADE)


class DiscordAppeal(models.Model):
    class Status(models.TextChoices):
        SUBMITTED = "submitted", "Awaiting review"
        SECOND = "second", "Awaiting second review"
        ACCEPTED = "accepted", "Accepted"
        DENIED = "denied", "Denied"

    reference = models.CharField(max_length=43, unique=True, editable=False)
    guild_id = models.CharField(max_length=20)
    subject_id = models.CharField(max_length=20)
    case = models.OneToOneField(DiscordBanCase, null=True, blank=True, on_delete=models.PROTECT)
    statement = models.TextField(max_length=3000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.SUBMITTED)
    public_reason = models.CharField(max_length=800, blank=True)
    manually_verified_at = models.DateTimeField(null=True, blank=True)
    manual_issuer_id = models.CharField(max_length=20, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("guild_id", "subject_id"),
                condition=models.Q(status__in=("submitted", "second")),
                name="unique_open_discord_appeal",
            ),
        ]


class DiscordAppealReview(models.Model):
    appeal = models.ForeignKey(DiscordAppeal, on_delete=models.CASCADE, related_name="reviews")
    reviewer = models.ForeignKey(Member, null=True, on_delete=models.SET_NULL)
    reviewer_discord_id = models.CharField(max_length=20)
    decision = models.CharField(max_length=12)
    reason = models.CharField(max_length=800)
    fallback_note = models.CharField(max_length=400, blank=True)
    finalized = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)


class DiscordAppealNotice(models.Model):
    class State(models.TextChoices):
        QUEUED = "queued"
        SENDING = "sending"
        SENT = "sent"
        FAILED = "failed"
        UNCERTAIN = "uncertain"

    appeal = models.OneToOneField(DiscordAppeal, on_delete=models.CASCADE)
    state = models.CharField(max_length=12, choices=State.choices, default=State.QUEUED)
    receipt_digest = models.CharField(max_length=64, blank=True)
    started_at = models.DateTimeField(null=True)
