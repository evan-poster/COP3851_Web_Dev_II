from fastapi import Depends, HTTPException
from starlette.requests import Request
from tortoise.exceptions import DoesNotExist

from backend.redis import RedisAdapter
from backend.session import SessionManager, Session
from backend.app.models import User
from backend.config import SESSION_COOKIE
from backend.context import UserCtx, AdminCtx


def get_kv_store(request: Request) -> RedisAdapter:
    return request.app.state.kv_store


def get_session_manager(request: Request) -> SessionManager:
    return request.app.state.session_manager


async def get_session(
    request: Request, session_manager: SessionManager = Depends(get_session_manager)
) -> Session | None:
    session_id = request.cookies.get(SESSION_COOKIE)
    if not session_id:
        return None
    session = await session_manager.get_session(session_id)
    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")
    return session


async def get_current_user(session: Session = Depends(get_session)) -> UserCtx:
    if not session or not session.user_id:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        user = await User.get(user_id=session.user_id)
        return UserCtx(user, session)
    except DoesNotExist:
        raise HTTPException(status_code=401, detail="User not found")


async def get_admin(ctx: UserCtx = Depends(get_current_user)) -> AdminCtx:
    # No admin role implemented, allow all authenticated users for basic stats
    return AdminCtx(ctx.user, ctx.session)