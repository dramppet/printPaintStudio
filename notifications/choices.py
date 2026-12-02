from django.db import models


class NotificationEvent(models.TextChoices):
    QUOTE_SENT = "QUOTE_SENT", "New quote"
    COLOR_PROPOSAL = "COLOR_PROPOSAL", "New color proposal"
    ORDER_COMPLETED = "ORDER_COMPLETED", "Order completed"