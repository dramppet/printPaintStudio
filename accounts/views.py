from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView, LogoutView
from django.db import transaction
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from .forms import LoginForm, ProfileForm, RegisterForm


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("accounts:login")

    @transaction.atomic
    def form_valid(self, form):
        response = super().form_valid(form)
        customers, _ = Group.objects.get_or_create(name="Customers")
        self.object.groups.add(customers)
        return response


class StudioLoginView(LoginView):
    authentication_form = LoginForm
    template_name = "accounts/login.html"


class StudioLogoutView(LogoutView):
    pass


class ProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user
