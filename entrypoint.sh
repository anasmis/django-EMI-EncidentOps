#!/usr/bin/env bash
set -e

echo "Waiting for database..."
if [ -n "$DB_HOST" ]; then
  until python -c "import socket,os,sys;
s=socket.socket();
s.settimeout(2);
sys.exit(0) if not s.connect_ex((os.environ['DB_HOST'], int(os.environ.get('DB_PORT','5432')))) else sys.exit(1)" 2>/dev/null; do
    echo "  ...database not ready, retrying in 2s"
    sleep 2
  done
fi

echo "Applying migrations..."
python manage.py migrate --noinput

# Optionally seed demo data + train AI on first boot.
if [ "${SEED_ON_START:-false}" = "true" ]; then
  echo "Seeding demo data..."
  python manage.py seed_demo --tickets 60 || true
fi
if [ "${TRAIN_AI_ON_START:-true}" = "true" ]; then
  echo "Training AI models..."
  python manage.py train_ai || true
fi

exec "$@"
