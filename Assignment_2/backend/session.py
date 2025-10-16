import json
import secrets
import uuid
from datetime import datetime, timezone

class CSRFToken:
    def __init__(self, session_id, ttl=3600):
        self.session_id = session_id
        self.ttl = 3600
    
    def generate(self):
        return secrets.token_urlsafe(32)
    
    def verify(self, token):
        # Basic verification for URL-safe token of 32 bytes (43 chars)
        return len(token) == 43 and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-' for c in token)

class Session:
    def __init__(self, sid: str, data: dict):
        self.id = sid
        self._data = data

    @property
    def user_id(self):
        return self._data.get("user_id")

    @property
    def csrf_tokens(self):
        return self._data.setdefault("csrf_tokens", [])

    def to_json(self):
        return json.dumps(self._data)

    async def generate_csrf(self, session_manager):
        token = secrets.token_urlsafe(32)
        self.csrf_tokens.append(token)
        await session_manager.save_session(self)
        return token

    async def verify_csrf(self, token, session_manager):
        if token in self.csrf_tokens:
            self.csrf_tokens.remove(token)
            await session_manager.save_session(self)
            return True
        return False

class SessionManager:
    def __init__(self, redis, ttl=604800):
        self.redis = redis
        self.ttl = ttl

    async def create_session(self, user_id=None):
        sid = "session:" + str(uuid.uuid4())
        data = {"user_id": str(user_id) if user_id else None, "created_at": datetime.now(timezone.utc).isoformat(), "csrf_tokens": []}
        await self.redis.set(sid, json.dumps(data), ex=self.ttl)
        return Session(sid, data)

    async def get_session(self, sid):
        raw = await self.redis.get(sid)
        if not raw:
            return None
        data = json.loads(raw)
        return Session(sid, data)

    async def save_session(self, session: Session):
        await self.redis.set(session.id, session.to_json(), ex=self.ttl)

    async def delete_session(self, sid):
        await self.redis.delete(sid)

