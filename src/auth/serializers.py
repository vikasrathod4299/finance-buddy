from typing_extensions import Annotated
from pydantic import BaseModel, validator, Field, field_validator
from src.users.serializers import UserProfile

class UserRegistrationRequest(BaseModel):
    """User registration request"""
    email: Annotated[str, Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')]
    password: str
    confirm_password: str
    
    @validator('confirm_password')
    def passwords_match(cls, v, values):
        if 'password' in values and v != values['password']:
            raise ValueError('Passwords do not match')
        return v

class LoginRequest(BaseModel):
    """Login request"""
    email: Annotated[str, Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')]
    password: str

class AuthResponse(BaseModel):
    """Specific response for login/register"""
    message: str
    user: UserProfile
    access_token: str
    refresh_token: str

class ForgotPasswordRequest(BaseModel):
    """Request to initiate password reset"""
    email: Annotated[str, Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')]

class ForgotPasswordResponse(BaseModel):
    """Response for forgot password request"""
    message: str

class ResetPasswordRequest(BaseModel):
    """Request to reset password with verification code"""
    email: Annotated[str, Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')]
    verification_code: Annotated[str, Field(..., min_length=6, max_length=6, description="6-digit verification code")]
    new_password: str

    @field_validator('verification_code')
    @classmethod
    def validate_code(cls, v):
        if not v.isdigit():
            raise ValueError('Verification code must be 6 digits')
        if len(v) != 6:
            raise ValueError('Verification code must be exactly 6 digits')
        return v
    

class ResetPasswordResponse(BaseModel):
    """Response for password reset"""
    message: str


class ChangePasswordRequest(BaseModel):
    """Request to change user password"""
    old_password: str
    new_password: str
    confirm_new_password: str

    @field_validator('confirm_new_password')
    @classmethod
    def validate_new_passwords_match(cls, v, values):
        if 'new_password' in values and v != values['new_password']:
            raise ValueError('New passwords do not match')
        return v

class ChangePasswordResponse(BaseModel):
    """Response for change password"""
    message: str
    user: UserProfile
    access_token: str
    refresh_token: str