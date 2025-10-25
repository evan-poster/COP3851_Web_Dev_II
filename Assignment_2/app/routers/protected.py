from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies.auth import require_admin, require_auth
from app.models.user import User

router = APIRouter(tags=["protected"])


@router.get("/api/private/profile")
async def get_profile(user: Annotated[User, Depends(require_auth)]):
    """
    Protected endpoint - requires authentication.
    
    Returns user profile information.
    """
    return {
        "message": "This is your private profile",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "role": user.role.value,
            "created_at": user.created_at.isoformat()
        }
    }


@router.get("/api/admin/stats")
async def get_admin_stats(user: Annotated[User, Depends(require_admin)]):
    """
    Admin-only endpoint - requires admin role.
    
    Returns dummy admin statistics.
    """
    # Get total user count
    total_users = await User.all().count()
    active_users = await User.filter(is_active=True).count()
    admin_users = await User.filter(role="admin").count()
    
    return {
        "message": "Admin statistics",
        "stats": {
            "total_users": total_users,
            "active_users": active_users,
            "admin_users": admin_users
        },
        "admin": {
            "id": str(user.id),
            "email": user.email
        }
    }