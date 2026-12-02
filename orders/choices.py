from django.db import models


class ServiceType(models.TextChoices):
    PRINT_ONLY = "PRINT_ONLY", "3D printing"
    PAINT_ONLY = "PAINT_ONLY", "Painting"
    PRINT_AND_PAINT = "PRINT_AND_PAINT", "3D printing and painting"


class OrderStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    SUBMITTED = "SUBMITTED", "Submitted"
    IN_PRODUCTION = "IN_PRODUCTION", "In production"
    COMPLETED = "COMPLETED", "Completed"
    CANCELLED = "CANCELLED", "Cancelled"


class QuoteStatus(models.TextChoices):
    SENT = "SENT", "Sent"
    ACCEPTED = "ACCEPTED", "Accepted"
    DECLINED = "DECLINED", "Declined"