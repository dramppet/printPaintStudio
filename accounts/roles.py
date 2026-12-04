from django.apps import apps as installed_apps
from django.contrib.auth.management import create_permissions


def configure_roles(sender, apps, using, verbosity, **kwargs):
    group = apps.get_model("auth", "Group")
    permission = apps.get_model("auth", "Permission")
    studio_permissions = {
        "orders": ("view_order",),
        "painting": (
            "view_paint", "add_paint", "change_paint", "delete_paint",
            "view_paintscheme", "add_paintscheme", "change_paintscheme", "delete_paintscheme",
        ),
    }

    group.objects.using(using).get_or_create(name="Customers")
    studio, _ = group.objects.using(using).get_or_create(name="StudioStaff")
    for app_label, codenames in studio_permissions.items():
        create_permissions(
            installed_apps.get_app_config(app_label), using=using, apps=apps, verbosity=verbosity
        )
        permissions = permission.objects.using(using).filter(
            content_type__app_label=app_label, codename__in=codenames
        )
        studio.permissions.add(*permissions)
