from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database import get_db
from src.middleware.dependencies import get_current_user
from .serializers import OnboardingRequest, OnboardingResponse
from .controllers import UserController

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/complete-onboarding", response_model=OnboardingResponse)
async def complete_onboarding(
    request: OnboardingRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Complete user onboarding with goals"""
    controller = UserController(db)
    return await controller.complete_onboarding(request, current_user)