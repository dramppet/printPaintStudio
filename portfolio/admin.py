from django.contrib import admin
from django.contrib.admin.widgets import AdminFileWidget
from django.db import models

from .models import Showcase


class PrivateUploadWidget(AdminFileWidget):
    template_name = "django/forms/widgets/file.html"


@admin.register(Showcase)
class ShowcaseAdmin(admin.ModelAdmin):
    formfield_overrides = {models.ImageField: {"widget": PrivateUploadWidget}}
    list_display = ("title", "order", "published_at", "consent_at")
