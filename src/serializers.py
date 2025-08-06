from pydantic import BaseModel
from typing import Optional, Dict, Any

class BaseAPIResponse(BaseModel):
    """Base API response model"""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None
    