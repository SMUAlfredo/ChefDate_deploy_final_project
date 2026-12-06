"""Production settings for the hosted ChefDate demo."""

import os
from urllib.parse import urlsplit

from django.core.exceptions import ImproperlyConfigured

from .settings_base import *


def required(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"{name} is required in production.")
    return value


SECRET_KEY = required("DJANGO_SECRET_KEY")
required("DATABASE_URL")

# Reuse the PostgreSQL parser and certificate verification used in development.
from .settings import DATABASES

DEBUG = False
ALLOWED_HOSTS = [required("RENDER_EXTERNAL_HOSTNAME")]

frontend_origin = required("CHEFDATE_FRONTEND_ORIGIN")
parsed_origin = urlsplit(frontend_origin)
if (
    parsed_origin.scheme != "https"
    or not parsed_origin.hostname
    or "*" in parsed_origin.netloc
    or parsed_origin.username is not None
    or frontend_origin != f"https://{parsed_origin.netloc}"
):
    raise ImproperlyConfigured("CHEFDATE_FRONTEND_ORIGIN must be an exact HTTPS origin.")
CSRF_TRUSTED_ORIGINS = [frontend_origin]

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_REFERRER_POLICY = "same-origin"
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
MIDDLEWARE = [
    *MIDDLEWARE[:1],
    "config.production_headers.content_security_policy",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    *MIDDLEWARE[1:],
]
