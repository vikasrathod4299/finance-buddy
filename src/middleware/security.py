from fastapi import Request, status
from fastapi.responses import JSONResponse
from src.auth.service import AuthService
from src.users.service import UserService
from src.auth.enums import TokenType
from src.config import settings
from src.users.models import User
from src.database import get_db

class JWTMiddleware:
    EXCLUDED_PATHS = {
        "/auth/register",
        "/auth/login",
        "/auth/forgot-password",
        "/auth/reset-password",
        "/auth/refresh-token",
        "/plaid/create-link-token",
        "/plaid/create-test-token",
        "/plaid/exchange-token",
        "/health",
        "/",
        "/docs",
        "/openapi.json",
    }

    async def __call__(self, request: Request, call_next):
        path = request.url.path

        api_prefix = settings.API_V1_STR
        if path.startswith(api_prefix):
            stripped_path = path[len(api_prefix):]
        else:
            stripped_path = path


        for excluded in self.EXCLUDED_PATHS:
            if stripped_path == excluded:
                return await call_next(request)

        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Missing or invalid authorization header"},
            )



        token = auth_header.split(" ")[1]

        db = next(get_db())
        
        try:
            payload = AuthService.decode_token(token)
            if payload.get("type") != TokenType.ACCESS:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid token type"},
                )
            
            user_id = payload.get("sub")
            if not user_id:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "Invalid token payload"},
                )
            
            user_service = UserService(db)
            user = user_service.find_by_id(user_id)       
            if not user:
                return JSONResponse(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    content={"detail": "User not found"},
                )

            
            request.state.user = user
            
        except Exception as e:
            print(f"Authentication error: {str(e)}")
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content={"detail": "Invalid or expired token"},
            )
        finally:
            db.close()

        return await call_next(request)