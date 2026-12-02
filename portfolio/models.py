from django.core.exceptions import ValidationError
from django.db import models

from common.mixins import TimeStampedModelMixin
from common.validators import validate_image_size
from orders.choices import OrderStatus


class Showcase(TimeStampedModelMixin):
    order = models.OneToOneField(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="showcase",
    )
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    before_image = models.ImageField(
        upload_to="portfolio/before/",
        blank=True,
        validators=[validate_image_size],
    )
    after_image = models.ImageField(
        upload_to="portfolio/after/",
        validators=[validate_image_size],
    )
    consent_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-published_at", "-pk"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(published_at__isnull=True)
                    | models.Q(consent_at__isnull=False)
                ),
                name="portfolio_publication_requires_consent",
            ),
        ]

    def clean(self):
        super().clean()
        order = getattr(self, "order", None)

        if self.published_at and order and order.status != OrderStatus.COMPLETED:
            raise ValidationError(
                {"published_at": "Only completed orders can be published."}
            )

    def __str__(self):
        return self.title