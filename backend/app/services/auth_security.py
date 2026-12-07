"""
Cryptographic Security & Authentication Utilities for KuralAI
Provides password hashing (PBKDF2-HMAC-SHA256) and JWT token creation/verification.
"""
import os
import hashlib
import hmac
import time
import datetime
import secrets
from typing import Optional, Dict, Any
import jwt

# Secret key for JWT signing; uses environment variable or auto-generates a persistent secret
from ..config import settings

SECRET_KEY = settings.JWT_SECRET_KEY

if len(SECRET_KEY) < 32:
    raise RuntimeError(
        "JWT_SECRET_KEY must be configured with a secure secret of at least 32 characters."
    )
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_SECONDS = 60 * 60 * 24 * 7  # 7 days

def hash_password(password: str) -> str:
    """Hashes a password with a random 16-byte salt using PBKDF2-HMAC-SHA256."""
    salt = secrets.token_bytes(16)
    iterations = 200000
    pwd_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2:sha256:{iterations}${salt.hex()}${pwd_hash.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifies a plain-text password against a stored hashed password."""
    try:
        method, salt_hex, hash_hex = hashed_password.split("$")
        algo_info = method.split(":")
        iterations = int(algo_info[2])
        salt = bytes.fromhex(salt_hex)
        expected_hash = bytes.fromhex(hash_hex)
        actual_hash = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual_hash, expected_hash)
    except Exception:
        return False

def create_access_token(
    user_id: int,
    email: str,
    name: str = "",
    expires_delta: Optional[datetime.timedelta] = None
) -> str:
    """Generates a signed JWT access token."""
    now = int(time.time())
    expire_seconds = int(expires_delta.total_seconds()) if expires_delta else ACCESS_TOKEN_EXPIRE_SECONDS
    payload = {
        "sub": str(user_id),
        "email": email,
        "name": name,
        "iat": now,
        "exp": now + expire_seconds
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decodes and validates a JWT token. Returns payload dict or None if invalid/expired."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except Exception:
        return None
