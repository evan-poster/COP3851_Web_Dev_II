import bcrypt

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
    # Encode to bytes and truncate to bcrypt's 72-byte limit
    password_bytes = password.encode('utf-8')[:MAX_PASSWORD_LENGTH]
    # Hash with bcrypt
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against
        
    Returns:
        True if password matches, False otherwise
    """
    # Encode to bytes and truncate to bcrypt's 72-byte limit
    password_bytes = plain_password.encode('utf-8')[:MAX_PASSWORD_LENGTH]
    hashed_bytes = hashed_password.encode('utf-8')
    return bcrypt.checkpw(password_bytes, hashed_bytes)