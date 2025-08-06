# AI Mobile App Backend

A modern FastAPI backend for Financial guidance and support.

## 🚀 Quick Setup

### Option 1: Docker (Recommended for Development)

**Prerequisites**: Docker and Docker Compose

```bash
# Clone and start development environment
git clone <repository-url>
cd ai-mobile-app-be

# One-command setup (uses development_helper scripts)
./start-dev.sh

# Or go to development_helper folder
cd development_helper
./docker-start.sh
```

### Option 2: Local Setup

**Prerequisites**: Python 3.9+, PostgreSQL 16, Redis, Git

### 1. Installation

```bash
# Clone repository
git clone <repository-url>
cd ai-mobile-app-be

# Install dependencies
pip install -r requirements/dev.txt
pip install -r requirements/prod.txt
```

### 2. Environment Configuration

Create `.env` file in project root:

```bash
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/fastapi_db

# JWT Security
SECRET_KEY=your-super-secret-key-change-in-production-256-bit
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
VERIFICATION_CODE_EXPIRE_MINUTES=10

# Email Service 
EMAIL_FROM=noreply@yourapp.com
EMAIL_FROM_NAME=Your App Name
EMAIL_TEMPLATE_DIR=src/email/templates

# SMTP Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password
SMTP_USE_TLS=true

# Alternative: Resend API
RESEND_API_KEY=re_your_resend_api_key_here

# Plaid Integration
PLAID_CLIENT_ID=your_plaid_client_id
PLAID_SECRET_KEY=your_plaid_secret
PLAID_ENV=sandbox

# Redis
REDIS_URL=redis://localhost:6379

# Application
PROJECT_NAME=AI Mobile App API
VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development
API_V1_STR=/api/v1
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]
```

### 3. Database Setup

```bash
# Create database
createdb fastapi_db

# Run migrations
alembic upgrade head
```

### 4. Start Development Server

```bash
uvicorn src.main:app --reload
```

### 5. Verify Setup

- **API**: http://localhost:8000
- **Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🐳 Docker Development Setup (Recommended)

### Prerequisites

- **Docker** and **Docker Compose**
- **Git**

### 1. Quick Start

```bash
# Clone repository
git clone <repository-url>
cd ai-mobile-app-be

# Start all services (PostgreSQL, Redis, FastAPI app)
docker-compose up -d

# Optional: Start with pgAdmin for database management
docker-compose --profile tools up -d
```

### 2. Environment Configuration for Docker

The Docker setup uses service names for internal communication. Create `.env` file:

```bash
# Database (Docker service names)
DATABASE_URL=postgresql://postgres:password@db:5432/fastapi_db
POSTGRES_DB=fastapi_db
POSTGRES_USER=postgres
POSTGRES_PASSWORD=password

# Redis (Docker service name)
REDIS_URL=redis://redis:6379/0

# JWT Security
SECRET_KEY=your-super-secret-key-change-in-production-256-bit
ACCESS_TOKEN_EXPIRE_MINUTES=20
REFRESH_TOKEN_EXPIRE_DAYS=7
VERIFICATION_CODE_EXPIRE_MINUTES=10

# Email Service
EMAIL_FROM=noreply@yourapp.com
EMAIL_FROM_NAME=AI Mobile App
EMAIL_TEMPLATE_DIR=src/email/templates

# SMTP Configuration (Optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-gmail-app-password
SMTP_USE_TLS=true

# Alternative: Resend API
RESEND_API_KEY=re_your_resend_api_key_here

# Plaid Integration
PLAID_CLIENT_ID=your_plaid_client_id
PLAID_SECRET_KEY=your_plaid_secret
PLAID_ENV=sandbox

# Application
PROJECT_NAME=AI Mobile App API
VERSION=1.0.0
DEBUG=true
ENVIRONMENT=development
API_V1_STR=/api/v1
LOG_LEVEL=DEBUG
BACKEND_CORS_ORIGINS=["http://localhost:3000","http://localhost:8080","http://localhost:5173"]
```

### 3. Docker Services

| Service         | Port | URL                       | Description           |
|-----------------|------|---------------------------|-----------------------|
| **FastAPI App** | 8000 | http://localhost:8000     | Main application      |
| **PostgreSQL**  | 5432 | localhost:5432            | Database              |
| **Redis**       | 6379 | localhost:6379            | Caching & sessions    |
| **pgAdmin**     | 8080 | http://localhost:8080     | Database admin        |

### 4. Docker Commands

```bash
# Start all services
docker-compose up -d

# Start with pgAdmin
docker-compose --profile tools up -d

# View logs
docker-compose logs -f app

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up --build -d

# Reset database (remove volumes)
docker-compose down -v

# Run database migrations
docker-compose exec app alembic upgrade head

# Run tests
docker-compose exec app pytest
```

### 5. pgAdmin Database Access

If you started with `--profile tools`, access pgAdmin at http://localhost:8080:

- **Email**: admin@example.com
- **Password**: admin123

Add server with these settings:
- **Host**: `fastapi_postgres`
- **Port**: `5432`
- **Database**: `fastapi_db`
- **Username**: `postgres`
- **Password**: `password`

### 6. Hot Reloading

The Docker setup includes hot reloading for development:
- Source code is mounted as volumes
- Changes to Python files automatically restart the server
- No need to rebuild for code changes

### 7. Verify Docker Setup

```bash
# Check all services are running
docker-compose ps

# Test API endpoints
curl http://localhost:8000/health
curl http://localhost:8000/docs

# Check container logs
docker logs fastapi_app_dev
```

---

## 📁 Project Structure

```
ai-mobile-app-be/
├── development_helper/       # 🚀 Team development scripts (Docker, etc.)
├── alembic/                  # Database migration scripts
│   ├── versions/             # Auto-generated migration versions
│   ├── env.py                # Alembic environment config
│   └── script.py.mako        # Migration script template
├── src/                      # Source code
│   ├── auth/                 # Authentication logic
│   │   ├── __init__.py
│   │   ├── routes.py         # Auth API endpoints
│   │   ├── service.py        # Auth service logic
│   │   ├── enums.py          # Auth-related enums (e.g., roles, tokens)
│   │   └── serializers.py    # Auth request/response schemas
│   ├── email/                # Email utility module
│   │   ├── __init__.py
│   │   ├── service.py        # Email sending logic
│   │   ├── exceptions.py     # Email-specific errors
│   │   ├── enums.py          # Email template/type constants
│   │   └── templates/        # HTML email templates
│   │       ├── password_reset.html
│   │       └── welcome.html
│   ├── middleware/           # Custom middleware (auth, logging, etc.)
│   │   └── security.py       # JWT Security Middleware
│   ├── plaid/                # Plaid (banking API) integration
│   │   ├── __init__.py
│   │   ├── config.py         # Plaid client config
│   │   ├── enums.py          # Plaid constants
│   │   ├── models.py         # Plaid database models
│   │   ├── routes.py         # Plaid endpoints
│   │   ├── serializers.py    # Plaid request/response schemas
│   │   └── service.py        # Core Plaid logic
│   ├── users/                # User management
│   │   ├── __init__.py
│   │   ├── config.py         # User-specific config
│   │   ├── models.py         # User database models
│   │   ├── service.py        # User business logic
│   │   └── serializers.py    # User request/response schemas
│   ├── __init__.py
│   ├── config.py             # App-wide settings and environment loading
│   ├── database.py           # Global database setup and session management
│   ├── exceptions.py         # Project-wide custom exceptions
│   ├── main.py               # FastAPI application entry point
│   ├── models.py             # Base Model
│   ├── redis_client.py       # Redis setup and connection
│   ├── repository.py         # Base class for common CRUD operations
│   ├── serializrs.py         # Reusable Pydantic schemas (global)
├── tests/                    # Test cases
    └── __init__.py
├── .env                      # Environment variables
├── .gitignore                # Git ignored files
├── alembic.ini               # Alembic migration config
├── pytest.ini                # Test cases config
├── logging.ini               # Logging configuration (format, level, handlers)
├── requirements              # Project dependencies (contains .txt files)
├── README.md                 # Project overview and setup guide
└── API_DOCUMENTATION.md      # API reference and endpoint usage
```

---

## 🛠️ Development Commands

### Database Operations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Reset database (drop all tables)
alembic downgrade base
```

### Server Operations

```bash
# Development server with auto-reload
uvicorn src.main:app --reload

# Production server
uvicorn src.main:app --host 0.0.0.0 --port 8000

# Custom port
uvicorn src.main:app --reload --port 8001
```

### Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=src

# Run specific test file
pytest tests/test_auth.py
```

---

## 📦 Key Dependencies

### Core Framework

- **FastAPI** `0.104.1` - Modern Python web framework
- **Uvicorn** `0.24.0` - ASGI server
- **Pydantic** `2.5.0` - Data validation

### Database

- **SQLAlchemy** `2.0.23` - ORM
- **Alembic** `1.12.1` - Database migrations
- **PostgreSQL** `psycopg2-binary==2.9.9` - Database driver

### Authentication

- **PyJWT** `2.8.0` - JWT tokens
- **Passlib** `1.7.4` - Password hashing
- **Bcrypt** `4.0.1` - Password encryption

### External Services

- **Resend** `2.10.0` - Email service
- **Plaid** `9.0.0` - Financial data
- **Redis** `4.6.0` - Caching (optional)

### Utilities

- **Jinja2** `3.1.2` - Email templates
- **HTTPX** `0.27.0` - HTTP client

---

## 🚨 Troubleshooting

### Database Issues

```bash
# Check PostgreSQL status
pg_isready

# Connect to database
psql -h localhost -U postgres -d fastapi_db

# Reset database completely
dropdb fastapi_db
createdb fastapi_db
alembic upgrade head
```

### Port Conflicts

```bash
# Find process using port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Use different port
uvicorn src.main:app --reload --port 8001
```

---

## 📚 Additional Resources

- **API Documentation**: See `API_DOCUMENTATION.md`
- **Interactive API Docs**: Visit `/docs` when server is running
- **Migrations**: Check `alembic/versions` for all migration files
- **Configuration**: All settings in `src/config.py`

---
