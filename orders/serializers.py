from rest_framework import serializers

from .models import Order


class OrderSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = (
            "id", "title", "service_type", "status", "quantity",
            "target_height_mm", "created_at", "updated_at",
        )
        read_only_fields = fields
