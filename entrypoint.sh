#!/usr/bin/env bash
set -e

# --- Wait for the database ------------------------------------------------
if [ -n "$DB_HOST" ]; then
  echo "Waiting for database at $DB_HOST:${DB_PORT:-5432}..."
  until python -c "import socket,os,sys; s=socket.socket(); s.settimeout(2); sys.exit(0 if s.connect_ex((os.environ['DB_HOST'], int(os.environ.get('DB_PORT','5432')))) == 0 else 1)" 2>/dev/null; do
    echo "  ...not ready, retrying in 2s"
    sleep 2
  done
  echo "Database is up."
fi

# --- Database migrations ---------------------------------------------------
echo "Applying migrations..."
python manage.py migrate --noinput

# --- Static files ----------------------------------------------------------
# Re-collect so the mounted static volume always matches the current image.
echo "Collecting static files..."
python manage.py collectstatic --noinput --clear

# --- Optional admin bootstrap ---------------------------------------------
# Create a superuser from DJANGO_SUPERUSER_* env vars (idempotent).
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  echo "Ensuring superuser '$DJANGO_SUPERUSER_USERNAME' exists..."
  python manage.py createsuperuser --noinput 2>/dev/null \
    && echo "  superuser created." \
    || echo "  superuser already exists (skipped)."
fi

# --- Optional demo seed ----------------------------------------------------
if [ "${SEED_ON_START:-false}" = "true" ]; then
  echo "Seeding demo data..."
  python manage.py seed_demo --tickets 60 || true
fi

# --- Train AI (folds in live tickets on top of the image's baked models) ---
if [ "${TRAIN_AI_ON_START:-true}" = "true" ]; then
  echo "Training AI models..."
  python manage.py train_ai || echo "  AI training skipped (non-fatal)."
fi

echo "Startup complete. Launching: $*"
exec "$@"
