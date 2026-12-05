from django.test import TestCase, override_settings
from django.urls import reverse


class PublicPagesTests(TestCase):
    def test_home_and_gallery_render_without_login(self):
        self.assertContains(self.client.get(reverse("home")), "Gallery")
        self.assertEqual(self.client.get(reverse("portfolio:list")).status_code, 200)

    @override_settings(DEBUG=False, SECURE_SSL_REDIRECT=False)
    def test_missing_page_uses_custom_template(self):
        response = self.client.get("/page-that-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")
