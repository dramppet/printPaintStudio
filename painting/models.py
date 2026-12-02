from django.core.exceptions import ValidationError
from django.db import models

from common.mixins import CreatedByModelMixin, TimeStampedModelMixin
from common.validators import validate_hex_color
from orders.choices import ServiceType
from .choices import PaintFinish, PaintType, ProposalStatus


class Paint(TimeStampedModelMixin, CreatedByModelMixin):
    name = models.CharField(max_length=100)
    brand = models.CharField(max_length=100)
    paint_type = models.CharField(max_length=10, choices=PaintType.choices)
    hex_color = models.CharField(max_length=7, validators=[validate_hex_color])
    finish = models.CharField(max_length=10, choices=PaintFinish.choices)
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["name", "brand", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["name", "brand", "paint_type", "finish"],
                name="painting_unique_paint_variant",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.brand})"


class PaintScheme(TimeStampedModelMixin, CreatedByModelMixin):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    paints = models.ManyToManyField(Paint, related_name="schemes")
    is_public = models.BooleanField(default=False)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class ColorProposal(TimeStampedModelMixin, CreatedByModelMixin):
    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="color_proposals",
    )
    paints = models.ManyToManyField(
        Paint,
        through="ProposalPaint",
        related_name="color_proposals",
    )
    status = models.CharField(
        max_length=20,
        choices=ProposalStatus.choices,
        default=ProposalStatus.DRAFT,
    )
    notes = models.TextField(blank=True)
    client_feedback = models.TextField(blank=True)
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(status=ProposalStatus.APPROVED),
                name="painting_one_approved_proposal_per_order",
            ),
            models.UniqueConstraint(
                fields=["order"],
                condition=models.Q(status=ProposalStatus.PENDING),
                name="painting_one_pending_proposal_per_order",
            ),
        ]

    def clean(self):
        super().clean()
        order = getattr(self, "order", None)

        if order and order.service_type == ServiceType.PRINT_ONLY:
            raise ValidationError(
                {"order": "This order does not include painting."}
            )

    def __str__(self):
        return f"Color proposal #{self.pk} for order #{self.order_id}"


class ProposalPaint(models.Model):
    proposal = models.ForeignKey(
        ColorProposal,
        on_delete=models.CASCADE,
        related_name="paint_assignments",
    )
    paint = models.ForeignKey(
        Paint,
        on_delete=models.PROTECT,
        related_name="proposal_assignments",
    )
    part_name = models.CharField(max_length=80)
    application_notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["part_name", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["proposal", "paint", "part_name"],
                name="painting_unique_paint_per_proposal_part",
            ),
        ]

    def __str__(self):
        return f"{self.part_name} — {self.paint}"