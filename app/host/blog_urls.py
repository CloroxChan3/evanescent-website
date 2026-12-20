from django.urls import path

from . import blog_views

urlpatterns = [
    path("robots.txt", blog_views.robots),
    path("sitemap.xml", blog_views.sitemap),
    path("", blog_views.index, name="blog_index"),
    path("posts/<slug:slug>/", blog_views.article, name="blog_article"),
]
