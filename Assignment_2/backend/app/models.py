from tortoise import Model, fields
from tortoise.contrib.postgres.fields import UUIDField
from passlib.context import CryptContext
from typing import Optional
import secrets
import uuid

# Password hashing utility using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    Hash a password using bcrypt.
    Enforces bcrypt's 72-byte limit by rejecting longer passwords.
    """
    if len(password.encode('utf-8')) > 72:
        raise ValueError("Password exceeds 72 bytes; bcrypt limitation.")
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    """
    return pwd_context.verify(plain_password, hashed_password)

class User(Model):
    """
    User model for authentication.
    """
    id = UUIDField(primary_key=True, default=uuid.uuid4)
    email = fields.CharField(max_length=255, unique=True)
    hashed_password = fields.CharField(max_length=128)
    is_active = fields.BooleanField(default=True)
    role = fields.CharField(
        max_length=10,
        choices=[('user', 'User'), ('admin', 'Admin')],
        default='user'
    )
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        table = "users"

    def full_hash_password(self, password: str):
        """
        Set the hashed password for the user.
        """
        self.hashed_password = get_password_hash(password)

    @classmethod
    async def get_by_email(cls, email: str) -> Optional['User']:
        """
        Retrieve user by email.
        """
        return await cls.filter(email=email).first()