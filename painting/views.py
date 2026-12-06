from django.contrib import messages
from django.db.models.deletion import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from common.mixins import SearchFilterOrderingMixin, StudioStaffRequiredMixin
from orders.forms import OrderDeleteForm

from .forms import PaintForm, SchemeForm
from .models import Paint, PaintScheme


class InventoryAccess(StudioStaffRequiredMixin):
    resource = ""
    label = ""

    def get_queryset(self):
        return super().get_queryset().filter(created_by=self.request.user)

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            resource=self.resource, label=self.label, **kwargs
        )

    def get_success_url(self):
        return reverse(f"painting:{self.resource}_list")


class InventoryList(InventoryAccess, SearchFilterOrderingMixin, ListView):
    search_fields = ("name",)
    ordering_options = {"reverse": ("-name", "-pk")}


class InventoryDetail(InventoryAccess, DetailView):
    pass


class InventoryFormAccess:
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        if self.form_class is SchemeForm:
            kwargs["owner"] = self.request.user
        return kwargs


class InventoryCreate(InventoryFormAccess, InventoryAccess, CreateView):
    def form_valid(self, form):
        form.instance.created_by = self.request.user
        return super().form_valid(form)


class InventoryUpdate(InventoryFormAccess, InventoryAccess, UpdateView):
    template_name_suffix = "_update"


class InventoryDelete(InventoryAccess, DeleteView):
    form_class = OrderDeleteForm
    http_method_names = ["get", "post", "head", "options"]

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "This item is referenced by an existing order or proposal.")
            return redirect(self.get_success_url())


INVENTORY = {
    "paints": (Paint, PaintForm, "Paints"),
    "schemes": (PaintScheme, SchemeForm, "Paint schemes"),
}
