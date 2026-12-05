from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse


class AccountsTests(TestCase):
    def test_registration_assigns_customer_group(self):
        response = self.client.post(reverse("accounts:register"), {
            "username": "maker", "email": "maker@example.com",
            "password1": "T0p-Particular-Maker!", "password2": "T0p-Particular-Maker!",
        })
        self.assertRedirects(response, reverse("accounts:login"))
        user = get_user_model().objects.get(username="maker")
        self.assertTrue(user.groups.filter(name="Customers").exists())

    def test_groups_have_different_permissions(self):
        studio = Group.objects.get(name="StudioStaff")
        customers = Group.objects.get(name="Customers")
        self.assertTrue(studio.permissions.filter(codename="add_paint").exists())
        self.assertFalse(customers.permissions.filter(codename="add_paint").exists())

    def test_profile_keeps_username(self):
        user = get_user_model().objects.create_user("maker", "maker@example.com")
        self.client.force_login(user)
        url = reverse("accounts:profile")
        self.assertRedirects(self.client.post(url, {
            "username": "renamed", "email": "maker2@example.com",
        }), url)
        user.refresh_from_db()
        self.assertEqual(user.username, "maker")
        self.assertEqual(user.email, "maker2@example.com")

    def test_login_and_logout(self):
        get_user_model().objects.create_user(
            "maker", "maker@example.com", password="T0p-Particular-Maker!"
        )
        self.assertRedirects(self.client.post(reverse("accounts:login"), {
            "username": "maker", "password": "T0p-Particular-Maker!",
        }), reverse("orders:list"))
        self.assertRedirects(self.client.post(reverse("accounts:logout")), reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)
