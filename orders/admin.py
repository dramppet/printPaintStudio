from django.contrib import admin

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("title", "customer", "status", "service_type", "created_at")
    list_filter = ("status", "service_type")
    search_fields = ("title", "customer__username")
    fields = ("title", "customer", "status", "service_type", "quantity", "created_at")
    readonly_fields = ("title", "customer", "service_type", "quantity", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
