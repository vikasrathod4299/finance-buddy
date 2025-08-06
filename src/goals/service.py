from sqlalchemy.orm import Session

from src.repository import BaseRepository
from .models import Goal

class GoalService(BaseRepository[Goal]):
    def __init__(self, db: Session):
        super().__init__(Goal, db)

    def bulk_create_goals(self, user_id: str, goals_data: list):
        """Create multiple goals (for onboarding)"""
        obj_list = [
        {
            "user_id": user_id,
            "category": goal.category,
            "target_amount": goal.target_amount,
            "completion_date": goal.completion_date,
            "priority": goal.priority,
        }
        for goal in goals_data
    ]
        return self.create_many(obj_list)
