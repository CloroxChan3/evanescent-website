from django.contrib.auth import views as auth
from django.urls import include, path

from . import appeal_api, appeal_public, appeal_review
from . import blog_views as blog
from . import bot_dashboard as bot
from . import discord_bridge as discord
from . import preference_views as prefs
from . import views as v

urlpatterns = [
    path("appeal/", appeal_public.entry, name="appeal_public"),
    path("appeal/discord/", appeal_public.start, name="appeal_start"),
    path("appeal/callback/", appeal_public.callback, name="appeal_callback"),
    path("appeal/clear/", appeal_public.clear, name="appeal_clear"),
    path("admin/appeals/", appeal_review.inbox, name="appeal_inbox"),
    path("admin/appeals/<slug:reference>/", appeal_review.detail, name="appeal_review"),
    path("api/discord/v1/appeals/<slug:action>/", appeal_api.endpoint),
    path("", v.gallery),
    path("login/", v.login_view, name="login"),
    path("logout/", v.logout_view, name="logout"),
    path("signup/", v.signup, name="signup"),
    path("resend/", v.resend, name="resend"),
    path("verify/<str:token>/", v.verify_email, name="verify"),
    path(
        "reset/", v.limit("reset", 6, 900)(prefs.CooldownResetView.as_view()), name="password_reset"
    ),
    path("reset/sent/", auth.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path(
        "reset/<uidb64>/<token>/",
        v.limit("reset-confirm", 12, 900)(auth.PasswordResetConfirmView.as_view()),
        name="password_reset_confirm",
    ),
    path(
        "reset/complete/", auth.PasswordResetCompleteView.as_view(), name="password_reset_complete"
    ),
    path("settings/discord/", discord.web_settings, name="discord_settings"),
    path("api/discord/v1/member/<slug:action>/", discord.member_api),
    path("api/discord/v1/owner/<slug:action>/", discord.owner_api),
    path("api/discord/v1/publisher/<slug:action>/", discord.publisher_api),
    path("settings/", prefs.account_settings, name="account_settings"),
    path(
        "settings/email/verify/<str:token>/",
        prefs.confirm_email_change,
        name="confirm_email_change",
    ),
    path("media/", v.gallery, name="media"),
    path("media/<slug:private_id>/", v.private_item, name="private_item"),
    path("media/<slug:private_id>/file/", v.private_file, name="private_file"),
    path("media/<slug:private_id>/share/", v.share, name="share"),
    path("media/<slug:private_id>/unshare/", v.unshare, name="unshare"),
    path("media/<slug:private_id>/delete/", v.remove, name="remove"),
    path("keys/create/", v.issue_key, name="issue_key"),
    path("keys/<int:pk>/revoke/", v.revoke_key, name="revoke_key"),
    path("api/upload/", v.upload_api, name="upload_api"),
    path("s/<slug:share_id>/", v.shared_preview, name="shared_preview"),
    path("s/<slug:share_id>/file/", v.shared_file, name="shared_file"),
    path("admin/", v.owner, name="owner"),
    path("admin/bot/", bot.dashboard, name="bot_dashboard"),
    path("", include("moderation.urls")),
    path("api/discord/v1/config/", bot.config_api),
    path("admin/blog/", blog.dashboard, name="blog_dashboard"),
    path("admin/blog/new/", blog.edit, name="blog_new"),
    path("admin/blog/<int:pk>/edit/", blog.edit, name="blog_edit"),
    path("admin/invites/create/", v.create_invite, name="create_invite"),
    path("admin/invites/<int:pk>/revoke/", v.revoke_invite, name="revoke_invite"),
    path("admin/member/<int:pk>/", v.manage_member, name="manage_member"),
    path("admin/member/<int:pk>/media/", v.member_inventory, name="inventory"),
    path("admin/media/<int:pk>/inspect/", v.inspect_file, name="inspect_file"),
    path("admin/media/<int:pk>/delete/", v.admin_remove, name="admin_remove"),
]
