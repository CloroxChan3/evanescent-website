import os
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
PROD = os.getenv("SHAREX_ENV") == "production"
ORIGIN = os.environ.get("SHAREX_ORIGIN", "http://127.0.0.1:8000")
STATE = Path(os.environ.get("SHAREX_STATE", BASE / ".local-state")).resolve()
STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
MEDIA_VAULT = STATE / "vault"
MEDIA_VAULT.mkdir(mode=0o700, exist_ok=True)
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"] if PROD else "local-dev-only-do-not-deploy"
TOKEN_KEY = os.environ["SHAREX_TOKEN_KEY"] if PROD else "local-token-key-do-not-deploy"
TOTP_KEY = os.environ["SHAREX_TOTP_KEY"] if PROD else None
DEBUG = False
BLOG_HOST = "blog.evanescent.cool"
BLOG_ORIGIN = "https://" + BLOG_HOST
ALLOWED_HOSTS = ["img.evanescent.cool", BLOG_HOST] if PROD else ["localhost", "127.0.0.1", "testserver", BLOG_HOST]
if PROD and ORIGIN != "https://img.evanescent.cool":
    raise RuntimeError("SHAREX_ORIGIN must exactly match the public HTTPS host")
ROOT_URLCONF = "host.urls"
WSGI_APPLICATION = "host.wsgi.application"
INSTALLED_APPS = [
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "host",
    "moderation",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "host.security.HeadersMiddleware",
    "host.blog_routing.BlogHostMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "host.appeal_public.navigation",
            ]
        },
    }
]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": STATE / "app.sqlite3",
        "OPTIONS": {"timeout": 20, "transaction_mode": "IMMEDIATE"},
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 12},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]
PASSWORD_RESET_TIMEOUT = 3600
PASSWORD_HASHERS = ["django.contrib.auth.hashers.Argon2PasswordHasher"]
LOGIN_URL = "/login/"
SESSION_COOKIE_NAME = "__Host-evshare_session" if PROD else "evshare_session"
CSRF_COOKIE_NAME = "__Host-evshare_csrf" if PROD else "evshare_csrf"
SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = PROD
SESSION_COOKIE_HTTPONLY = CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 12 * 3600
SECURE_SSL_REDIRECT = PROD
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https") if PROD else None
SECURE_HSTS_SECONDS = 31536000 if PROD else 0
X_FRAME_OPTIONS = "DENY"
FILE_UPLOAD_MAX_MEMORY_SIZE = 256 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 128 * 1024
DATA_UPLOAD_MAX_NUMBER_FILES = 1
DATA_UPLOAD_MAX_NUMBER_FIELDS = 30
EMAIL_BACKEND = (
    "django.core.mail.backends.smtp.EmailBackend"
    if PROD
    else "django.core.mail.backends.locmem.EmailBackend"
)
EMAIL_HOST = os.environ.get("SHAREX_SMTP_HOST", "")
EMAIL_PORT = int(os.environ.get("SHAREX_SMTP_PORT", "587"))
EMAIL_HOST_USER = os.environ.get("SHAREX_SMTP_USER", "")
EMAIL_HOST_PASSWORD = os.environ.get("SHAREX_SMTP_PASSWORD", "")
EMAIL_USE_TLS = PROD
EMAIL_TIMEOUT = 10
DEFAULT_FROM_EMAIL = os.environ.get("SHAREX_FROM_EMAIL", "no-reply@evanescent.cool")
if PROD and not EMAIL_HOST:
    raise RuntimeError("Set verified SMTP configuration before production")
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE / "static"]
STATIC_ROOT = STATE / "static"
USE_TZ = True

PASSWORD_RESET_TIMEOUT = 1800

# Leave these unset to keep the Discord integration off.
DISCORD_GUILD_ID = os.getenv("EVANESCENT_DISCORD_GUILD_ID", "")
DISCORD_OWNER_ID = os.getenv("EVANESCENT_DISCORD_OWNER_ID", "")
DISCORD_MEMBER_KEY = os.getenv("EVANESCENT_DISCORD_MEMBER_KEY", "")
DISCORD_OWNER_KEY = os.getenv("EVANESCENT_DISCORD_OWNER_KEY", "")
DISCORD_PUBLISHER_KEY = os.getenv("EVANESCENT_DISCORD_PUBLISHER_KEY", "")

DISCORD_CONFIG_KEY = os.getenv("EVANESCENT_DISCORD_CONFIG_KEY", "")

DISCORD_APPEAL_KEY = os.getenv("EVANESCENT_DISCORD_APPEAL_KEY", "")
APPEAL_OAUTH_CLIENT_ID = os.getenv("EVANESCENT_APPEAL_OAUTH_CLIENT_ID", "")
APPEAL_OAUTH_CLIENT_SECRET = os.getenv("EVANESCENT_APPEAL_OAUTH_CLIENT_SECRET", "")
DISCORD_MODERATION_KEY = os.getenv("EVANESCENT_DISCORD_MODERATION_KEY", "")
