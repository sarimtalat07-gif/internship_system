"""Settings for PythonAnywhere free Beginner hosting (SQLite, no credit card)."""
import os

from .settings_local import *  # noqa: F401, F403

DEBUG = os.environ.get('DJANGO_DEBUG', 'False') == 'True'

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get('ALLOWED_HOSTS', '.pythonanywhere.com,127.0.0.1,localhost').split(',')
    if h.strip()
]

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get('CSRF_TRUSTED_ORIGINS', 'https://*.pythonanywhere.com').split(',')
    if o.strip()
]

STATIC_ROOT = BASE_DIR / 'staticfiles'  # noqa: F405

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
