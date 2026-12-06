from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView

from .models import Notification


class Inbox(LoginRequiredMixin, ListView):
    template_name = "notifications/inbox.html"
    paginate_by = 20

    def get_queryset(self):
        return Notification.objects.filter(
            recipient=self.request.user, pending=False
        ).select_related("order")