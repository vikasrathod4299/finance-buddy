#!/bin/bash

# Docker Logs Script - AI Mobile App Backend
# Usage: ./docker-logs.sh [service-name]

set -e

DOCKER_COMPOSE_FILE="-f docker/docker-compose.yml"


if [ -z "$1" ]; then
    echo "📋 Showing logs for all services..."
    echo "🔍 Use Ctrl+C to stop following logs"
    echo ""
    docker-compose $DOCKER_COMPOSE_FILE logs -f
else
    case "$1" in
        "app"|"fastapi"|"api")
            echo "📋 Showing FastAPI app logs..."
            docker logs fastapi_app_dev -f
            ;;
        "db"|"postgres"|"database")
            echo "📋 Showing PostgreSQL logs..."
            docker logs fastapi_postgres -f
            ;;
        "redis")
            echo "📋 Showing Redis logs..."
            docker logs fastapi_redis -f
            ;;
        "pgadmin")
            echo "📋 Showing pgAdmin logs..."
            docker logs fastapi_pgadmin -f
            ;;
        *)
            echo "❌ Unknown service: $1"
            echo ""
            echo "Available services:"
            echo "  app (or fastapi, api) - FastAPI application"
            echo "  db (or postgres, database) - PostgreSQL database"
            echo "  redis - Redis cache"
            echo "  pgadmin - pgAdmin web interface"
            echo ""
            echo "Or run without arguments to see all logs."
            exit 1
            ;;
    esac
fi