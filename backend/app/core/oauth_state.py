"""OAuth state validation: HMAC-signed, time-limited state tokens.

Prevents CSRF on the OAuth callback. No state is trusted unless its HMAC
verifies and it has not expired (10 minutes)."""
import base64, hashlib, hmac, json, time
from app.core.config import get_settings
_STATE_TTL = 600

def create_oauth_state(platform: str, user_id: str) -> str:
    payload = {"platform": platform, "user_id": user_id, "exp": int(time.time()) + _STATE_TTL}
    raw = json.dumps(payload, sort_keys=True).encode()
    sig = hmac.new(get_settings().app_secret_key.encode(), raw, hashlib.sha256).hexdigest()
    return base64.urlsafe_b64encode(raw).decode() + "." + sig

def validate_oauth_state(state: str, platform: str) -> str | None:
    """Return user_id if valid, else None."""
    try:
        raw_b64, sig = state.rsplit(".", 1)
        raw = base64.urlsafe_b64decode(raw_b64.encode())
        expected = hmac.new(get_settings().app_secret_key.encode(), raw, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        payload = json.loads(raw)
        if payload.get("platform") != platform or payload.get("exp", 0) < time.time():
            return None
        return payload["user_id"]
    except Exception:
        return None
