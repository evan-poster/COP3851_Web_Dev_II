from passlib.context import CryptContext

# bcrypt context for password hashing
# Note: bcrypt has a 72-byte limit, passwords should be truncated or rejected if longer
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Maximum password length (bcrypt limit is 72 bytes)
MAX_PASSWORD_LENGTH = 72


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password string
        
    Note:
        bcrypt truncates passwords after 72 bytes. This function enforces
        the limit by truncating the password before hashing.
    """
    # Truncate to bcrypt's 72-byte limit
    truncated = password[:MAX_PASSWORD_LENGTH]
    return pwd_context.hash(truncated)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    # Truncate to bcrypt's 72-byte limit
    truncated = plain_password[:MAX_PASSWORD_LENGTH]
    return pwd_context.verify(truncated, hashed_password)