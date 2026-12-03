from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, FormView, ListView, UpdateView

from common.mixins import CustomerOrderAccessMixin, SearchFilterOrderingMixin, StudioStaffRequiredMixin
from .choices import OrderStatus
from .forms import OrderDeleteForm, OrderForm, OrderSubmitForm, OrderUpdateForm
from .models import Order
from .services import submit_order


class DraftAccessMixin(CustomerOrderAccessMixin):
    def get_queryset(self):
        queryset = super().get_queryset().filter(status=OrderStatus.DRAFT)
        if self.request.method == "POST":
            queryset = queryset.select_for_update()
        return queryset

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class OrderList(CustomerOrderAccessMixin, SearchFilterOrderingMixin, ListView):
    model = Order
    context_object_name = "orders"
    paginate_by = 12
    search_fields = ("title",)
    ordering_options = {"oldest": ("created_at", "pk"), "title": ("title", "pk")}
    filter_options = {"status": {s.value: {"status": s.value} for s in OrderStatus}}

    def get_context_data(self, **kwargs):
        return super().get_context_data(status_options=OrderStatus.choices, **kwargs)


class OrderDetail(CustomerOrderAccessMixin, DetailView):
    queryset = Order.objects.select_related("paint_scheme", "print_material")


class OrderCreate(LoginRequiredMixin, CreateView):
    model = Order
    form_class = OrderForm

    def form_valid(self, form):
        form.instance.customer = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("orders:detail", args=[self.object.pk])


class OrderUpdate(DraftAccessMixin, UpdateView):
    model = Order
    form_class = OrderUpdateForm
    template_name_suffix = "_update"

    def get_success_url(self):
        return reverse("orders:detail", args=[self.object.pk])


class OrderDelete(DraftAccessMixin, DeleteView):
    model = Order
    form_class = OrderDeleteForm
    success_url = reverse_lazy("orders:list")
    http_method_names = ["get", "post", "head", "options"]


class OrderSubmit(LoginRequiredMixin, FormView):
    form_class = OrderSubmitForm
    template_name = "orders/order_submit.html"

    def get_order(self):
        return get_object_or_404(
            Order.objects.for_customer(self.request.user),
            pk=self.kwargs["pk"], status=OrderStatus.DRAFT,
        )

    def get_context_data(self, **kwargs):
        return super().get_context_data(order=self.order, **kwargs)

    def get(self, request, *args, **kwargs):
        self.order = self.get_order()
        return super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        self.order = self.get_order()
        return super().post(request, *args, **kwargs)

    def form_valid(self, form):
        try:
            submit_order(order_id=self.order.pk, customer=self.request.user)
        except Order.DoesNotExist as error:
            raise Http404 from error
        except ValidationError as error:
            for message in error.messages:
                form.add_error(None, message)
            return self.form_invalid(form)
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("orders:detail", args=[self.order.pk])


class OrderDownload(LoginRequiredMixin, View):
    def get_queryset(self):
        return Order.objects.for_customer(self.request.user)

    def get(self, request, pk, kind):
        order = get_object_or_404(self.get_queryset(), pk=pk)
        files = {"model": order.model_file, "reference": order.reference_image}
        upload = files.get(kind)
        if not upload:
            raise Http404
        try:
            return FileResponse(upload.open("rb"), as_attachment=True)
        except FileNotFoundError as error:
            raise Http404 from error


class StudioQueue(StudioStaffRequiredMixin, ListView):
    required_permission = "orders.view_order"
    template_name = "orders/studio_queue.html"
    paginate_by = 20

    def get_queryset(self):
        return Order.objects.submitted_to_studio().select_related("customer")


class StudioOrderDetail(StudioStaffRequiredMixin, DetailView):
    required_permission = "orders.view_order"
    template_name = "orders/studio_detail.html"
    queryset = Order.objects.submitted_to_studio().select_related(
        "customer", "print_material", "paint_scheme"
    )


class StudioOrderDownload(StudioStaffRequiredMixin, OrderDownload):
    required_permission = "orders.view_order"

    def get_queryset(self):
        return Order.objects.submitted_to_studio()
