# Docker Management Scripts

Simplified Docker management with just 3 essential scripts.

## 🚀 Starting Services

### Basic start (auto cleanup + port kill)
```bash
./docker-start.sh
```

### Start with pgAdmin
```bash
./docker-start.sh with-pgadmin
```

### Reset everything (nuclear option)
```bash
./docker-start.sh --reset
```

### Both pgAdmin and reset
```bash
./docker-start.sh with-pgadmin --reset
```

## 🛑 Stopping Services

### Stop all services
```bash
./docker-stop.sh
```

## 📋 Viewing Logs

### All services
```bash
./docker-logs.sh
```

### Specific service
```bash
./docker-logs.sh app        # FastAPI application
./docker-logs.sh db         # PostgreSQL
./docker-logs.sh redis      # Redis
./docker-logs.sh pgadmin    # pgAdmin
```

## 🔗 Service URLs

| Service         | URL                       | Credentials           |
|-----------------|---------------------------|-----------------------|
| **FastAPI App** | http://localhost:8000     | -                     |
| **API Docs**    | http://localhost:8000/docs| -                     |
| **Health**      | http://localhost:8000/health | -                  |
| **PostgreSQL**  | localhost:5433            | postgres/password     |
| **Redis**       | localhost:6379            | -                     |
| **pgAdmin**     | http://localhost:8080     | admin@example.com/admin123 |

## ✨ What `docker-start.sh` Does

1. **🔫 Kills processes** on ports 8000, 5433, 6379, 8080
2. **🛑 Stops Docker containers** and removes orphans
3. **🗑️ Optionally removes volumes** (with `--reset`)
4. **🧹 Cleans Docker system** (with `--reset`)
5. **🚀 Starts services** (rebuilds if reset)

## 📝 Examples

```bash
# Normal development start
./docker-start.sh

# Start with database admin
./docker-start.sh with-pgadmin

# Nuclear reset when things are broken
./docker-start.sh --reset

# Reset with pgAdmin
./docker-start.sh with-pgadmin --reset

# View what's happening
./docker-logs.sh app

# Stop everything
./docker-stop.sh
```

## 🎯 Benefits

- **One command** handles everything (cleanup + start)
- **No port conflicts** - automatically kills competing processes
- **Reset option** built-in for when things get messy
- **Simple** - just 3 scripts to remember