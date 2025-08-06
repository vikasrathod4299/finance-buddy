from pydantic import BaseModel, Field, field_validator
from typing import Annotated
from datetime import datetime
from decimal import Decimal
from typing import List
from datetime import date
from src.goals.enums import GoalPriority

# Response Serializers
class UserProfile(BaseModel):
    """User profile response"""
    id: str
    email: Annotated[str, Field(..., pattern=r'^[^@]+@[^@]+\.[^@]+$')]
    full_name: str
    is_verified: bool = True
    onboarding_completed: bool = False
    total_banks: int = 0
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

# Token Serializers
class TokenRefreshRequest(BaseModel):
    """Token refresh request"""
    refresh_token: str

class TokenResponse(BaseModel):
    """Token response"""
    access_token: str

class OnboardingGoal(BaseModel):
    """Single goal for onboarding"""
    category: str
    target_amount: Decimal
    completion_date: date
    priority: GoalPriority = GoalPriority.MEDIUM

    @field_validator('completion_date')
    def validate_completion_date(cls, v):
        if v <= date.today():
            raise ValueError('Completion date must be in the future')
        return v


class OnboardingRequest(BaseModel):
    """Complete onboarding request"""
    goals: List[OnboardingGoal] = Field(..., min_items=3)

class OnboardingResponse(BaseModel):
    """Onboarding completion response"""
    message: str
    onboarding_completed: bool
