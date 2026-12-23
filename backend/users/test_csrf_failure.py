"""An old page's refused form leads back to login (or the page), never Django's 403 page."""
from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse


class CsrfFailureTests(TestCase):
    def test_stale_logout_goes_to_login(self):
        User.objects.create_user("stale", password="pw")
        client = Client(enforce_csrf_checks=True)
        client.login(username="stale", password="pw")
        response = client.post(reverse("users:logout"), {"csrfmiddlewaretoken": "old-token"})
        self.assertRedirects(response, reverse("users:login"), fetch_redirect_response=False)
        self.assertNotIn("_auth_user_id", client.session)

    def test_stale_login_goes_back_to_login(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse("users:login"), {"username": "x", "password": "y", "csrfmiddlewaretoken": "old"})
        self.assertRedirects(response, reverse("users:login"), fetch_redirect_response=False)

    def test_inactivity_logout_says_why(self):
        User.objects.create_user("idle", password="pw")
        self.client.login(username="idle", password="pw")
        page = self.client.get(reverse("users:logout") + "?timeout=1", follow=True)
        self.assertContains(page, "without activity")
