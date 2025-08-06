from fastapi import Request, HTTPException, status
from typing import Dict

def get_current_user(request: Request) -> Dict:
    user = getattr(request.state, "user", None)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated"
        )
    return user