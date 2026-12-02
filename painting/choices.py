from django.db import models


class PaintType(models.TextChoices):
    ACRYLIC = "ACRYLIC", "Acrylic"
    ENAMEL = "ENAMEL", "Enamel"
    LACQUER = "LACQUER", "Lacquer"


class PaintFinish(models.TextChoices):
    MATTE = "MATTE", "Matte"
    SATIN = "SATIN", "Satin"
    GLOSS = "GLOSS", "Gloss"
    METALLIC = "METALLIC", "Metallic"


class ProposalStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    PENDING = "PENDING", "Awaiting approval"
    APPROVED = "APPROVED", "Approved"
    CHANGES_REQUESTED = "CHANGES_REQUESTED", "Changes requested"