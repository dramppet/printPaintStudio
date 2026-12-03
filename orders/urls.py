from django.urls import path

from .views import (
    OrderCreate, OrderDelete, OrderDetail, OrderDownload, OrderList, OrderSubmit,
    OrderUpdate, StudioOrderDetail, StudioOrderDownload, StudioQueue,
)

app_name = "orders"
urlpatterns = [
    path("", OrderList.as_view(), name="list"),
    path("studio/", StudioQueue.as_view(), name="studio_queue"),
    path("studio/<int:pk>/", StudioOrderDetail.as_view(), name="studio_detail"),
    path("studio/<int:pk>/files/<slug:kind>/", StudioOrderDownload.as_view(), name="studio_download"),
    path("new/", OrderCreate.as_view(), name="create"),
    path("<int:pk>/", OrderDetail.as_view(), name="detail"),
    path("<int:pk>/edit/", OrderUpdate.as_view(), name="update"),
    path("<int:pk>/delete/", OrderDelete.as_view(), name="delete"),
    path("<int:pk>/submit/", OrderSubmit.as_view(), name="submit"),
    path("<int:pk>/files/<slug:kind>/", OrderDownload.as_view(), name="download"),
]
