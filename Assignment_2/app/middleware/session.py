from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.services.session import SessionManager


class SessionMiddleware(BaseHTTPMiddleware):
    """
    Middleware to load session from cookie into request.state.
    
    This middleware:
    1. Reads the session_id from cookies
    2. Loads the session from Redis via SessionManager
    3. Stores the session in request.state.session for use in routes
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Get session manager from app state
        session_manager: SessionManager = request.app.state.session_manager
        
        # Try to load session from cookie
        session_id = request.cookies.get("session_id")
        session = None
        
        if session_id:
            session = await session_manager.get_session(session_id)
        
        # Store session in request state (None if not found)
        request.state.session = session
        
        # Process request
        response = await call_next(request)
        
        return response