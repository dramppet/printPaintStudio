from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404
from django.views import View
from django.views.generic import DetailView, ListView
from PIL import Image, UnidentifiedImageError

from orders.choices import OrderStatus

from .models import Showcase


class PublishedShowcases:
    def get_queryset(self):
        return Showcase.objects.filter(
            published_at__isnull=False, consent_at__isnull=False,
            order__status=OrderStatus.COMPLETED,
        )


class Gallery(PublishedShowcases, ListView):
    paginate_by = 12


class ShowcaseDetail(PublishedShowcases, DetailView):
    pass


class ShowcaseImage(PublishedShowcases, View):
    def get(self, request, pk, kind):
        showcase = get_object_or_404(self.get_queryset(), pk=pk)
        upload = {"before": showcase.before_image, "after": showcase.after_image}.get(kind)
        if not upload:
            raise Http404
        try:
            file = upload.open("rb")
        except FileNotFoundError as error:
            raise Http404 from error

        allowed_types = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp", "GIF": "image/gif"}
        try:
            image = Image.open(file)
            content_type = allowed_types.get(image.format)
            file.seek(0)
        except (UnidentifiedImageError, OSError) as error:
            file.close()
            raise Http404 from error

        if content_type is None:
            file.close()
            raise Http404
        return FileResponse(file, content_type=content_type)
