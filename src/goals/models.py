from sqlalchemy import Column, DateTime, String, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship

from sqlalchemy.types import Numeric

from src.models import BaseModel
from .enums import GoalPriority, GoalStatus
from sqlalchemy.dialects.postgresql import UUID

class Goal(BaseModel):
    """Individual goal model - one row per goal"""
    __tablename__ = "goals"
    
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    
    category = Column(String, nullable=False)

    target_amount = Column(Numeric(12, 2), nullable=False)
    current_amount = Column(Numeric(12, 2), default=0.00)

    completion_date = Column(DateTime(timezone=True), nullable=False)

    priority = Column(SQLEnum(GoalPriority), nullable=False)
    status = Column(SQLEnum(GoalStatus), default=GoalStatus.ACTIVE)
    
    user = relationship("User", back_populates="goals")
    
    def __repr__(self):
        return f"<Goal(user_id={self.user_id}, category={self.category}, target=${self.target_amount})>"
    
    @property
    def progress_percentage(self) -> int:
        """Calculate progress percentage (65%, 15%, 45%)"""
        if self.target_amount <= 0:
            return 0
        percentage = (self.current_amount / self.target_amount * 100)
        return min(int(percentage), 100)
    
    @property
    def remaining_amount(self) -> Numeric:
        """Calculate remaining amount needed"""
        return max(self.target_amount - self.current_amount, Numeric('0.00'))