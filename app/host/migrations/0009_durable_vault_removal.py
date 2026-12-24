from itertools import islice

import django.db.models.deletion
from django.db import migrations, models


def recover_old_tombstones(apps, schema_editor):
    """A prior unlink failure could leave an unaccounted file. Requeue all tombstones."""
    media = apps.get_model("host", "Media")
    removal = apps.get_model("host", "VaultRemoval")
    db = schema_editor.connection.alias
    tombstones = media.objects.using(db).filter(deleted_at__isnull=False)
    tombstones.update(share_id=None)
    rows = tombstones.select_related("owner__user").iterator(chunk_size=200)
    while batch := list(islice(rows, 200)):
        queued = set(
            removal.objects.using(db)
            .filter(private_id__in=[row.private_id for row in batch])
            .values_list("private_id", flat=True)
        )
        removal.objects.using(db).bulk_create(
            [
                removal(
                    private_id=row.private_id,
                    size=row.size,
                    owner_id=row.owner_id,
                    owner_pool=row.owner.user.is_staff,
                )
                for row in batch
                if row.private_id not in queued
            ],
            batch_size=200,
        )


class Migration(migrations.Migration):
    dependencies = [("host", "0008_discordappeal_discordappealnotice_and_more")]
    operations = [
        migrations.AddField(
            model_name="vaultremoval",
            name="owner",
            field=models.ForeignKey(
                null=True, on_delete=django.db.models.deletion.SET_NULL, to="host.member"
            ),
        ),
        migrations.AddField(
            model_name="vaultremoval",
            name="owner_pool",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(recover_old_tombstones, migrations.RunPython.noop),
    ]
