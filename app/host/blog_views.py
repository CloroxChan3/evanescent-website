"""Public blog readers and the existing Media owner's private editor."""

from django.conf import settings
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.text import slugify
from django.views.decorators.http import require_GET, require_http_methods

from .access import protect
from .blog_forms import BlogPostForm
from .discord_bridge import cancel_announcement, queue_announcement
from .models import BlogPost
from .owner_views import audit


def published_posts():
    return BlogPost.objects.filter(published_at__lte=timezone.now()).order_by(
        "-published_at", "-pk"
    )


def public_response(request, template, context):
    context["owner_url"] = settings.ORIGIN + "/admin/blog/"
    context["blog_origin"] = settings.BLOG_ORIGIN
    context["canonical"] = settings.BLOG_ORIGIN + request.path
    if template == "blog/index.html" and context["posts"].number > 1:
        context["canonical"] += f"?page={context['posts'].number}"
    response = render(request, template, context)
    response["X-Robots-Tag"] = (
        "noindex, follow" if context.get("query") or context.get("category") else "index, follow"
    )
    response["Cache-Control"] = "no-store"
    return response


@require_GET
def index(request):
    query = request.GET.get("q", "").strip()[:100]
    category = request.GET.get("category", "").strip()[:50]
    posts = published_posts()
    has_posts = posts.exists()
    categories = list(
        posts.exclude(category="")
        .order_by("category")
        .values_list("category", flat=True)
        .distinct()
    )
    if category:
        posts = posts.filter(category=category)
    if query:
        posts = posts.filter(
            Q(title__icontains=query) | Q(summary__icontains=query) | Q(body__icontains=query)
        )
    page = Paginator(posts, 12).get_page(request.GET.get("page"))
    return public_response(
        request,
        "blog/index.html",
        {
            "posts": page,
            "has_posts": has_posts,
            "categories": categories,
            "query": query,
            "category": category,
        },
    )


@require_GET
def robots(request):
    return HttpResponse(
        f"User-agent: *\nAllow: /\nSitemap: {settings.BLOG_ORIGIN}/sitemap.xml\n",
        content_type="text/plain",
    )


@require_GET
def sitemap(request):
    return render(
        request,
        "blog/sitemap.xml",
        {
            "origin": settings.BLOG_ORIGIN,
            "posts": published_posts().only("slug", "updated_at"),
        },
        content_type="application/xml",
    )


@require_GET
def article(request, slug):
    post = get_object_or_404(published_posts(), slug=slug)
    minutes = max(1, (len(post.body.split()) + 219) // 220)
    return public_response(request, "blog/article.html", {"post": post, "minutes": minutes})


@protect(owner=True)
@require_GET
def dashboard(request):
    posts = BlogPost.objects.order_by("-updated_at", "-pk")
    page = Paginator(posts, 25).get_page(request.GET.get("page"))
    return render(request, "blog/dashboard.html", {"posts": page, "blog_url": settings.BLOG_ORIGIN})


def available_slug(title):
    limit = 160
    base = slugify(title)[:limit] or "post"
    slug = base
    suffix = 2
    while BlogPost.objects.filter(slug=slug).exists():
        ending = f"-{suffix}"
        slug = base[: limit - len(ending)].rstrip("-") + ending
        suffix += 1
    return slug


@protect(owner=True)
@require_http_methods(["GET", "POST"])
def edit(request, pk=None):
    post = get_object_or_404(BlogPost, pk=pk) if pk is not None else None
    form = BlogPostForm(request.POST if request.method == "POST" else None, instance=post)
    if request.method == "POST":
        action = request.POST.get("action")
        if action not in {"save", "publish", "unpublish"}:
            return HttpResponseBadRequest("Unknown action.")
        if action == "unpublish":
            if post is None:
                return HttpResponseBadRequest("Only an existing post can be unpublished.")
            with transaction.atomic():
                post.published_at = None
                post.save(update_fields=["published_at", "updated_at"])
                cancel_announcement(post)
                audit(request, "blog unpublish", post.pk)
            return redirect("blog_dashboard")
        if form.is_valid():
            with transaction.atomic():
                saved = form.save(commit=False)
                if post is None:
                    saved.slug = available_slug(saved.title)
                first_publish = action == "publish" and saved.published_at is None
                if first_publish:
                    saved.published_at = timezone.now()
                saved.save()
                if first_publish:
                    queue_announcement(saved)
                audit(request, f"blog {action}", saved.pk)
            return redirect("blog_dashboard")
    return render(request, "blog/edit.html", {"form": form, "post": post})
