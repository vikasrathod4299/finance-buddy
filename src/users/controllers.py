from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from src.goals.service import GoalService
from src.users.service import UserService
from .serializers import OnboardingRequest, OnboardingResponse


class UserController:
    def __init__(self, db: Session):
        self.db = db
        self.goal_service = GoalService(db)
        self.user_service = UserService(db)
    
    async def complete_onboarding(
        self, 
        request: OnboardingRequest, 
        current_user: dict
    ) -> OnboardingResponse:
        """Complete user onboarding with goals"""
        try:
            self.goal_service.bulk_create_goals(current_user.id, request.goals)
            
            self.user_service.update_by_id(current_user.id, {
                "onboarding_completed": True
            })
            
            return OnboardingResponse(
                message="Onboarding completed successfully",
                onboarding_completed=True,
            )
            
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to complete onboarding: {str(e)}"
            )
