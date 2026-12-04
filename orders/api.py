from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated

from .models import Order
from .serializers import OrderSummarySerializer


class OrderPagination(PageNumberPagination):
    page_size = 12


class MyOrdersAPI(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderSummarySerializer
    pagination_class = OrderPagination

    def get_queryset(self):
        return Order.objects.for_customer(self.request.user)
