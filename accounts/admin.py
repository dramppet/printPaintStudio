from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from accounts.models import CustomUser


@admin.register(CustomUser)
class StudioUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Studio", {"fields": ("phone",)}),)
