#!/bin/sh
set -e

# Start the background cron worker (fetches trending data on an interval)
python worker/cron.py &

# Start the Flask web server with gunicorn
exec gunicorn \
  --bind "0.0.0.0:${PORT:-3000}" \
  --workers 2 \
  --timeout 60 \
  "app:create_app()"
