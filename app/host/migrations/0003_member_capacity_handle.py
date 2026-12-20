from django.db import migrations, models

def set_caps(apps, schema_editor):
    Member = apps.get_model("host", "Member")
    Member.objects.filter(user__is_staff=False).update(cap_bytes=1_000_000_000)
    Member.objects.filter(user__is_staff=True).update(cap_bytes=2_000_000_000)

class Migration(migrations.Migration):
    dependencies = [("host", "0002_member_session_version")]
    operations = [
        migrations.AddField(model_name="member", name="handle", field=models.CharField(max_length=32, unique=True, null=True, blank=True)),
        migrations.AlterField(model_name="member", name="cap_bytes", field=models.PositiveBigIntegerField(default=1_000_000_000)),
        migrations.RunPython(set_caps, migrations.RunPython.noop),
    ]
