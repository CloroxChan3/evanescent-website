from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("host", "0006_discorddestination_vaultremoval_member_delete_after_and_more")]
    operations = [
        migrations.CreateModel(
            name="DiscordBotConfiguration",
            fields=[
                ("guild_id", models.CharField(max_length=20, primary_key=True, serialize=False)),
                ("data", models.JSONField(default=dict)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("last_poll", models.DateTimeField(blank=True, null=True)),
            ],
        )
    ]
