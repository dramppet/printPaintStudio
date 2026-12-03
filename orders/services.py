from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from .choices import OrderStatus
from .models import Order


@transaction.atomic
def submit_order(*, order_id, customer):
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.customer_id != customer.pk:
        raise PermissionDenied

    if order.status != OrderStatus.DRAFT:
        raise ValidationError("Only draft orders can be submitted.")

    order.full_clean()
    order.validate_for_submission()
    order.status = OrderStatus.SUBMITTED
    order.save(update_fields=["status", "updated_at"])
    return order