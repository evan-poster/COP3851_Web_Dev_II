from enum import Enum
from tortoise import fields
from tortoise.models import Model


class UserRole(str, Enum):
    """User role enumeration"""
    USER = "user"
    ADMIN = "admin"


class User(Model):
    """
    User model with authentication fields.
    
    Fields:
        id: UUID primary key
        email: Unique email address
        hashed_password: bcrypt hashed password
        is_active: Account active status
        role: User role (user or admin)
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    
    id = fields.UUIDField(pk=True)
    email = fields.CharField(max_length=255, unique=True, index=True)
    hashed_password = fields.CharField(max_length=255)
    is_active = fields.BooleanField(default=True)
    role = fields.CharEnumField(UserRole, default=UserRole.USER)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    class Meta:
        table = "users"
    
    def __str__(self) -> str:
        return f"User(email={self.email}, role={self.role})"