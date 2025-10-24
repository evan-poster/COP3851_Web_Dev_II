import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel
from tortoise.contrib.fastapi import register_tortoise
from dotenv import load_dotenv
from .models import User, get_password_hash, verify_password
from .session import SessionManager, SESSION_TTL
from .dependencies import get_current_session, require_auth, require_role

load_dotenv()

# Environment variables
DATABASE_URL = os.getenv("DATABASE_URL")
REDIS_URL = os.getenv("REDIS_URL")
SECRET_KEY = os.getenv("SECRET_KEY")
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")

if not all([DATABASE_URL, REDIS_URL, SECRET_KEY]):
    raise ValueError("Missing required environment variables: DATABASE_URL, REDIS_URL, SECRET_KEY")

# Global SessionManager (initialized in lifespan)
session_manager: SessionManager = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler to initialize and close resources.
    """
    global session_manager
    # Startup
    session_manager = SessionManager(REDIS_URL)
    await register_tortoise(
        app,
        db_url=DATABASE_URL,
        modules={"models": ["app.models"]},
        generate_schemas=False,  # We'll handle migrations separately
        add_exception_handlers=True,
    )
    yield
    # Shutdown
    if session_manager:
        await session_manager.close()

app = FastAPI(title="Assignment 2 Auth API", lifespan=lifespan)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware to load session from cookie
@app.middleware("http")
async def session_middleware(request: Request, call_next):
    """
    Middleware to load session from session_id cookie and attach to request.state.
    """
    session_id = request.cookies.get("session_id")
    if session_id:
        session_data = await session_manager.get_session(session_id)
        if session_data:
            request.state.session = session_data
            return await call_next(request)
    request.state.session = None
    response = await call_next(request)
    # Ensure session_id cookie is set if needed (handled in endpoints)
    return response

# Pydantic models for requests
class SignupRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ChangePasswordRequest(BaseModel):
    old_password: str
    new_password: str
    csrf_token: str

# Auth endpoints
@app.post("/api/auth/signup")
async def signup(request: SignupRequest, response: Response):
    """
    Signup endpoint: create user and session.
    """
    # Check if user exists
    existing_user = await User.get_by_email(request.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user
    user = User(
        email=request.email,
        hashed_password=get_password_hash(request.password)
    )
    await user.save()

    # Create session
    session_id = await session_manager.create_session(str(user.id))

    # Generate initial CSRF token
    csrf_token = await session_manager.generate_csrf_token(session_id)

    # Set cookie
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=False,  # Set to True in production
        samesite="lax",
        max_age=SESSION_TTL
    )

    return {
        "user": {"id": str(user.id), "email": user.email, "role": user.role},
        "csrf_token": csrf_token
    }

@app.post("/api/auth/login")
async def login(request: LoginRequest, response: Response):
    """
    Login endpoint: validate credentials and create session.
    """
    user = await User.get_by_email(request.email)
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account inactive")

    # Create session
    session_id = await session_manager.create_session(str(user.id))

    # Generate CSRF token
    csrf_token = await session_manager.generate_csrf_token(session_id)

    # Set cookie
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=SESSION_TTL
    )

    return {
        "user": {"id": str(user.id), "email": user.email, "role": user.role},
        "csrf_token": csrf_token
    }

@app.post("/api/auth/logout")
async def logout(response: Response, current_session: dict = Depends(get_current_session)):
    """
    Logout endpoint: delete session and clear cookie.
    """
    if current_session:
        session_id = current_session["session_id"]
        await session_manager.delete_session(session_id)

    response.set_cookie(
        key="session_id",
        value="",
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=-1  # Expire cookie
    )

    return {"message": "Logged out successfully"}

@app.get("/api/auth/me")
async def get_me(current_session: dict = Depends(require_auth)):
    """
    Get current user info.
    """
    user_id = current_session["user_id"]
    user = await User.get(id=user_id)

    # Generate or return a CSRF token if needed
    session_id = current_session["session_id"]
    if not current_session.get("csrf_token"):
        csrf_token = await session_manager.generate_csrf_token(session_id)
    else:
        csrf_token = current_session.get("csrf_token")

    return {
        "user": {"id": str(user.id), "email": user.email, "role": user.role},
        "csrf_token": csrf_token
    }

@app.post("/api/auth/change-password")
async def change_password(
    request: ChangePasswordRequest,
    response: Response,
    current_session: dict = Depends(require_auth)
):
    """
    Change password endpoint: CSRF protected, invalidate other sessions.
    """
    user_id = current_session["user_id"]
    user = await User.get(id=user_id)

    # Validate old password
    if not verify_password(request.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid old password")

    # Validate CSRF token
    session_id = current_session["session_id"]
    if not await session_manager.validate_csrf_token(session_id, request.csrf_token):
        raise HTTPException(status_code=400, detail="Invalid CSRF token")

    # Update password
    user.full_hash_password(request.new_password)
    await user.save()

    # Invalidate other sessions
    await session_manager.invalidate_other_sessions(user_id, session_id)

    # Generate new CSRF token
    new_csrf_token = await session_manager.generate_csrf_token(session_id)

    return {
        "message": "Password changed successfully",
        "csrf_token": new_csrf_token
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint.
    """
    return {"status": "healthy"}