from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from common.mixins import CreatedByModelMixin, TimeStampedModelMixin
from common.validators import validate_image_size, validate_stl_size
from .choices import OrderStatus, QuoteStatus, ServiceType


class OrderQuerySet(models.QuerySet):
    def for_customer(self, customer):
        return self.filter(customer=customer)

    def submitted_to_studio(self):
        return self.exclude(status=OrderStatus.DRAFT)


class Order(TimeStampedModelMixin):
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    title = models.CharField(max_length=120)
    service_type = models.CharField(
        max_length=20,
        choices=ServiceType.choices,
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.DRAFT,
    )
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
    )
    target_height_mm = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
    )
    model_file = models.FileField(
        upload_to="orders/models/",
        blank=True,
        validators=[FileExtensionValidator(["stl"]), validate_stl_size],
    )
    reference_image = models.ImageField(
        upload_to="orders/references/",
        blank=True,
        validators=[validate_image_size],
    )
    print_material = models.ForeignKey(
        "printing.PrintMaterial",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orders",
    )
    paint_scheme = models.ForeignKey(
        "painting.PaintScheme",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="orders",
    )
    customer_notes = models.TextField(blank=True)

    objects = OrderQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [
            models.Index(fields=["customer", "status"]),
            models.Index(fields=["status", "created_at"]),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gte=1),
                name="orders_quantity_at_least_one",
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(target_height_mm__isnull=True)
                    | models.Q(target_height_mm__gte=1)
                ),
                name="orders_positive_height_when_set",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(service_type=ServiceType.PRINT_ONLY)
                    | models.Q(paint_scheme__isnull=True)
                ),
                name="orders_print_only_has_no_paint_scheme",
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(service_type=ServiceType.PAINT_ONLY)
                    | models.Q(
                        print_material__isnull=True,
                        target_height_mm__isnull=True,
                        model_file="",
                    )
                ),
                name="orders_paint_only_has_no_print_options",
            ),
        ]

    @property
    def requires_printing(self):
        return self.service_type in {
            ServiceType.PRINT_ONLY,
            ServiceType.PRINT_AND_PAINT,
        }

    @property
    def requires_painting(self):
        return self.service_type in {
            ServiceType.PAINT_ONLY,
            ServiceType.PRINT_AND_PAINT,
        }

    def clean(self):
        super().clean()
        errors = {}

        if self.service_type == ServiceType.PRINT_ONLY and self.paint_scheme_id:
            errors["paint_scheme"] = "Select a painting service to use a scheme."

        if self.service_type == ServiceType.PAINT_ONLY:
            if self.print_material_id:
                errors["print_material"] = "This service does not use a print material."
            if self.target_height_mm is not None:
                errors["target_height_mm"] = "This service does not set a print height."
            if self.model_file:
                errors["model_file"] = "Upload a reference image for this service."

        if errors:
            raise ValidationError(errors)

    def validate_for_submission(self):
        errors = {}

        if self.requires_printing:
            if not self.model_file:
                errors["model_file"] = "Upload an STL file."
            if not self.target_height_mm:
                errors["target_height_mm"] = "Enter the target height in millimetres."

            material = getattr(self, "print_material", None)
            if not material or not material.is_available:
                errors["print_material"] = "Select an available print material."

        if self.service_type == ServiceType.PAINT_ONLY and not self.reference_image:
            errors["reference_image"] = "Upload a photo of the printed figure."

        scheme = getattr(self, "paint_scheme", None)
        if scheme and not scheme.is_public:
            errors["paint_scheme"] = "Select a publicly available paint scheme."

        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"#{self.pk} — {self.title}"


class Quote(TimeStampedModelMixin, CreatedByModelMixin):
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="quote",
    )
    price = models.DecimalField(
        max_digits=9,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    estimated_ready_on = models.DateField()
    notes = models.TextField(blank=True)
    status = models.CharField(
        max_length=10,
        choices=QuoteStatus.choices,
        default=QuoteStatus.SENT,
    )
    decided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price__gt=0),
                name="orders_quote_positive_price",
            ),
        ]

    def validate_for_sending(self):
        if self.estimated_ready_on and self.estimated_ready_on < timezone.localdate():
            raise ValidationError(
                {"estimated_ready_on": "The estimate cannot be in the past."}
            )

    def __str__(self):
        return f"Quote for order #{self.order_id}"