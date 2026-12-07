#!/bin/sh

# Exit immediately if a command exits with a non-zero status
set -e

echo "Running migrations..."
python manage.py migrate --noinput

if [ ! -d "/app/staticfiles" ]; then
  echo "Collecting static files..."
  python manage.py collectstatic --noinput
fi

PORT="${PORT:-8000}"
echo "Starting Daphne ASGI server on 0.0.0.0:${PORT}..."
exec daphne -b 0.0.0.0 -p "${PORT}" config.asgi:application
