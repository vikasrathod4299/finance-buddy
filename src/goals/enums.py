from enum import Enum

class GoalPriority(str, Enum):
    """Goal priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class GoalStatus(str, Enum):
    """Goal status"""
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"