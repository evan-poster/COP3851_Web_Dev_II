from fastapi import Depends, HTTPException, status, Request
from typing import Optional
from .models import User
from .session import SessionManager
from .main import session_manager  # Import global session_manager

async def get_current_session(request: Request = Depends()) -> Optional[dict]:
    """
    Dependency to get the current session from request.state.session (set by middleware).
    """
    return request.state.session

async def require_auth(current_session: dict = Depends(get_current_session)) -> dict:
    """
    Dependency to require an authenticated session (user_id present).
    """
    if not current_session or not current_session.get("user_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "session"},
        )
    return current_session

async def require_role(required_role: str, current_session: dict = Depends(require_auth)) -> dict:
    """
    Dependency to require a specific role (e.g., 'admin').
    """
    user_id = current_session.get("user_id")
    if user_id:
        user = await User.get(id=user_id)
        if not user or user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
    return current_session

async def require_auth(current_session: dict = Depends(get_current_session)) -> dict:
    """
    Dependency to require an authenticated session (user_id present).
    """
    if not current_session or not current_session.get("user_id"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_session

async def require_role(role: str, current_session: dict = Depends(require_auth)) -> dict:
    """
    Dependency to require a specific role (e.g., 'admin').
    """
    if current_session.get("user_id"):
        # Fetch user to check role (assuming we can get user from session)
        # For now, we'll assume role is stored in session or fetch user
        # To be implemented with user fetch
        user = await User.get(id=current_session["user_id"])
        if not user or user.role != role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
    return current_session