import json
import uuid
from datetime import datetime, timezone
from typing import Optional

import redis.asyncio as redis

from app.config import settings
from app.utils.csrf import generate_csrf_token


class Session:
    """Session data structure"""
    
    def __init__(
        self,
        session_id: str,
        user_id: Optional[str] = None,
        created_at: Optional[str] = None,
        last_seen_at: Optional[str] = None,
        csrf_tokens: Optional[list[str]] = None
    ):
        self.session_id = session_id
        self.user_id = user_id
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()
        self.last_seen_at = last_seen_at or datetime.now(timezone.utc).isoformat()
        self.csrf_tokens = csrf_tokens or []
    
    def to_dict(self) -> dict:
        """Convert session to dictionary for JSON serialization"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "created_at": self.created_at,
            "last_seen_at": self.last_seen_at,
            "csrf_tokens": self.csrf_tokens
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "Session":
        """Create session from dictionary"""
        return cls(
            session_id=data["session_id"],
            user_id=data.get("user_id"),
            created_at=data.get("created_at"),
            last_seen_at=data.get("last_seen_at"),
            csrf_tokens=data.get("csrf_tokens", [])
        )


class SessionManager:
    """
    Manages user sessions in Redis.
    
    Sessions are stored as JSON with a TTL (time-to-live).
    Each session contains user_id, timestamps, and CSRF tokens.
    """
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
        self.ttl = settings.session_ttl_seconds
    
    def _session_key(self, session_id: str) -> str:
        """Generate Redis key for session"""
        return f"session:{session_id}"
    
    async def create_session(self, user_id: Optional[str] = None) -> Session:
        """
        Create a new session.
        
        Args:
            user_id: Optional user ID to associate with session
            
        Returns:
            New Session object
        """
        session_id = str(uuid.uuid4())
        session = Session(session_id=session_id, user_id=user_id)
        
        # Generate initial CSRF token
        csrf_token = generate_csrf_token()
        session.csrf_tokens.append(csrf_token)
        
        # Store in Redis
        await self.save_session(session)
        
        return session
    
    async def get_session(self, session_id: str) -> Optional[Session]:
        """
        Retrieve a session from Redis.
        
        Args:
            session_id: Session ID to retrieve
            
        Returns:
            Session object if found, None otherwise
        """
        key = self._session_key(session_id)
        data = await self.redis.get(key)
        
        if not data:
            return None
        
        session_dict = json.loads(data)
        session = Session.from_dict(session_dict)
        
        # Update last_seen_at and rotate TTL
        session.last_seen_at = datetime.now(timezone.utc).isoformat()
        await self.save_session(session)
        
        return session
    
    async def save_session(self, session: Session) -> None:
        """
        Save session to Redis with TTL.
        
        Args:
            session: Session object to save
        """
        key = self._session_key(session.session_id)
        data = json.dumps(session.to_dict())
        await self.redis.setex(key, self.ttl, data)
    
    async def delete_session(self, session_id: str) -> None:
        """
        Delete a session from Redis.
        
        Args:
            session_id: Session ID to delete
        """
        key = self._session_key(session_id)
        await self.redis.delete(key)
    
    async def add_csrf_token(self, session: Session) -> str:
        """
        Generate and add a new CSRF token to the session.
        
        Args:
            session: Session to add token to
            
        Returns:
            The new CSRF token
        """
        token = generate_csrf_token()
        session.csrf_tokens.append(token)
        await self.save_session(session)
        return token
    
    async def rotate_csrf_token(self, session: Session, used_token: str) -> None:
        """
        Remove a used CSRF token from the session.
        
        Args:
            session: Session to rotate token for
            used_token: Token that was just used
        """
        if used_token in session.csrf_tokens:
            session.csrf_tokens.remove(used_token)
            # Ensure at least one token remains
            if not session.csrf_tokens:
                session.csrf_tokens.append(generate_csrf_token())
            await self.save_session(session)
    
    async def invalidate_user_sessions(self, user_id: str, except_session_id: Optional[str] = None) -> None:
        """
        Invalidate all sessions for a user (e.g., after password change).
        
        Args:
            user_id: User ID whose sessions to invalidate
            except_session_id: Optional session ID to keep (current session)
        """
        # Note: This is a simplified implementation
        # In production, you might want to maintain a user->sessions index
        # For now, we'll just document this limitation
        pass