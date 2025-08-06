from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from .serializers import (
    UserRegistrationRequest, LoginRequest, AuthResponse,
    ForgotPasswordRequest, ForgotPasswordResponse,
    ResetPasswordRequest, ResetPasswordResponse,
    ChangePasswordRequest, ChangePasswordResponse
)
from .controllers import AuthController


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=AuthResponse)
async def complete_registration(
    session_id: str,
    request: UserRegistrationRequest,
    db: Session = Depends(get_db)
):
    """Complete user registration after bank account verification"""
    controller = AuthController(db)
    return await controller.complete_registration(session_id, request)


@router.post("/login", response_model=AuthResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """User login with email and password"""
    controller = AuthController(db)
    return await controller.login(request)


@router.post("/refresh-token")
async def refresh_access_token(
    refresh_token: str,
    db: Session = Depends(get_db)
):
    """Refresh access token using refresh token"""
    controller = AuthController(db)
    return await controller.refresh_access_token(refresh_token)


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db)
):
    """Initiate password reset by sending verification code to email"""
    controller = AuthController(db)
    return await controller.forgot_password(request)


@router.post("/reset-password", response_model=ResetPasswordResponse)
async def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    """Reset password using verification code"""
    controller = AuthController(db)
    return await controller.reset_password(request)

@router.post("/change-password", response_model=ChangePasswordResponse)
async def change_password(
    request: ChangePasswordRequest,
    db: Session = Depends(get_db)
):
    """Change user password"""
    controller = AuthController(db)
    return await controller.change_password(request)