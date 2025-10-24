import json
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import aioredis

# Redis TTL for sessions: 7 days
SESSION_TTL = 604800  # 7 * 24 * 60 * 60

class SessionManager:
    """
    Manages sessions stored in Redis as JSON with TTL.
    Each session contains: session_id, user_id (nullable), created_at, last_seen_at, csrf_tokens (list).
    """
    def __init__(self, redis_url: str):
        self.redis = aioredis.from_url(redis_url)
        self.redis_key_prefix = "session:"

    async def create_session(self, user_id: Optional[str] = None) -> str:
        """
        Create a new session and store it in Redis.
        Returns the session_id.
        """
        session_id = str(uuid.uuid4())
        session_data = {
            "session_id": session_id,
            "user_id": user_id,
            "created_at": datetime.utcnow().isoformat(),
            "last_seen_at": datetime.utcnow().isoformat(),
            "csrf_tokens": []
        }
        key = self.redis_key_prefix + session_id
        await self.redis.set(key, json.dumps(session_data), ex=SESSION_TTL)
        # Track session for user if logged in
        if user_id:
            user_sessions_key = f"user_sessions:{user_id}"
            await self.redis.sadd(user_sessions_key, session_id)
        return session_id

    async def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data from Redis.
        Updates last_seen_at and extends TTL on access.
        """
        key = self.redis_key_prefix + session_id
        data = await self.redis.get(key)
        if data:
            session_data = json.loads(data)
            # Update last_seen_at and extend TTL
            session_data["last_seen_at"] = datetime.utcnow().isoformat()
            await self.redis.set(key, json.dumps(session_data), ex=SESSION_TTL)
            return session_data
        return None

    async def delete_session(self, session_id: str) -> bool:
        """
        Delete a session from Redis.
        """
        # Get session to remove from user_sessions if applicable
        session_data = await self.get_session(session_id)
        if session_data and session_data.get("user_id"):
            user_sessions_key = f"user_sessions:{session_data['user_id']}"
            await self.redis.srem(user_sessions_key, session_id)
        key = self.redis_key_prefix + session_id
        deleted = await self.redis.delete(key)
        return deleted > 0

    async def update_last_seen(self, session_id: str) -> bool:
        """
        Update last_seen_at and extend TTL for an existing session.
        """
        session = await self.get_session(session_id)
        if session:
            session["last_seen_at"] = datetime.utcnow().isoformat()
            key = self.redis_key_prefix + session_id
            await self.redis.set(key, json.dumps(session), ex=SESSION_TTL)
            return True
        return False

    async def generate_csrf_token(self, session_id: str) -> str:
        """
        Generate a new unpredictable CSRF token and add it to the session.
        """
        token = secrets.token_urlsafe(32)
        session = await self.get_session(session_id)
        if session:
            session["csrf_tokens"].append(token)
            key = self.redis_key_prefix + session_id
            await self.redis.set(key, json.dumps(session), ex=SESSION_TTL)
            return token
        raise ValueError("Session not found")

    async def validate_csrf_token(self, session_id: str, token: str) -> bool:
        """
        Validate a CSRF token against the session and remove it after use (rotation).
        """
        session = await self.get_session(session_id)
        if session and token in session["csrf_tokens"]:
            session["csrf_tokens"].remove(token)
            key = self.redis_key_prefix + session_id
            await self.redis.set(key, json.dumps(session), ex=SESSION_TTL)
            return True
        return False

    async def close(self):
        """
        Close the Redis connection.
        """
        await self.redis.close()

    async def invalidate_other_sessions(self, user_id: str, current_session_id: str) -> None:
        """
        Invalidate all sessions for a user except the current one.
        """
        user_sessions_key = f"user_sessions:{user_id}"
        session_ids = await self.redis.smembers(user_sessions_key)
        for sid in session_ids:
            sid_str = sid.decode('utf-8') if isinstance(sid, bytes) else sid
            if sid_str != current_session_id:
                await self.delete_session(sid_str)