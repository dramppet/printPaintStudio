from django import template

register = template.Library()


@register.filter
def studio_staff(user):
    return user.is_authenticated and user.groups.filter(name="StudioStaff").exists()


@register.filter
def order_class(status):
    return {
        "DRAFT": "draft",
        "SUBMITTED": "submitted",
        "IN_PRODUCTION": "submitted",
        "COMPLETED": "completed",
        "CANCELLED": "draft",
    }.get(status, "draft")
