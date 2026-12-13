from app.core.rate_limit import parse_retry_after, backoff_delay, should_retry
def test_retry_after_seconds(): assert parse_retry_after("120") == 120.0
def test_retry_after_none(): assert parse_retry_after(None) is None
def test_should_retry_429_only():
    assert should_retry(429) and should_retry(503) and not should_retry(401) and not should_retry(400) and not should_retry(404)
def test_backoff_grows_and_caps():
    assert backoff_delay(0) < backoff_delay(5) <= 61.0
