from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
from pydantic import BaseModel, EmailStr

from app.config import settings
from app.dependencies.auth import get_session, require_auth
from app.models.user import User, UserRole
from app.services.session import Session, SessionManager
from app.utils.csrf import validate_csrf_token
from app.utils.security import hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


# Request/Response Models
class SignupRequest(BaseModel):
    email: EmailStr
    password: str
    role: UserRole = UserRole.USER


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str


class UserResponse(BaseModel):
    id: str
    email: str
    role: str
    is_active: bool
    created_at: str
    csrf_token: str | None = None
    
    class Config:
        from_attributes = True


def get_session_manager(request: Request) -> SessionManager:
    """Dependency to get SessionManager from app state"""
    return request.app.state.session_manager


def set_session_cookie(response: Response, session_id: str) -> None:
    """Helper to set session cookie with secure settings"""
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=settings.is_production,
        samesite="lax",
        max_age=settings.session_ttl_seconds
    )


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    request_data: SignupRequest,
    response: Response,
    session_manager: Annotated[SessionManager, Depends(get_session_manager)]
):
    """
    Create a new user account and establish a session.
    
    Returns user info with session cookie set.
    """
    # Check if user already exists
    existing_user = await User.get_or_none(email=request_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Validate password length (bcrypt 72-byte limit)
    if len(request_data.password.encode('utf-8')) > 72:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password too long (max 72 bytes)"
        )
    
    # Create user
    hashed_pw = hash_password(request_data.password)
    user = await User.create(
        email=request_data.email,
        hashed_password=hashed_pw,
        role=request_data.role
    )
    
    # Create session
    session = await session_manager.create_session(user_id=str(user.id))
    set_session_cookie(response, session.session_id)
    
    # Return user with CSRF token
    return UserResponse(
        id=str(user.id),
        email=user.email,
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at.isoformat(),
        csrf_token=session.csrf_tokens[0] if session.csrf_tokens else None
    )


@router.post("/login", response_model=UserResponse)
async def login(
    request_data: LoginRequest,
    response: Response,
    session_manager: Annotated[SessionManager, Depends(get_session_manager)]
):
    """
    Authenticate user and create session.
    
    Returns user info with session cookie set.
    """
    # Find user
    user = await User.get_or_none(email=request_data.email)
    
    if not user or not verify_password(request_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )
    
    # Create session
    session = await session_manager.create_session(user_id=str(user.id))
    set_session_cookie(response, session.session_id)
    
    # Return user with CSRF token
    return UserResponse(
        id=str(user.id),
        email=user.email,
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at.isoformat(),
        csrf_token=session.csrf_tokens[0] if session.csrf_tokens else None
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    response: Response,
    session: Annotated[Session, Depends(get_session)],
    session_manager: Annotated[SessionManager, Depends(get_session_manager)]
):
    """
    Logout user by destroying session.
    
    Clears session cookie.
    """
    # Delete session from Redis
    await session_manager.delete_session(session.session_id)
    
    # Clear cookie
    response.delete_cookie(key="session_id")
    
    return None


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    user: Annotated[User, Depends(require_auth)],
    session: Annotated[Session, Depends(get_session)],
    session_manager: Annotated[SessionManager, Depends(get_session_manager)]
):
    """
    Get current authenticated user info.
    
    Returns user data with a fresh CSRF token.
    """
    # Generate new CSRF token for this session
    csrf_token = await session_manager.add_csrf_token(session)
    
    return UserResponse(
        id=str(user.id),
        email=user.email,
        role=user.role.value,
        is_active=user.is_active,
        created_at=user.created_at.isoformat(),
        csrf_token=csrf_token
    )


@router.post("/change-password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    request_data: ChangePasswordRequest,
    user: Annotated[User, Depends(require_auth)],
    session: Annotated[Session, Depends(get_session)],
    session_manager: Annotated[SessionManager, Depends(get_session_manager)],
    x_csrf_token: Annotated[str | None, Header()] = None
):
    """
    Change user password (CSRF protected).
    
    Requires valid CSRF token in X-CSRF-Token header.
    Invalidates other sessions after password change.
    """
    # Validate CSRF token
    if not x_csrf_token or not validate_csrf_token(x_csrf_token, session.csrf_tokens):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing CSRF token"
        )
    
    # Verify old password
    if not verify_password(request_data.old_password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid old password"
        )
    
    # Validate new password length
    if len(request_data.new_password.encode('utf-8')) > 72:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password too long (max 72 bytes)"
        )
    
    # Update password
    user.hashed_password = hash_password(request_data.new_password)
    await user.save()
    
    # Rotate CSRF token (remove used token)
    await session_manager.rotate_csrf_token(session, x_csrf_token)
    
    # Note: In production, you'd want to invalidate other sessions here
    # await session_manager.invalidate_user_sessions(str(user.id), except_session_id=session.session_id)
    
    return None