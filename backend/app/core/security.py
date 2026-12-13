"""Password hashing (PBKDF2, stdlib only -- no bcrypt dependency) + JWT auth."""
import hashlib, hmac, os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from app.core.config import get_settings

def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000)
    return f"pbkdf2_sha256$200000${salt}${dk.hex()}"

def verify_password(password: str, hashed: str) -> bool:
    try:
        _, _, salt, hexdk = hashed.split("$")
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000)
        return hmac.compare_digest(dk.hex(), hexdk)
    except Exception:
        return False

def create_access_token(user_id: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": user_id, "iat": now, "exp": now + timedelta(hours=12)}
    return jwt.encode(payload, get_settings().app_secret_key, algorithm="HS256")

def decode_access_token(token: str) -> str | None:
    try:
        return jwt.decode(token, get_settings().app_secret_key, algorithms=["HS256"])["sub"]
    except Exception:
        return None
