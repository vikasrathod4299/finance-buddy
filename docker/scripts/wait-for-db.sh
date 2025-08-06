#!/bin/bash
set -e

echo "Waiting for PostgreSQL..."

while ! python - <<EOF
from src.config import settings
import psycopg2
import sys

try:
    conn = psycopg2.connect(settings.DATABASE_URL)
    conn.close()
    print('PostgreSQL is ready!')
    sys.exit(0)
except Exception as e:
    print('PostgreSQL not ready:', e)
    sys.exit(1)
EOF
do
  echo "PostgreSQL is unavailable - waiting..."
  sleep 2
done

echo "PostgreSQL is up and running!"
