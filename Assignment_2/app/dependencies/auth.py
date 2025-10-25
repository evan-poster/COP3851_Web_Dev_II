from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from app.models.user import User, UserRole
from app.services.session import Session


async def get_session(request: Request) -> Session:
    """
    Dependency to get the current session from request state.
    
    Raises:
        HTTPException: 401 if no valid session exists
    """
    session = getattr(request.state, "session", None)
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    return session


async def require_auth(session: Annotated[Session, Depends(get_session)]) -> User:
    """
    Dependency to require authentication.
    
    Returns the current user if authenticated.
    
    Raises:
        HTTPException: 401 if not authenticated
    """
    if not session.user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Fetch user from database
    user = await User.get_or_none(id=session.user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user


def require_role(required_role: UserRole):
    """
    Dependency factory to require a specific role.
    
    Args:
        required_role: The role required to access the endpoint
        
    Returns:
        A dependency function that checks the user's role
    """
    async def role_checker(user: Annotated[User, Depends(require_auth)]) -> User:
        if user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires {required_role.value} role"
            )
        return user
    
    return role_checker


# Convenience dependency for admin-only routes
require_admin = require_role(UserRole.ADMIN)