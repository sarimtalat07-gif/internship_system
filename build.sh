#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --noinput --settings=internship_system.settings_render
python manage.py migrate --run-syncdb --settings=internship_system.settings_render
python manage.py seed_demo --settings=internship_system.settings_render

if [ -n "${DJANGO_SUPERUSER_PASSWORD:-}" ]; then
  python manage.py createsuperuser --noinput --settings=internship_system.settings_render || true
fi
