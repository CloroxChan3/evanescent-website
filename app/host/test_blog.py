from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.utils import timezone

from .models import BlogPost, Member


class BlogTests(TestCase):
    def member_client(self, staff=False, mfa=False, csrf=False):
        user = get_user_model().objects.create_user(
            username="owner" if staff else "member", is_staff=staff
        )
        member = Member.objects.create(user=user, handle=user.username, verified_on=timezone.now())
        client = Client(enforce_csrf_checks=csrf)
        client.force_login(user)
        session = client.session
        session["member_version"] = member.session_version
        if mfa:
            session["owner_mfa"] = True
        session.save()
        return client

    def public_get(self, path, **query):
        return self.client.get(path, query, HTTP_HOST=settings.BLOG_HOST)

    def test_public_host_isolation(self):
        self.assertContains(self.public_get("/"), "Evanescent Blog")
        for path in ("/login/", "/settings/", "/admin/blog/", "/admin/blog/new/"):
            with self.subTest(path=path):
                self.assertEqual(self.public_get(path).status_code, 404)
        self.assertEqual(self.client.get("/posts/missing/").status_code, 404)
        self.assertEqual(self.client.get("/", HTTP_HOST="example.test").status_code, 400)

    def test_drafts_future_posts_and_category_do_not_leak(self):
        now = timezone.now()
        visible = BlogPost.objects.create(
            title="Visible title",
            slug="visible",
            body="<script>unsafe text</script>",
            category="Public category",
            published_at=now,
        )
        for slug, schedule in (("draft", None), ("future", now + timedelta(days=1))):
            BlogPost.objects.create(
                title=slug,
                slug=slug,
                body="Hidden text",
                category="Hidden category",
                published_at=schedule,
            )
            self.assertEqual(self.public_get(f"/posts/{slug}/").status_code, 404)

        index = self.public_get("/")
        self.assertContains(index, "Visible title")
        self.assertNotContains(index, "Hidden category")
        self.assertNotContains(self.public_get("/", q="Hidden text"), "Visible title")
        self.assertContains(self.public_get("/", category="Public category"), "Visible title")
        detail = self.public_get(f"/posts/{visible.slug}/")
        self.assertContains(detail, "&lt;script&gt;unsafe text&lt;/script&gt;")
        self.assertNotContains(detail, "<script>unsafe text</script>")

    def test_discovery_assets_and_search_follow_publication(self):
        from xml.etree import ElementTree

        home = self.public_get("/")
        self.assertNotContains(home, 'id="search"')
        self.assertContains(home, f'rel="canonical" href="{settings.BLOG_ORIGIN}/"')
        self.assertContains(home, 'type="image/webp"')
        self.assertContains(self.public_get("/robots.txt"), f"{settings.BLOG_ORIGIN}/sitemap.xml")
        now = timezone.now()
        for slug, when in (("visible", now), ("draft", None), ("future", now + timedelta(days=1))):
            BlogPost.objects.create(title=slug, slug=slug, body=slug, published_at=when)
        site = ElementTree.fromstring(self.public_get("/sitemap.xml").content)
        locations = [node.text for node in site.findall("{*}url/{*}loc")]
        self.assertEqual(
            locations, [settings.BLOG_ORIGIN + "/", settings.BLOG_ORIGIN + "/posts/visible/"]
        )
        results = self.public_get("/", q="absent")
        self.assertContains(results, 'id="search"')
        self.assertEqual(results["X-Robots-Tag"], "noindex, follow")
        self.assertContains(
            self.public_get("/posts/visible/"), 'property="og:type" content="article"'
        )

    def test_private_editor_access(self):
        path = "/admin/blog/"
        self.assertRedirects(self.client.get(path), "/login/")
        owner_without_mfa = self.member_client(staff=True)
        self.assertRedirects(owner_without_mfa.get(path), "/login/")
        member = self.member_client()
        self.assertEqual(member.get(path).status_code, 404)
        self.assertEqual(member.post(path + "new/", {"action": "publish"}).status_code, 404)
        self.assertEqual(BlogPost.objects.count(), 0)

    def test_owner_csrf_publish_and_unpublish(self):
        owner = self.member_client(staff=True, mfa=True, csrf=True)
        self.assertEqual(owner.get("/admin/blog/").status_code, 200)
        create = "/admin/blog/new/"
        fields = {"title": "Owner notes", "body": "A test post", "action": "save"}
        self.assertEqual(owner.post(create, fields).status_code, 403)
        self.assertEqual(owner.get(create).status_code, 200)
        csrf = {"HTTP_X_CSRFTOKEN": owner.cookies[settings.CSRF_COOKIE_NAME].value}
        self.assertRedirects(owner.post(create, fields, **csrf), "/admin/blog/")
        post = BlogPost.objects.get()
        self.assertEqual(self.public_get(f"/posts/{post.slug}/").status_code, 404)
        edit = f"/admin/blog/{post.pk}/edit/"
        self.assertRedirects(
            owner.post(edit, fields | {"action": "publish"}, **csrf), "/admin/blog/"
        )
        self.assertContains(self.public_get(f"/posts/{post.slug}/"), "A test post")
        self.assertRedirects(owner.post(edit, {"action": "unpublish"}, **csrf), "/admin/blog/")
        self.assertEqual(self.public_get(f"/posts/{post.slug}/").status_code, 404)

    def test_colliding_long_titles_leave_space_for_suffix(self):
        from .blog_views import available_slug

        title = "a" * 160
        original = available_slug(title)
        BlogPost.objects.create(title=title, slug=original)
        second = available_slug(title)
        BlogPost.objects.create(title=title, slug=second)
        third = available_slug(title)

        self.assertEqual(len(original), 160)
        self.assertEqual(second, "a" * 158 + "-2")
        self.assertEqual(third, "a" * 158 + "-3")

    def test_public_blog_uses_midone_controls_and_shadcn_cards(self):
        BlogPost.objects.create(
            title="Test post", slug="test-post", body="A public post.",
            category="News", published_at=timezone.now(),
        )
        page = self.public_get("/")
        self.assertContains(page, "midone.css")
        self.assertContains(page, 'data-midone="button"')
        self.assertContains(page, 'data-midone="input"')
        self.assertContains(page, 'data-slot="card"')
        detail = self.public_get("/posts/test-post/")
        self.assertContains(detail, 'data-midone="button"')
        self.assertContains(detail, "All posts")
