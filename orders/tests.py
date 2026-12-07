from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from notifications.models import Notification
from notifications.services import deliver_pending_notifications

from .choices import OrderStatus, ServiceType
from .models import Order
from .services import submit_order


class OrdersTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.customer = users.create_user("customer", "customer@example.com")
        cls.other = users.create_user("other", "other@example.com")
        cls.studio = users.create_user("studio", "studio@example.com")
        cls.studio.groups.add(Group.objects.get(name="StudioStaff"))
        cls.order = Order.objects.create(
            customer=cls.customer, title="Dragon", service_type=ServiceType.PAINT_ONLY
        )
        cls.other_order = Order.objects.create(
            customer=cls.other, title="Knight", service_type=ServiceType.PRINT_ONLY
        )

    def setUp(self):
        self.client.force_login(self.customer)

    def test_guest_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("orders:list"))
        self.assertRedirects(response, "/accounts/login/?next=/orders/")

    def test_list_renders_and_hides_other_orders(self):
        response = self.client.get(reverse("orders:list"))
        self.assertContains(response, "Dragon")
        self.assertNotContains(response, "Knight")
        self.assertContains(response, reverse("orders-api"))

    def test_list_search(self):
        response = self.client.get(reverse("orders:list"), {"q": "missing"})
        self.assertNotContains(response, "Dragon")

    def test_api_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse("orders-api")).status_code, 403)

    def test_api_lists_only_owned_orders(self):
        response = self.client.get(reverse("orders-api"), HTTP_ACCEPT="application/json")
        orders = response.json()["results"]
        self.assertEqual([order["id"] for order in orders], [self.order.pk])
        self.assertNotIn("customer_notes", orders[0])
        self.assertNotIn("model_file", orders[0])

    def test_other_order_is_hidden(self):
        for route in ("detail", "update", "delete", "submit"):
            with self.subTest(route=route):
                self.assertEqual(
                    self.client.get(reverse(f"orders:{route}", args=[self.other_order.pk])).status_code,
                    404,
                )

    def test_other_order_download_is_hidden(self):
        url = reverse("orders:download", args=[self.other_order.pk, "model"])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_creates_draft_for_current_user(self):
        response = self.client.post(reverse("orders:create"), {
            "title": "Golem", "service_type": ServiceType.PAINT_ONLY, "quantity": 2,
            "customer": self.other.pk, "status": OrderStatus.COMPLETED,
        })
        order = Order.objects.get(title="Golem")
        self.assertEqual(order.customer, self.customer)
        self.assertEqual(order.status, OrderStatus.DRAFT)
        self.assertRedirects(response, reverse("orders:detail", args=[order.pk]))

    def test_update_does_not_accept_posted_status(self):
        response = self.client.post(reverse("orders:update", args=[self.order.pk]), {
            "title": "New title", "service_type": ServiceType.PAINT_ONLY, "quantity": 2,
            "status": OrderStatus.COMPLETED,
        })
        self.assertRedirects(response, reverse("orders:detail", args=[self.order.pk]))
        self.order.refresh_from_db()
        self.assertEqual(self.order.title, "New title")
        self.assertEqual(self.order.status, OrderStatus.DRAFT)

    def test_delete_requires_confirmation(self):
        url = reverse("orders:delete", args=[self.order.pk])
        self.assertContains(self.client.get(url), "delete")
        self.assertEqual(self.client.post(url).status_code, 200)
        self.assertTrue(Order.objects.filter(pk=self.order.pk).exists())
        self.assertRedirects(self.client.post(url, {"confirm": True}), reverse("orders:list"))
        self.assertFalse(Order.objects.filter(pk=self.order.pk).exists())

    def test_paint_only_rejects_print_height(self):
        self.order.target_height_mm = 50
        with self.assertRaises(ValidationError) as error:
            self.order.clean()
        self.assertIn("target_height_mm", error.exception.message_dict)

    def test_submission_requires_reference(self):
        with self.assertRaises(ValidationError):
            submit_order(order_id=self.order.pk, customer=self.customer)
        self.assertFalse(Notification.objects.exists())

    def test_submission_delivers_notification_in_worker(self):
        image = BytesIO()
        Image.new("RGB", (4, 4), "red").save(image, format="PNG")
        upload = SimpleUploadedFile("reference.png", image.getvalue(), content_type="image/png")
        media = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=media))
        update_url = reverse("orders:update", args=[self.order.pk])
        response = self.client.post(update_url, {
            "title": self.order.title, "service_type": ServiceType.PAINT_ONLY, "quantity": 1,
            "reference_image": upload,
        })
        self.assertRedirects(response, reverse("orders:detail", args=[self.order.pk]))
        self.assertRedirects(
            self.client.post(reverse("orders:submit", args=[self.order.pk]), {"confirm": True}),
            reverse("orders:detail", args=[self.order.pk]),
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.SUBMITTED)
        inbox = reverse("inbox")
        self.assertNotContains(self.client.get(inbox), "submitted to the studio")
        self.assertEqual(deliver_pending_notifications(), 1)
        self.assertContains(self.client.get(inbox), "submitted to the studio")
        self.assertEqual(deliver_pending_notifications(), 0)
        self.assertEqual(Notification.objects.count(), 1)

    def test_studio_queue_respects_roles_and_hides_drafts(self):
        url = reverse("orders:studio_queue")
        self.assertEqual(self.client.get(url).status_code, 403)
        self.client.force_login(self.studio)
        self.assertNotContains(self.client.get(url), "Dragon")
        Order.objects.filter(pk=self.order.pk).update(status=OrderStatus.SUBMITTED)
        self.assertContains(self.client.get(url), "Dragon")
