"""Persistent local SQLite settings for the ChefDate demo."""

from .settings_base import *

CHEFDATE_FRONTEND_ORIGIN = CHEFDATE_FRONTEND_ORIGIN or 'http://127.0.0.1:5173'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3-demo',
    },
}
