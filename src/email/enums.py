from enum import Enum

class EmailType(str, Enum):
    """Email template types"""
    PASSWORD_RESET = "password_reset"

class EmailSubjects(str, Enum):
    """Email template types"""
    PASSWORD_RESET = "Password Reset Request"