"""Keep the public blog host separate from all private Media endpoints."""

from django.conf import settings


class BlogHostMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Use a separate URL table so private routes are absent, not merely hidden.
        if request.get_host().split(":", 1)[0].lower() == settings.BLOG_HOST:
            request.urlconf = "host.blog_urls"
        return self.get_response(request)
