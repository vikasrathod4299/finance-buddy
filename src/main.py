from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.plaid.routes import router as plaid_router
from src.auth.routes import router as auth_router
from src.users.routes import router as user_router
from src.config import settings
from src.middleware.security import JWTMiddleware
from .openapi import setup_openapi

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG,
    openapi_url="/openapi.json"
)

setup_openapi(app)

# CORS
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.middleware("http")(JWTMiddleware())

# Include routers
app.include_router(plaid_router, prefix=settings.API_V1_STR, tags=["Plaid"])
app.include_router(auth_router, prefix=settings.API_V1_STR, tags=["Auth"])
app.include_router(user_router, prefix=settings.API_V1_STR, tags=["Users"])


# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": settings.VERSION,
        "environment": settings.ENVIRONMENT
    }

# Health check
@app.get("/health")
def health_check():
    return {"status": "healthy"}
