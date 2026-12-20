from django.urls import path

from . import api, views

urlpatterns = [
    path("admin/bot/cases/", views.dashboard, name="moderation_cases"),
    path("admin/bot/cases/<int:number>/unban/", views.request_unban, name="moderation_unban"),
    path("api/discord/v1/moderation/<slug:action>/", api.moderation_api),
]
