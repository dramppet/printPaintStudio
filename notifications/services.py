from django.db import transaction

from .choices import NotificationEvent
from .models import Notification


@transaction.atomic
def deliver_pending_notifications(batch_size=100):
    jobs = list(
        Notification.objects.select_for_update()
        .filter(pending=True, event_type=NotificationEvent.ORDER_SUBMITTED)
        .order_by("pk")[:batch_size]
    )
    for job in jobs:
        job.message = f"Order #{job.order_id} was submitted to the studio."
        job.pending = False
    Notification.objects.bulk_update(jobs, ["message", "pending"])
    return len(jobs)
