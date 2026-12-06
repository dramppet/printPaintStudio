import time

from django.core.management.base import BaseCommand, CommandError
from django.db import OperationalError, close_old_connections, connection

from notifications.services import deliver_pending_notifications


class Command(BaseCommand):
    help = "Deliver queued order notifications in a separate process."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="Process one batch and exit.")
        parser.add_argument("--interval", type=float, default=5, help="Idle polling interval in seconds.")

    def handle(self, *args, **options):
        interval = options["interval"]
        if not 0 < interval <= 3600:
            raise CommandError("--interval must be greater than 0 and at most 3600.")

        if options["once"]:
            processed = deliver_pending_notifications()
            self.stdout.write(f"Delivered {processed} notification(s).")
            return

        try:
            while True:
                close_old_connections()
                try:
                    processed = deliver_pending_notifications()
                except OperationalError as error:
                    if connection.vendor != "sqlite" or "locked" not in str(error):
                        raise
                    time.sleep(interval)
                    continue
                if processed:
                    self.stdout.write(f"Delivered {processed} notification(s).")
                else:
                    time.sleep(interval)
        except KeyboardInterrupt:
            return
