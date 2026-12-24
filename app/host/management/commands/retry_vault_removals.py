"""Reconcile queued file removals without purging expired accounts."""

from django.core.management.base import BaseCommand, CommandError

from host.models import VaultRemoval
from host.vault_cleanup import remove_queued_blobs


class Command(BaseCommand):
    help = "Report or retry queued vault removals without purging accounts."

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true")

    def handle(self, *args, **options):
        self.stdout.write(f"{VaultRemoval.objects.count()} queued vault removal(s).")
        if not options["apply"]:
            self.stdout.write("No changes without --apply.")
            return
        failed = remove_queued_blobs()
        if failed:
            raise CommandError(f"{failed} vault file(s) remain queued for retry.")
