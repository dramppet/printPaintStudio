from django.urls import path

from .views import ProfileView, RegisterView, StudioLoginView, StudioLogoutView

app_name = "accounts"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", StudioLoginView.as_view(), name="login"),
    path("logout/", StudioLogoutView.as_view(), name="logout"),
    path("profile/", ProfileView.as_view(), name="profile"),
]
