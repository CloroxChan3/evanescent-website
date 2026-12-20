import re

from django.test import TestCase
from django.urls import reverse

from .security import PAGE_CSP


class LoginProgressTests(TestCase):
    def nonce(self, response):
        self.assertIn("no-store", response.headers["Cache-Control"])
        csp = response.headers["Content-Security-Policy"]
        match = re.fullmatch(re.escape(PAGE_CSP) + r"; script-src 'nonce-([\w-]+)'", csp)
        self.assertIsNotNone(match)
        nonce = match[1]
        self.assertContains(response, f'<script nonce="{nonce}">', status_code=response.status_code)
        return nonce

    def test_login_preserves_native_form_and_rotates_script_nonce(self):
        first = self.client.get(reverse("login"))
        self.assertContains(first, 'method="post" data-login-form')
        self.assertContains(first, 'name="csrfmiddlewaretoken"')
        self.assertContains(first, 'role="status"')
        self.assertNotEqual(self.nonce(first), self.nonce(self.client.get(reverse("login"))))

    def test_login_error_keeps_the_same_fallback_and_fresh_progress(self):
        response = self.client.post(
            reverse("login"), {"email": "unknown@example.test", "password": "incorrect-password"}
        )
        self.assertContains(response, "Could not sign in.", status_code=400)
        self.nonce(response)

    def test_signup_does_not_gain_script_permission(self):
        response = self.client.get(reverse("signup"))
        self.assertEqual(response.headers["Content-Security-Policy"], PAGE_CSP)
        self.assertNotContains(response, "data-login-form")
