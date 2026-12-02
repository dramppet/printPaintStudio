from django.db import models


class PrintMethodCode(models.TextChoices):
    FDM = "FDM", "FDM"
    SLA = "SLA", "SLA"
    MSLA = "MSLA", "MSLA"


class MaterialType(models.TextChoices):
    PLA = "PLA", "PLA"
    PETG = "PETG", "PETG"
    ABS = "ABS", "ABS"
    TPU = "TPU", "TPU"
    STANDARD_RESIN = "STANDARD_RESIN", "Standard resin"
    TOUGH_RESIN = "TOUGH_RESIN", "Tough resin"