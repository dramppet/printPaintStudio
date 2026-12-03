from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from orders.choices import OrderStatus
from orders.models import Order
from .choices import ProposalStatus
from .models import ColorProposal


@transaction.atomic
def decide_color_proposal(*, order_id, proposal_id, customer, approve, feedback=""):
    order = Order.objects.select_for_update().get(pk=order_id)

    if order.customer_id != customer.pk:
        raise PermissionDenied

    if order.status not in {OrderStatus.SUBMITTED, OrderStatus.IN_PRODUCTION}:
        raise ValidationError("This order is not accepting color decisions.")

    proposal = ColorProposal.objects.get(pk=proposal_id, order=order)

    if proposal.status != ProposalStatus.PENDING:
        raise ValidationError("This proposal is no longer awaiting a decision.")

    if order.color_proposals.filter(status=ProposalStatus.APPROVED).exists():
        raise ValidationError("This order already has approved colors.")

    if not proposal.paint_assignments.exists():
        raise ValidationError("The proposal must contain at least one paint.")

    feedback = feedback.strip()

    if not approve and not feedback:
        raise ValidationError({"client_feedback": "Describe the changes you want."})

    proposal.status = (
        ProposalStatus.APPROVED if approve else ProposalStatus.CHANGES_REQUESTED
    )
    proposal.client_feedback = feedback
    proposal.decided_at = timezone.now()
    proposal.full_clean()
    proposal.save(update_fields=[
        "status", "client_feedback", "decided_at", "updated_at",
    ])
    return proposal