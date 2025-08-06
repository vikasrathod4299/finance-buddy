#!/bin/bash

# Docker Stop Script - AI Mobile App Backend
# Usage: ./docker-stop.sh

set -e

echo "🛑 Stopping AI Mobile App Backend Docker services..."

# Stop all services (including pgAdmin if running)
docker-compose --profile tools down

echo ""
echo "✅ All services stopped successfully!"
echo ""
echo "📋 Next steps:"
echo "  Start again: ./docker-start.sh"
echo "  Start with pgAdmin: ./docker-start.sh with-pgadmin"
echo "  Reset all data: ./docker-reset.sh"