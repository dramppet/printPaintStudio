from django.urls import path

from .views import Gallery, ShowcaseDetail, ShowcaseImage

app_name = "portfolio"
urlpatterns = [
    path("", Gallery.as_view(), name="list"),
    path("<int:pk>/", ShowcaseDetail.as_view(), name="detail"),
    path("<int:pk>/<slug:kind>/", ShowcaseImage.as_view(), name="image"),
]
