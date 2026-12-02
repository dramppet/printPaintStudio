from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from common.mixins import TimeStampedModelMixin
from .choices import StepStatus, StepType


class ProductionStep(TimeStampedModelMixin):
    order = models.ForeignKey(
        "orders.Order",
        on_delete=models.CASCADE,
        related_name="production_steps",
    )
    step_type = models.CharField(max_length=20, choices=StepType.choices)
    position = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(
        max_length=15,
        choices=StepStatus.choices,
        default=StepStatus.PENDING,
    )
    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="production_steps",
    )
    notes = models.TextField(blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["position", "pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["order", "position"],
                name="production_unique_position_per_order",
            ),
            models.UniqueConstraint(
                fields=["order", "step_type"],
                name="production_unique_step_type_per_order",
            ),
            models.CheckConstraint(
                condition=models.Q(position__gte=1),
                name="production_positive_step_position",
            ),
        ]

    def clean(self):
        super().clean()
        errors = {}
        order = getattr(self, "order", None)

        if order and self.step_type == StepType.PRINTING and not order.requires_printing:
            errors["step_type"] = "This order does not include printing."

        if order and self.step_type == StepType.PAINTING and not order.requires_painting:
            errors["step_type"] = "This order does not include painting."

        if self.completed_at and (
            not self.started_at or self.completed_at < self.started_at
        ):
            errors["completed_at"] = "Completion must be after the start."

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"Order #{self.order_id} — {self.get_step_type_display()}"