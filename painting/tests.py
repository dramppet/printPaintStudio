from django.test import TestCase

# Create your tests here.
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from .models import Paint, PaintScheme


class InventoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model()
        cls.owner = user.objects.create_user("artist", "artist@example.com")
        cls.other = user.objects.create_user("other", "other@example.com")
        studio = Group.objects.get(name="StudioStaff")
        studio.user_set.add(cls.owner, cls.other)
        cls.paint = Paint.objects.create(
            name="Crimson", brand="Studio", paint_type="ACRYLIC", finish="MATTE",
            hex_color="#AA0000", created_by=cls.owner,
        )

    def setUp(self):
        self.client.force_login(self.owner)

    def test_paint_crud(self):
        self.assertContains(self.client.get(reverse("painting:paints_list")), "Crimson")
        data = {
            "name": "Ochre", "brand": "Studio", "paint_type": "ACRYLIC",
            "finish": "MATTE", "hex_color": "#AA7700", "is_available": True,
        }
        listing = reverse("painting:paints_list")
        self.assertRedirects(self.client.post(reverse("painting:paints_create"), data), listing)
        paint = Paint.objects.get(name="Ochre", created_by=self.owner)
        self.assertContains(
            self.client.get(reverse("painting:paints_detail", args=[paint.pk])), "#AA7700"
        )
        data["name"] = "Gold Ochre"
        self.assertRedirects(
            self.client.post(reverse("painting:paints_update", args=[paint.pk]), data), listing
        )
        self.assertRedirects(
            self.client.post(reverse("painting:paints_delete", args=[paint.pk]), {"confirm": True}),
            listing,
        )
        self.assertFalse(Paint.objects.filter(pk=paint.pk).exists())

    def test_scheme_crud(self):
        listing = reverse("painting:schemes_list")
        data = {"name": "Dragon colors", "paints": [self.paint.pk], "is_public": True}
        self.assertRedirects(self.client.post(reverse("painting:schemes_create"), data), listing)
        scheme = PaintScheme.objects.get(created_by=self.owner)
        self.assertContains(
            self.client.get(reverse("painting:schemes_detail", args=[scheme.pk])), "Crimson"
        )
        data["description"] = "Bright red palette"
        self.assertRedirects(
            self.client.post(reverse("painting:schemes_update", args=[scheme.pk]), data), listing
        )
        self.assertRedirects(
            self.client.post(reverse("painting:schemes_delete", args=[scheme.pk]), {"confirm": True}),
            listing,
        )
        self.assertFalse(PaintScheme.objects.filter(pk=scheme.pk).exists())

    def test_other_staff_cannot_edit_or_use_owned_paint(self):
        self.client.force_login(self.other)
        self.assertEqual(
            self.client.get(reverse("painting:paints_update", args=[self.paint.pk])).status_code, 404
        )
        response = self.client.post(reverse("painting:schemes_create"), {
            "name": "Other user's scheme", "paints": [self.paint.pk],
        })
        self.assertContains(response, "Select a valid choice")
        self.assertFalse(PaintScheme.objects.exists())

    def test_scheme_update_rejects_another_staff_members_paint(self):
        own_paint = Paint.objects.create(
            name="Blue", brand="Studio", paint_type="ACRYLIC", finish="MATTE",
            hex_color="#0000AA", created_by=self.other,
        )
        scheme = PaintScheme.objects.create(name="Blue palette", created_by=self.other)
        scheme.paints.add(own_paint)
        self.client.force_login(self.other)

        response = self.client.post(reverse("painting:schemes_update", args=[scheme.pk]), {
            "name": scheme.name, "paints": [self.paint.pk],
        })

        self.assertContains(response, "Select a valid choice")
        self.assertEqual(list(scheme.paints.all()), [own_paint])
