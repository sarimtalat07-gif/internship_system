"""Local SQLite development settings (no Oracle 19c+ server required).

Usage:
    python manage.py migrate --run-syncdb --settings=internship_system.settings_local
    python manage.py seed_demo --settings=internship_system.settings_local
    python manage.py runserver --settings=internship_system.settings_local
"""
from .settings import *  # noqa: F401, F403

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',  # noqa: F405
    }
}

# Historical migrations 0005/0006 contain Oracle-specific raw SQL;
# build portal tables directly from models with `migrate --run-syncdb`.
MIGRATION_MODULES = {'portal': None}
