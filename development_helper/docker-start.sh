#!/bin/bash

# Docker Start Script - AI Mobile App Backend
# Usage: ./docker-start.sh [with-pgadmin] [--reset]

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
COMPOSE_FILE="$SCRIPT_DIR/../docker/docker-compose.yml"

# Check arguments
RESET_MODE=false
PGADMIN=false

for arg in "$@"; do
    case $arg in
        --reset)
            RESET_MODE=true
            ;;
        with-pgadmin|pgadmin)
            PGADMIN=true
            ;;
    esac
done

if [ "$RESET_MODE" = true ]; then
    echo "🔥 RESET MODE: This will destroy all data (database, Redis cache, etc.)"
    echo ""
    read -p "Are you sure you want to continue? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "❌ Reset cancelled."
        exit 1
    fi
    echo ""
fi

echo "🐳 Starting AI Mobile App Backend with Docker..."

# Always clean up ports and containers first
echo ""
echo "🔫 Killing processes on ports 8000, 5433, 6379, 8080..."

# Stop Docker containers first
echo "🛑 Stopping Docker containers..."
docker-compose --profile tools down --remove-orphans 2>/dev/null || true

# Force remove any lingering containers
echo "🗑️  Force removing any lingering containers..."
docker ps -a --filter name=fastapi --format "{{.Names}}" | xargs -r docker rm -f 2>/dev/null || true

# Kill any remaining port processes (focus on Docker-related)
PORTS=(8000 5433 6379 8080)
PORT_NAMES=("FastAPI" "PostgreSQL" "Redis" "pgAdmin")

for i in "${!PORTS[@]}"; do
    PORT=${PORTS[$i]}
    NAME=${PORT_NAMES[$i]}
    
    echo "   🔍 Checking port $PORT ($NAME)..."
    
    # Find and kill processes on this port
    PIDS=$(lsof -ti :$PORT 2>/dev/null || echo "")
    if [ ! -z "$PIDS" ]; then
        echo "   ⚠️  Found processes: $PIDS"
        for PID in $PIDS; do
            # Check if it's a Docker process before killing
            PROCESS_INFO=$(ps -p $PID -o comm= 2>/dev/null || echo "")
            if [[ "$PROCESS_INFO" == *"docker"* ]] || [[ "$PROCESS_INFO" == *"postgres"* ]] || [[ "$PROCESS_INFO" == *"redis"* ]] || [[ "$PORT" == "8000" ]]; then
                echo "   💀 Killing $PROCESS_INFO (PID $PID)..."
                kill -9 $PID 2>/dev/null || true
            else
                echo "   ⚠️  Skipping system process: $PROCESS_INFO (PID $PID)"
            fi
        done
        sleep 1
    fi
    
    # Final check
    FINAL_CHECK=$(lsof -ti :$PORT 2>/dev/null || echo "")
    if [ -z "$FINAL_CHECK" ]; then
        echo "   ✅ Port $PORT is now free"
    else
        echo "   ⚠️  Port $PORT still occupied (may be system process)"
    fi
done

if [ "$RESET_MODE" = true ]; then
    echo "🗑️  Removing volumes (database data will be lost)..."
    docker-compose --profile tools down -v 2>/dev/null || true
    
    echo "🧹 Cleaning up Docker system..."
    docker container prune -f >/dev/null 2>&1 || true
    docker network prune -f >/dev/null 2>&1 || true
    
    echo "🔄 Rebuilding and starting fresh..."
    REBUILD_FLAG="--build"
else
    echo "🚀 Starting services..."
    REBUILD_FLAG=""
fi

# Wait for ports to be fully released
echo "⏳ Waiting 5 seconds for ports to be fully released..."
sleep 5

# Double-check that Docker isn't still trying to use ports
echo "🔍 Final port verification..."
for PORT in 8000 5433 6379 8080; do
    if lsof -i :$PORT >/dev/null 2>&1; then
        echo "   ⚠️  Warning: Port $PORT still in use"
    else
        echo "   ✅ Port $PORT confirmed free"
    fi
done

# Start services
if [ "$PGADMIN" = true ]; then
    echo "📊 Starting with pgAdmin..."
    docker-compose --profile tools -f $COMPOSE_FILE up $REBUILD_FLAG -d
    PGADMIN_MSG="🗄️  pgAdmin: http://localhost:8080 (admin@example.com / admin123)"
else
    echo "🚀 Starting without pgAdmin..."
    docker-compose -f $COMPOSE_FILE up $REBUILD_FLAG -d
    PGADMIN_MSG="💡 To include pgAdmin: ./docker-start.sh with-pgadmin"
fi

echo ""
echo "✅ Services started successfully!"
echo "🚀 FastAPI App: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "💾 PostgreSQL: localhost:5433"
echo "🔴 Redis: localhost:6379"
echo "$PGADMIN_MSG"

if [ "$RESET_MODE" = true ]; then
    echo ""
    echo "🔄 Reset complete! Fresh environment is running."
    echo "⏳ Wait ~30 seconds for migrations to complete, then test:"
    echo "  curl http://localhost:8000/health"
fi

echo ""
echo "📋 Quick commands:"
echo "  View logs: ./docker-logs.sh"
echo "  Stop: ./docker-stop.sh"
echo "  Reset: ./docker-start.sh --reset"