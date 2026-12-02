from django.db import models

from common.mixins import TimeStampedModelMixin
from .choices import MaterialType, PrintMethodCode


class PrintMethod(models.Model):
    code = models.CharField(
        max_length=10,
        choices=PrintMethodCode.choices,
        default=PrintMethodCode.FDM,
        unique=True,
    )
    name = models.CharField(max_length=80)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class PrintMaterial(TimeStampedModelMixin):
    name = models.CharField(max_length=100, unique=True)
    material_type = models.CharField(
        max_length=20,
        choices=MaterialType.choices,
        default=MaterialType.PLA,
        db_index=True,
    )
    description = models.TextField(blank=True)
    methods = models.ManyToManyField(
        PrintMethod,
        related_name="materials",
    )
    is_available = models.BooleanField(default=True)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name