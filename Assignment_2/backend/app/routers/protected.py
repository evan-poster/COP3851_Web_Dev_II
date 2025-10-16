# Protected Resources
# Endpoint	Access	Description
# /api/private/profile	Authenticated users	Returns protected content.
# /api/admin/stats

from fastapi import APIRouter, Depends
from starlette.responses import JSONResponse

from backend.context import UserCtx
from backend.dependencies import get_current_user, get_admin

router = APIRouter(
    prefix="/api",
    tags=["protected"],
)

@router.get("/private/profile")
async def private_profile(ctx: UserCtx = Depends(get_current_user)):
    return {
        "fname": ctx.user.fname,
        "lname": ctx.user.lname,
        "username": ctx.user.username,
        "email": ctx.user.email
    }

@router.get("/admin/stats")
async def admin_stats(admin_ctx = Depends(get_admin)):
    # Basic stats, no real admin role implemented
    return {"stats": {"total_users": 0, "total_posts": 0}}