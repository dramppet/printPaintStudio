from django.contrib.auth.models import AbstractUser
from django.db import models

from common.validators import validate_phone_number


class CustomUser(AbstractUser):
    email = models.EmailField(
        unique=True,
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        validators=[validate_phone_number]
    )

    update_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ['username']
        verbose_name = 'User'
        db_table = 'Users'

    def __str__(self):
        return self.username