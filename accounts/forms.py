from django.contrib.auth import logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import DeleteView

from accounts.models import CustomUser
from django import forms


class RegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "email", "phone")
        labels = {"phone": "Phone number"}
        widgets = {
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
        }


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(
        attrs={"autocomplete": "username", "autofocus": True}
    ))


class ProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("username", "email", "phone")
        help_texts = {"username": "Fixed after registration."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].disabled = True


class ProfileDeleteForm(LoginRequiredMixin,DeleteView):
    model = CustomUser
    template_name = "accounts/profile_confirm_delete.html"
    success_url = reverse_lazy('home')

    def get_object(self, form):
        return self.request.user

    def form_valid(self, form):
        response = super().form_valid(form)
        logout(self.request)
        return response