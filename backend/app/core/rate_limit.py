"""Rate-limit helpers. No quota values are invented here.

- parse_retry_after: honour Retry-After (seconds or HTTP date).
- backoff_delay: exponential backoff with jitter, capped.
- should_retry: retry only 429 / 5xx; never retry 400/401/403/404 (permanent).
"""
import random, time
from email.utils import parsedate_to_datetime
from datetime import datetime, timezone

def parse_retry_after(value: str | None) -> float | None:
    if not value:
        return None
    value = value.strip()
    if value.isdigit():
        return float(value)
    try:
        dt = parsedate_to_datetime(value)
        return max(0.0, (dt - datetime.now(timezone.utc)).total_seconds())
    except Exception:
        return None

def backoff_delay(attempt: int, base: float = 1.0, cap: float = 60.0) -> float:
    return min(cap, base * (2 ** attempt)) + random.uniform(0, 1)

RETRYABLE = {429, 500, 502, 503, 504}
def should_retry(status: int) -> bool:
    return status in RETRYABLE
