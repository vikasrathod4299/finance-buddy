#!/bin/bash
set -e

echo "🚀 Starting FastAPI application..."
echo "🐍 Python version: $(python --version)"
echo "📦 Environment: ${ENVIRONMENT:-development}"

# Wait for database
echo "⏳ Waiting for PostgreSQL..."
/app/scripts/wait-for-db.sh

# Run database migrations
echo "🔄 Running database migrations..."
alembic upgrade head

# Execute the main command
echo "✅ Starting application server..."
exec "$@"
