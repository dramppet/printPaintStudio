from django.db import models


class StepType(models.TextChoices):
    PRINTING = "PRINTING", "Printing"
    PREPARATION = "PREPARATION", "Preparation"
    PAINTING = "PAINTING", "Painting"
    QUALITY_CHECK = "QUALITY_CHECK", "Quality check"


class StepStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    IN_PROGRESS = "IN_PROGRESS", "In progress"
    COMPLETED = "COMPLETED", "Completed"