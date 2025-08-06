from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from .service import AuthService
from src.users.service import UserService
from src.plaid.service import PlaidConnectionService
from src.email.service import EmailService
from .serializers import (
    UserRegistrationRequest, LoginRequest, AuthResponse,
    ForgotPasswordRequest, ForgotPasswordResponse,
    ResetPasswordRequest, ResetPasswordResponse, ChangePasswordRequest, A
)
from src.users.serializers import UserProfile


class AuthController:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)
        self.plaid_connection_service = PlaidConnectionService(db)
        self.email_service = EmailService()
    
    async def complete_registration(
        self,
        session_id: str,
        request: UserRegistrationRequest
    ) -> AuthResponse:
        """Complete user registration after bank account verification"""
        try:
            result = await self.user_service.complete_registration(
                session_id=session_id,
                email=request.email,
                password=request.password
            )
            
            token_data = {
                "sub": str(result['user'].id),
                "email": result['user'].email,
                "full_name": result['user'].full_name,
                "role": "user"
            }
            
            tokens = AuthService.create_tokens(token_data)

            
            AuthService.add_refresh_token_to_db(
                self.db, 
                str(result['user'].id), 
                tokens["refresh_token"]
            )

            user_profile = UserProfile(
                id=str(result['user'].id),
                email=result['user'].email,
                full_name=result['user'].full_name,
                is_verified=result['user'].is_verified,
                onboarding_completed=result['user'].onboarding_completed,
                total_banks=1,
                created_at=result['user'].created_at
            )

            return AuthResponse(
                message="Registration completed successfully",
                user=user_profile,
                access_token=tokens["access_token"],
                refresh_token=tokens["refresh_token"],
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Registration failed: {str(e)}"
            )
    
    async def login(self, request: LoginRequest) -> AuthResponse:
        """User login with email and password"""
        try:
            user = self.user_service.find_one(email=request.email)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            if not AuthService.verify_password(request.password, user.password):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )
            
            token_data = {
                "sub": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "role": "user"
            }
            
            tokens = AuthService.create_tokens(token_data)

            # Add refresh token to the database for rotation and revocation
            AuthService.add_refresh_token_to_db(self.db, str(user.id), tokens["refresh_token"])

            plaid_connections = self.plaid_connection_service.find_many(user_id=user.id)

            user_profile = {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "is_verified": user.is_verified,
                "onboarding_completed": user.onboarding_completed,
                "total_banks": len(plaid_connections),
                "created_at": user.created_at
            }
            
            return AuthResponse(
                message="Login successful",
                user=user_profile,
                access_token=tokens["access_token"],
                refresh_token=tokens["refresh_token"]
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Login failed: {str(e)}"
            )
    
    async def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token"""
        try:
            payload = AuthService.decode_token(refresh_token)

            old_token = AuthService.verify_refresh_token_in_db(self.db, refresh_token, payload["sub"])

            if not old_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or revoked refresh token"
                )
            
            if payload.get("type") != "refresh":
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid refresh token"
                )
            
            user = self.user_service.find_by_id(payload["sub"])
            
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )
            
            token_data = {
                "sub": payload["sub"],
                "email": payload["email"],
                "full_name": payload["full_name"],
                "role": payload.get("role", "user")
            }
            
            tokens = AuthService.create_tokens(token_data)

            new_access_token = tokens["access_token"]
            new_refresh_token = tokens["refresh_token"]

            # remove the old refresh token and add a new one
            AuthService.add_refresh_token_to_db(self.db, str(user.id), new_refresh_token)
            
            return {
                "access_token": new_access_token,
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Token refresh failed: {str(e)}"
            )
    
    async def forgot_password(self, request: ForgotPasswordRequest) -> ForgotPasswordResponse:
        """Initiate password reset by sending verification code to email"""
        try:
            user = self.user_service.find_one(email=request.email)
            print(user)
            if not user:
                return ForgotPasswordResponse(
                    message="If an account with this email exists, a verification code has been sent. asasas"
                )

            # Generate verification code
            verification_code = AuthService.generate_verification_code()
            expires_at = AuthService.get_verification_code_expiry()
            
            # Update user with verification code
            self.user_service.update_by_id(user.id, {
                "verification_code": verification_code,
                "verification_code_expires": expires_at
            })

            # Send email with verification code
            email_sent = await self.email_service.send_password_reset_email(
                email=user.email,
                verification_code=verification_code,
                full_name=user.full_name
            )
            
            if not email_sent:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to send verification email"
                )
            
            return ForgotPasswordResponse(
                message="If an account with this email exists, a verification code has been sent."
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Password reset request failed: {str(e)}"
            )
    
    async def reset_password(self, request: ResetPasswordRequest) -> ResetPasswordResponse:
        """Reset password using verification code"""
        try:
            user = self.user_service.find_one(email=request.email)
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            # Verify the verification code matches
            if user.verification_code and user.verification_code != request.verification_code:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid or missing verification code"
                )
            
            # Check if verification code is expired
            if not AuthService.is_verification_code_valid(user.verification_code_expires):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Verification code has expired"
                )
            
            hashed_password = AuthService.hash_password(request.new_password)
            
            self.user_service.update_by_id(user.id, {
                "password": hashed_password,
                "verification_code": None,
                "verification_code_expires": None
            })
            
            return ResetPasswordResponse(
                message="Password has been reset successfully"
            )
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Password reset failed: {str(e)}"
            )
    
    async def change_password(self, request: ChangePasswordRequest) -> AuthResponse:
        try:
            user = self.user_service.find_by_id(request.user_id)

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            if not AuthService.verify_password(request.old_password, user.password):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Old password is incorrect"
                )
            
            if request.new_password != request.confirm_new_password:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="New passwords do not match"
                )
            
            hashed_new_password = AuthService.hash_password(request.new_password)
            
            self.user_service.update_by_id(user.id, {
                "password": hashed_new_password
            })
            
            return AuthResponse(
                message="Password changed successfully",
                user=UserProfile.from_orm(user),
                access_token=None,
                refresh_token=None
            )

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Change password failed: {str(e)}"
            )