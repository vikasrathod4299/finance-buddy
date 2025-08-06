# Development Helper Scripts

Shared development scripts for the AI Mobile App Backend team.

## 📁 What's in this folder

This folder contains standardized scripts that help with local development setup and Docker management.

## 🚀 Quick Start for New Team Members

1. **Clone the repository**
2. **Navigate to project root**
3. **Run the setup:**
   ```bash
   cd development_helper
   ./docker-start.sh
   ```

That's it! The entire development environment will be ready.

## 📋 Available Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `docker-start.sh` | Start all services | `./docker-start.sh` |
| `docker-stop.sh` | Stop all services | `./docker-stop.sh` |
| `docker-logs.sh` | View service logs | `./docker-logs.sh [service]` |

## 🔗 Service URLs

Once started, access these services:

| Service | URL | Purpose |
|---------|-----|---------|
| **FastAPI App** | http://localhost:8000 | Main application |
| **API Documentation** | http://localhost:8000/docs | Interactive API docs |
| **PostgreSQL** | localhost:5433 | Database (postgres/password) |
| **Redis** | localhost:6379 | Cache & sessions |
| **pgAdmin** | http://localhost:8080 | Database admin (admin@example.com/admin123) |

## 📖 Detailed Usage

See [DOCKER_SCRIPTS_USAGE.md](./DOCKER_SCRIPTS_USAGE.md) for complete documentation.

## 🎯 Team Benefits

- **Consistent Environment**: Everyone runs the same setup
- **Quick Onboarding**: New developers up and running in minutes  
- **No "Works on My Machine"**: Standardized Docker environment
- **Easy Troubleshooting**: Same commands across all machines
- **Automatic Cleanup**: Scripts handle port conflicts and cleanup

## 🔧 What the Scripts Do

1. **Kill conflicting processes** on development ports
2. **Clean up Docker containers** and networks
3. **Start fresh services** with proper health checks
4. **Handle database migrations** automatically
5. **Provide helpful output** with service URLs

## 💡 Pro Tips

```bash
# Basic development
./docker-start.sh

# Include database admin interface
./docker-start.sh with-pgadmin

# Nuclear reset when things break
./docker-start.sh --reset

# Check what's running
./docker-logs.sh app

# Stop everything
./docker-stop.sh
```

## 🆘 Need Help?

1. Check the detailed docs: `DOCKER_SCRIPTS_USAGE.md`
2. Ask the team in Slack/Discord
3. Create an issue in the repository

---

**Made with ❤️ for the AI Mobile App Backend team**