from django.db import models
from django.conf import settings

class TimeStampedModelMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class CreatedByModelMixin(models.Model):
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="%(app_label)s_%(class)s_created",
    )

    class Meta:
        abstract = True

from functools import reduce
from operator import or_

from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q


class CustomerOrderAccessMixin(LoginRequiredMixin):
    def get_queryset(self):
        return super().get_queryset().filter(customer=self.request.user)


class StudioStaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    required_permission = None

    def test_func(self):
        user = self.request.user
        is_studio_staff = user.groups.filter(name="StudioStaff").exists()

        return is_studio_staff and (
            self.required_permission is None
            or user.has_perm(self.required_permission)
        )


class SearchFilterOrderingMixin:
    search_fields = ()
    filter_options = {}
    ordering_options = {}

    def get_queryset(self):
        queryset = super().get_queryset()
        search_term = self.request.GET.get("q", "").strip()

        if search_term and self.search_fields:
            conditions = (
                Q(**{f"{field}__icontains": search_term})
                for field in self.search_fields
            )
            queryset = queryset.filter(reduce(or_, conditions))

        for parameter, choices in self.filter_options.items():
            value = self.request.GET.get(parameter, "")

            if value in choices:
                queryset = queryset.filter(**choices[value])

        ordering = self.ordering_options.get(self.request.GET.get("sort"))
        if ordering:
            queryset = queryset.order_by(*ordering)

        return queryset