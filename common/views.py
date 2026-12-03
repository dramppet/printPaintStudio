from django.views.generic import TemplateView

from portfolio.views import PublishedShowcases


class HomeView(PublishedShowcases, TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            showcases=self.get_queryset()[:3],
            **kwargs,
        )
