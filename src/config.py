from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str = "FastAPI Project"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api/v1"
    
    DATABASE_URL: str
    POSTGRES_DB: str = "fastapi_db"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"

    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_PASSWORD: str = None
    REDIS_DB: int = 0
    REDIS_TIMEOUT: int = 3600  # 1 hour
    
    SECRET_KEY: str = "thisisasecurejwtsecretkey"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 20
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    VERIFICATION_CODE_EXPIRE_MINUTES: int = 10  # 10 minutes

    EMAIL_FROM: str = "noreply@example.com"
    EMAIL_TEMPLATE_DIR: str = "./src/email/templates"
    EMAIL_FROM_NAME: str = "FastAPI Project"

    RESEND_API_KEY: str = "your_resend_api_key"

    SMTP_SERVER: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = "test@example.com"
    SMTP_PASSWORD: str = "your_smtp_password"
    SMTP_USE_TLS: bool = True
    RESEND_API_KEY: str = "resend_api_key"
    
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    PLAID_CLIENT_ID: str
    PLAID_SECRET_KEY: str
    PLAID_ENV: str = "sandbox"  # sandbox, development, production

    
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"


settings = Settings()