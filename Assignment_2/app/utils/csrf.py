import secrets


def generate_csrf_token() -> str:
    """
    Generate a cryptographically secure CSRF token.
    
    Returns:
        A random 32-byte hex string (64 characters)
    """
    return secrets.token_hex(32)


def validate_csrf_token(token: str, valid_tokens: list[str]) -> bool:
    """
    Validate a CSRF token against a list of valid tokens.
    
    Args:
        token: The token to validate
        valid_tokens: List of valid tokens for the session
        
    Returns:
        True if token is valid, False otherwise
    """
    if not token or not valid_tokens:
        return False
    
    # Use constant-time comparison to prevent timing attacks
    return any(secrets.compare_digest(token, valid_token) for valid_token in valid_tokens)