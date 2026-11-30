"""
Authentication Dependencies for FastAPI Endpoints.
Extracts and validates JWT Bearer tokens to identify authenticated users.
"""
from typing import Optional, Dict, Any
from fastapi import Header, HTTPException, status
from .auth_security import decode_access_token
from ..db.session import get_user_by_id

async def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    """Requires valid Bearer token. Raises 401 if missing, invalid, or expired."""
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format. Expected 'Bearer <token>'.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = parts[1]
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or invalid token. Please log in again.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = int(payload.get("sub", 0))
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

async def get_optional_user(authorization: Optional[str] = Header(None)) -> Optional[Dict[str, Any]]:
    """Optional authentication: returns user dict if valid token provided, else None."""
    if not authorization:
        return None
    try:
        parts = authorization.split()
        if len(parts) == 2 and parts[0].lower() == "bearer":
            payload = decode_access_token(parts[1])
            if payload:
                user_id = int(payload.get("sub", 0))
                return get_user_by_id(user_id)
    except Exception:
        pass
    return None
