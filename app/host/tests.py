import io
import json
import re
import tempfile
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import pyotp
from cryptography.fernet import Fernet
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .models import Audit, Invite, Media, Member, StoragePolicy, UploadKey
from .security import digest, new_secret

User = get_user_model()
PASSWORD = "Example only: sunrise words 483"
FERNET = Fernet.generate_key()


@override_settings(TOTP_KEY=FERNET)
class WorkflowTests(TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = override_settings(MEDIA_VAULT=Path(temp.name))
        env.enable()
        self.addCleanup(env.disable)
        self.alice = self.make_member("alice@example.test")
        self.bob = self.make_member("bob@example.test")
        self.owner = self.make_member("owner@example.test", staff=True)
        self.site = Client()
        self.sign_in(self.site, self.alice)

    def make_member(self, email, staff=False):
        user = User.objects.create_user(email, email, PASSWORD, is_staff=staff)
        return Member.objects.create(user=user, verified_on=timezone.now())

    def sign_in(self, client, user, **kwargs):
        return client.post("/login/", {"email": user.user.email, "password": PASSWORD, **kwargs})

    def png(self):
        out = io.BytesIO()
        Image.new("RGB", (20, 20), "#123456").save(out, "PNG")
        return SimpleUploadedFile("shot.png", out.getvalue(), content_type="image/png")

    def issue(self, site):
        data = json.loads(site.post("/keys/create/", {"label": "PC"}).content)
        self.assertEqual(data["Version"], "22.5.0")
        self.assertEqual(data["URL"], "{json:url}")
        self.assertNotEqual(
            UploadKey.objects.first().digest, data["Headers"]["Authorization"].split()[1]
        )
        return data["Headers"]["Authorization"]

    def upload(self, token, file=None):
        return Client(enforce_csrf_checks=True).post(
            "/api/upload/", {"file": file or self.png()}, HTTP_AUTHORIZATION=token
        )

    def test_invite_verification_is_single_use_and_password_is_salted(self):
        email = "new@example.test"
        code = new_secret()
        Invite.objects.create(
            digest=digest("invite", code),
            email=email,
            expires_at=timezone.now() + timedelta(hours=48),
        )
        anon = Client()
        payload = {"email": email, "code": code, "password": PASSWORD, "username": "new_member"}
        self.assertEqual(
            anon.post("/signup/", {**payload, "email": "wrong@example.test"}).status_code, 400
        )
        self.assertEqual(anon.post("/signup/", payload).status_code, 200)
        created = User.objects.get(email=email)
        self.assertTrue(created.password.startswith("argon2$"))
        self.assertNotEqual(created.password, self.alice.user.password)
        self.assertEqual(anon.post("/signup/", payload).status_code, 400)
        data = {"email": email, "password": PASSWORD}
        self.assertEqual(anon.post("/login/", data).status_code, 400)
        verification = urlsplit(re.search(r"http\S+", mail.outbox[-1].body).group()).path
        self.assertEqual(anon.get(verification).status_code, 200)
        self.assertEqual(anon.post("/login/", data).status_code, 400)
        self.assertRedirects(anon.post(verification), "/login/")
        self.assertEqual(anon.post(verification).status_code, 404)
        self.assertRedirects(anon.post("/login/", data), "/media/")
        self.assertEqual(Member.objects.get(user=created).cap_bytes, 1_000_000_000)
        self.assertRedirects(
            Client().post("/login/", {"email": "NEW_MEMBER", "password": PASSWORD}), "/media/"
        )
        self.assertContains(anon.get("/media/"), "1 GB")

    def test_private_link_explicit_public_share_unshare_and_revocation(self):
        token = self.issue(self.site)
        res = self.upload(token)
        self.assertEqual(res.status_code, 201)
        path = urlsplit(res.json()["url"]).path
        private_id = path.split("/")[-2]
        bob = Client()
        self.sign_in(bob, self.bob)
        self.assertEqual(Client().get(path).status_code, 302)
        self.assertEqual(bob.get(path).status_code, 404)
        self.assertEqual(bob.get(path + "file/").status_code, 404)
        self.assertEqual(bob.post(path + "share/").status_code, 404)
        self.assertEqual(self.site.get(path + "file/").status_code, 200)
        self.assertIsNone(Media.objects.get(private_id=private_id).share_id)
        self.assertEqual(self.site.post(path + "share/").status_code, 302)
        sid = Media.objects.get(private_id=private_id).share_id
        public = "/s/" + sid + "/"
        self.assertContains(Client().get(public), "og:image")
        self.assertEqual(Client().get(public + "file/").status_code, 200)
        self.site.post(path + "unshare/")
        self.assertEqual(Client().get(public + "file/").status_code, 404)
        self.assertEqual(Client().get(public).status_code, 404)
        self.site.post(path + "share/")
        self.assertNotEqual(Media.objects.get(private_id=private_id).share_id, sid)
        self.assertEqual(self.site.post(path + "delete/").status_code, 400)
        self.site.post(path + "delete/", {"confirm": "delete"})
        self.assertEqual(self.site.get(path + "file/").status_code, 404)
        self.site.post(f"/keys/{UploadKey.objects.get().pk}/revoke/")
        self.assertEqual(self.upload(token).status_code, 401)

    def test_limits_and_no_browser_cookie_upload(self):
        key = self.issue(self.site)
        self.assertEqual(self.site.post("/api/upload/", {"file": self.png()}).status_code, 401)
        self.assertEqual(
            self.upload(key, SimpleUploadedFile("bad.png", b"not an image")).status_code, 422
        )
        with patch("host.upload_views.MAX_FILE", 32):
            self.assertEqual(self.upload(key).status_code, 422)
        with patch("host.upload_views.TOTAL_CAP", 100):
            StoragePolicy.objects.create(legacy_bytes=95)
            self.assertEqual(self.upload(key).status_code, 507)
        self.alice.cap_bytes = 1
        self.alice.save()
        self.assertEqual(self.upload(key).status_code, 507)

    def test_admin_requires_mfa_and_logs_inspections(self):
        secret = pyotp.random_base32()
        self.owner.encrypted_totp = Fernet(FERNET).encrypt(secret.encode())
        self.owner.save()
        code = pyotp.TOTP(secret).now()
        admin = Client()
        self.assertEqual(self.sign_in(admin, self.owner).status_code, 400)
        self.assertRedirects(self.sign_in(admin, self.owner, otp=code), "/admin/")
        self.assertEqual(self.sign_in(Client(), self.owner, otp=code).status_code, 400)
        self.assertEqual(self.site.get("/admin/").status_code, 404)
        self.upload(self.issue(self.site))
        media = Media.objects.get()
        endpoint = f"/admin/media/{media.pk}/inspect/"
        self.assertEqual(self.site.post(endpoint, {"reason": "not an owner"}).status_code, 404)
        self.assertEqual(admin.get(endpoint).status_code, 405)
        self.assertEqual(admin.post(endpoint, {"reason": "x"}).status_code, 400)
        preview = admin.post(endpoint, {"reason": "Moderation review"})
        self.addCleanup(preview.close)
        self.assertEqual(preview.status_code, 200)
        self.assertTrue(
            Audit.objects.filter(actor=self.owner.user, event="owner previewed media").exists()
        )

    def test_csrf_and_suspension(self):
        browser = Client(enforce_csrf_checks=True)
        self.sign_in(browser, self.alice)
        self.assertEqual(browser.post("/keys/create/").status_code, 403)
        token = self.issue(self.site)
        secret = pyotp.random_base32()
        self.owner.encrypted_totp = Fernet(FERNET).encrypt(secret.encode())
        self.owner.save()
        admin = Client()
        self.sign_in(admin, self.owner, otp=pyotp.TOTP(secret).now())
        url = f"/admin/member/{self.alice.pk}/"
        admin.post(url, {"action": "suspend"})
        self.assertEqual(self.upload(token).status_code, 401)
        admin.post(url, {"action": "restore"})
        self.assertEqual(self.site.get("/media/").status_code, 302)
        self.assertEqual(self.upload(token).status_code, 401)

    def test_member_slots_and_owner_quota(self):
        from .security import MEMBER_CAP, MEMBER_POOL_CAP, OWNER_CAP, TOTAL_CAP

        self.assertEqual(
            (MEMBER_CAP, OWNER_CAP, MEMBER_POOL_CAP, TOTAL_CAP),
            (10**9, 2 * 10**9, 15 * 10**9, 17 * 10**9),
        )
        self.owner.cap_bytes = OWNER_CAP
        self.owner.encrypted_totp = Fernet(FERNET).encrypt(
            (secret := pyotp.random_base32()).encode()
        )
        self.owner.save()
        admin = Client()
        self.assertRedirects(
            self.sign_in(admin, self.owner, otp=pyotp.TOTP(secret).now()), "/admin/"
        )
        dashboard = admin.get("/admin/")
        self.assertContains(dashboard, "15 GB")
        self.assertContains(dashboard, "2 GB")
        self.assertContains(dashboard, "15 members")
        self.assertEqual(
            admin.post(
                f"/admin/member/{self.alice.pk}/", {"action": "set_cap", "cap": "1001"}
            ).status_code,
            400,
        )
        invite = admin.post("/admin/invites/create/", {"email": "invitee@example.test"})
        self.assertContains(invite, "/signup/?code=")
        for i in range(12):
            self.make_member(f"slot{i}@example.test")
        self.assertEqual(
            admin.post("/admin/invites/create/", {"email": "other@example.test"}).status_code, 409
        )
        # The last reserved invitation can be redeemed, but another valid invite cannot exceed 15.
        for name in ("final", "excess"):
            code = new_secret()
            email = f"{name}@example.test"
            Invite.objects.create(
                digest=digest("invite", code),
                email=email,
                expires_at=timezone.now() + timedelta(hours=1),
            )
            res = Client().post(
                "/signup/", {"email": email, "code": code, "username": name, "password": PASSWORD}
            )
            if name == "final":
                self.assertEqual(res.status_code, 200)
            else:
                self.assertEqual(res.status_code, 400)
        self.assertEqual(Member.objects.filter(user__is_staff=False).count(), 15)
        # Separate pools are enforced by the real upload endpoint.
        token = self.issue(self.site)
        with patch("host.upload_views.MEMBER_POOL_CAP", 1):
            self.assertEqual(self.upload(token).status_code, 507)
        owner_token = self.issue(admin)
        StoragePolicy.objects.create(legacy_bytes=OWNER_CAP - 1)
        self.assertEqual(self.upload(owner_token).status_code, 507)
        self.assertEqual(self.upload(token).status_code, 201)

    def test_username_invite_only_and_password_reset(self):
        email = "newuser@example.test"
        code = new_secret()
        data = {"email": email, "username": "chosen_name", "password": PASSWORD, "code": code}
        self.assertEqual(Client().post("/signup/", data).status_code, 400)
        self.alice.handle = "chosen_name"
        self.alice.save()
        Invite.objects.create(
            digest=digest("invite", code),
            email=email,
            expires_at=timezone.now() + timedelta(hours=1),
        )
        self.assertContains(Client().get("/signup/?code=" + code), code)
        self.assertEqual(Client().post("/signup/", data).status_code, 400)
        self.assertFalse(User.objects.filter(email=email).exists())
        # Reset using registered email; no live mail is sent in tests.
        anon = Client()
        self.assertRedirects(anon.post("/reset/", {"email": self.alice.user.email}), "/reset/sent/")
        self.assertEqual(mail.outbox[-1].from_email, "no-reply@evanescent.cool")
        self.assertEqual(mail.outbox[-1].to, [self.alice.user.email])
        link = urlsplit(re.search(r"http\S+", mail.outbox[-1].body).group()).path
        response = anon.get(link)
        self.assertEqual(response.status_code, 302)
        password = "Another example password 849!"
        self.assertRedirects(
            anon.post(response.url, {"new_password1": password, "new_password2": password}),
            "/reset/complete/",
        )
        self.assertEqual(
            Client().post("/login/", {"email": "chosen_name", "password": PASSWORD}).status_code,
            400,
        )
        self.assertRedirects(
            Client().post("/login/", {"email": "chosen_name", "password": password}), "/media/"
        )
        self.assertContains(Client().get(link), "invalid")

    # Ensure authenticated, not merely public, pages use the genuine registry.
    def test_member_and_owner_components_and_security_headers(self):
        gallery = self.site.get("/media/")
        for slot in ("card", "card-header", "card-title", "badge", "button", "input", "label"):
            self.assertContains(gallery, f'data-slot="{slot}"')
        self.assertContains(gallery, "<progress")
        self.assertContains(gallery, 'name="csrfmiddlewaretoken"')
        self.assertNotContains(gallery, "<script")
        self.assertIn("default-src 'none'", gallery.headers["Content-Security-Policy"])
        self.assertIn("style-src 'self'", gallery.headers["Content-Security-Policy"])
        self.assertEqual(gallery.headers["Cache-Control"], "no-store")
        secret = pyotp.random_base32()
        self.owner.encrypted_totp = Fernet(FERNET).encrypt(secret.encode())
        self.owner.save()
        admin = Client()
        self.assertRedirects(
            self.sign_in(admin, self.owner, otp=pyotp.TOTP(secret).now()), "/admin/"
        )
        dashboard = admin.get("/admin/")
        for slot in ("card", "card-header", "card-title", "badge", "button", "input", "label"):
            self.assertContains(dashboard, f'data-slot="{slot}"')
        self.assertContains(dashboard, "<progress", count=3)
        self.assertNotContains(dashboard, "<script")
        self.assertEqual(self.site.get("/admin/").status_code, 404)

        # Midone provides controls and route navigation, not the shadcn card shell.
        for response in (gallery, dashboard):
            self.assertContains(response, 'data-midone="tabs"')
            self.assertContains(response, 'data-midone="button"')
            self.assertContains(response, 'data-slot="card"')
            self.assertNotContains(response, 'data-midone="box"')
            self.assertContains(response, 'aria-current="page"', count=1)
        self.assertNotContains(gallery, 'href="/admin/"')
        inventory = admin.get(f"/admin/member/{self.alice.pk}/media/")
        self.assertContains(inventory, 'aria-current="page"', count=1)
        self.assertContains(inventory, 'href="/admin/" aria-current="page"')
        for url in ("/login/", "/signup/", "/reset/"):
            form = Client().get(url)
            self.assertContains(form, "midone-panels.css")
            self.assertContains(form, 'data-midone="input"')
            self.assertContains(form, 'data-midone="button"')

    def test_gallery_with_upload_retains_native_delete_confirmation_and_sharing(self):
        self.upload(self.issue(self.site))
        response = self.site.get("/media/")
        self.assertContains(response, 'data-slot="card-content"')
        self.assertContains(response, 'data-slot="badge"')
        self.assertContains(response, 'data-variant="destructive"')
        self.assertContains(response, 'name="confirm"')
        self.assertContains(response, 'data-midone="checkbox"')
        self.assertContains(response, 'type="checkbox" name="confirm" value="delete" required')
        self.assertContains(response, 'data-midone="progress"')
        self.assertContains(response, "<details>")
        self.assertNotContains(response, "<script")


    def test_owner_audit_pagination_is_complete_and_stable(self):
        from django.urls import reverse

        owner = Client()
        owner.force_login(self.owner.user)
        session = owner.session
        session.update({"member_version": self.owner.session_version, "owner_mfa": True})
        session.save()
        self.assertEqual(owner.get(reverse("owner")).context["audit"].paginator.count, 0)
        now = timezone.now()
        rows = Audit.objects.bulk_create([
            Audit(actor=self.owner.user, event="test event", subject=f"subject-{index}", created_at=now)
            for index in range(35)
        ])
        expected = [row.pk for row in reversed(rows)]
        actual = []
        for number in range(1, 5):
            page = owner.get(reverse("owner"), {"audit_page": number})
            self.assertEqual(page.status_code, 200)
            self.assertContains(page, 'data-midone="pagination"')
            self.assertContains(page, 'id="audit-activity"')
            self.assertEqual(page.context["audit"].number, number)
            self.assertLessEqual(len(page.context["audit"]), 10)
            actual.extend(row.pk for row in page.context["audit"])
        self.assertEqual(actual, expected)
        first = owner.get(reverse("owner"), {"audit_page": "wrong"})
        self.assertEqual(first.context["audit"].number, 1)
        self.assertContains(first, "?audit_page=2#audit-activity")
        last = owner.get(reverse("owner"), {"audit_page": 99999})
        self.assertEqual(last.context["audit"].number, 4)
        self.assertContains(last, 'aria-disabled="true"')
        self.assertEqual(Audit.objects.count(), 35)
        self.assertEqual(self.site.get(reverse("owner"), {"audit_page": 2}).status_code, 404)
        self.assertRedirects(Client().get(reverse("owner"), {"audit_page": 2}), "/login/")


class RegistryUITests(TestCase):
    def test_anonymous_forms_render_registry_slots(self):
        client = Client()
        for path in ("/login/", "/signup/", "/reset/"):
            response = client.get(path)
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, 'data-slot="button"')
            self.assertContains(response, 'data-slot="input"')
            self.assertContains(response, 'data-slot="card"')
            self.assertContains(response, 'data-slot="label"')
            self.assertContains(response, "shadcn.css")
            if path != "/login/":
                self.assertNotContains(response, "<script")
