from django.urls import path

from .views import (
    INVENTORY, InventoryCreate, InventoryDelete, InventoryDetail, InventoryList, InventoryUpdate,
)

app_name = "painting"
urlpatterns = []
for resource, (model, form_class, label) in INVENTORY.items():
    config = {"resource": resource, "model": model, "label": label}
    forms = {"form_class": form_class, **config}
    for path_suffix, name, view, options, action in (
        ("", "list", InventoryList, config, "view"),
        ("new/", "create", InventoryCreate, forms, "add"),
        ("<int:pk>/", "detail", InventoryDetail, config, "view"),
        ("<int:pk>/edit/", "update", InventoryUpdate, forms, "change"),
        ("<int:pk>/delete/", "delete", InventoryDelete, config, "delete"),
    ):
        urlpatterns.append(
            path(
                f"{resource}/{path_suffix}",
                view.as_view(
                    **options,
                    required_permission=f"painting.{action}_{model._meta.model_name}",
                ),
                name=f"{resource}_{name}",
            )
        )
