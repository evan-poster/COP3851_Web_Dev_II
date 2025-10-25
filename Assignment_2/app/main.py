from contextlib import asynccontextmanager

import redis.asyncio as redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tortoise.contrib.fastapi import RegisterTortoise

from app.config import settings
from app.middleware.session import SessionMiddleware
from app.routers import auth, protected
from app.services.session import SessionManager


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    
    Initializes Redis and Tortoise ORM on startup,
    cleans up on shutdown.
    """
    # Initialize Redis
    redis_client = redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True
    )
    
    # Create SessionManager and store in app state
    app.state.session_manager = SessionManager(redis_client)
    
    # Initialize Tortoise ORM
    async with RegisterTortoise(
        app,
        db_url=settings.database_url,
        modules={"models": ["app.models.user"]},
        generate_schemas=True,  # Create tables if they don't exist
        add_exception_handlers=True,
    ):
        yield
    
    # Cleanup
    await redis_client.close()


# Create FastAPI app
app = FastAPI(
    title="FastAPI Auth API",
    description="Authentication API with Tortoise ORM, Redis sessions, and CSRF protection",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-CSRF-Token"],
)

# Add session middleware
app.add_middleware(SessionMiddleware)

# Include routers
app.include_router(auth.router)
app.include_router(protected.router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "FastAPI Authentication API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}