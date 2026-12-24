from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("host", "0009_durable_vault_removal")]
    operations = [
        migrations.CreateModel(
            name="AccountAttemptWindow",
            fields=[
                ("key", models.CharField(max_length=64, primary_key=True, serialize=False)),
                ("attempts", models.JSONField(default=list)),
                ("revision", models.PositiveBigIntegerField(default=0)),
                ("expires_ns", models.PositiveBigIntegerField(db_index=True, default=0)),
            ],
        ),
    ]
