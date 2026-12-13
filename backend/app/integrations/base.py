"""Shared transport + token handling for the official platform adapters.

Honesty rules enforced here:
- No adapter ever reports success without a provider response.
- A missing credential / missing account token raises NotConfigured (HTTP 501
  at the router), never a fabricated result.
- Rate limits: Retry-After is honoured, 429/5xx retry with exponential
  backoff + jitter, 4xx (except 429) are permanent and never retried.
- Quota units are recorded ONLY when the provider reports them (YouTube
  quota costs below are the documented per-call costs from the YouTube Data
  API quota docs — re-check them in docs/oauth-setup.md before relying on
  them; nothing else is hardcoded).

Proxy note (this VM): the egress proxy env vars (HTTP_PROXY etc.) are
malformed for httpx (``Invalid port: ':1]'`` — the proxy host carries a
non-numeric port suffix). _http_client() therefore validates the proxy URL
first and only uses it when it parses cleanly; otherwise it connects
directly with trust_env=False.
"""
import os
import time
from datetime import datetime, timezone, timedelta
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings
from app.core.crypto import decrypt_token, encrypt_token
from app.core.rate_limit import backoff_delay, parse_retry_after, should_retry
from app import models


class NotConfigured(Exception):
    """Provider credentials or a stored account token are missing."""


class ProviderError(Exception):
    def __init__(self, message, http_status=None, retry_after=None):
        super().__init__(message)
        self.http_status = http_status
        self.retry_after = retry_after


def _valid_proxy():
    for var in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        raw = os.environ.get(var)
        if not raw:
            continue
        try:
            p = urlparse(raw)
            if p.scheme in ("http", "https") and p.hostname:
                if p.port is None or isinstance(p.port, int):
                    return raw
        except ValueError:
            continue
    return None


def _http_client(timeout=30.0):
    proxy = _valid_proxy()
    if proxy:
        return httpx.Client(timeout=timeout)
    return httpx.Client(proxy=None, trust_env=False, timeout=timeout)


def request_with_retry(method, url, *, params=None, json=None, data=None,
                       headers=None, files=None, timeout=30.0, max_attempts=3):
    """One provider call with Retry-After + backoff. Returns httpx.Response.
    Raises ProviderError on HTTP errors (after retries for 429/5xx)."""
    client = _http_client(timeout=timeout)
    attempt = 0
    while True:
        try:
            resp = client.request(method, url, params=params, json=json,
                                  data=data, headers=headers, files=files)
        except httpx.HTTPError as e:
            if attempt + 1 >= max_attempts:
                raise ProviderError(f"provider request failed: {e}")
            time.sleep(backoff_delay(attempt))
            attempt += 1
            continue
        if resp.status_code == 429 or (500 <= resp.status_code <= 599):
            if attempt + 1 >= max_attempts or not should_retry(resp.status_code):
                raise ProviderError(f"provider returned HTTP {resp.status_code}: {resp.text[:300]}",
                                    http_status=resp.status_code,
                                    retry_after=parse_retry_after(resp.headers.get("Retry-After")))
            wait = parse_retry_after(resp.headers.get("Retry-After")) or backoff_delay(attempt)
            time.sleep(wait)
            attempt += 1
            continue
        if resp.status_code >= 400:
            raise ProviderError(f"provider returned HTTP {resp.status_code}: {resp.text[:300]}",
                                http_status=resp.status_code)
        return resp


def get_token(db, account):
    token = db.query(models.OAuthToken).filter(
        models.OAuthToken.account_id == account.id).first()
    if not token:
        raise NotConfigured(f"no stored token for {account.platform} account {account.id}")
    return token


def _refresh_token_for(platform, refresh_token):
    s = get_settings()
    if platform == "youtube":
        return ("https://oauth2.googleapis.com/token", {
            "client_id": s.google_client_id, "client_secret": s.google_client_secret,
            "refresh_token": refresh_token, "grant_type": "refresh_token"})
    if platform in ("instagram", "facebook"):
        # Long-lived Meta token exchange (60 days); requires the app secret.
        return ("https://graph.facebook.com/v21.0/oauth/access_token", {
            "grant_type": "fb_exchange_token", "client_id": s.meta_app_id,
            "client_secret": s.meta_app_secret, "fb_exchange_token": refresh_token})
    if platform == "x":
        return ("https://api.x.com/2/oauth2/token", {
            "client_id": s.x_client_id, "client_secret": s.x_client_secret,
            "refresh_token": refresh_token, "grant_type": "refresh_token"})
    raise NotConfigured(f"token refresh not supported for {platform}")


def refresh_access_token(db, account):
    """Exchange a stored refresh token for a fresh access token.

    Returns the new access token, or raises NotConfigured (no refresh token
    stored) / ProviderError (provider refused). The new token is encrypted
    and stored; the old one is never logged."""
    token = get_token(db, account)
    if not token.refresh_token_encrypted:
        raise NotConfigured(f"no refresh token stored for {account.platform} account {account.id}; reconnect the account")
    url, payload = _refresh_token_for(account.platform, decrypt_token(token.refresh_token_encrypted))
    resp = request_with_retry("POST", url, data=payload, timeout=15.0)
    data = resp.json()
    if "access_token" not in data:
        raise ProviderError(f"token refresh failed: {str(data)[:300]}")
    token.access_token_encrypted = encrypt_token(data["access_token"])
    if data.get("refresh_token"):
        token.refresh_token_encrypted = encrypt_token(data["refresh_token"])
    if data.get("expires_in"):
        token.expires_at = datetime.now(timezone.utc) + timedelta(seconds=int(data["expires_in"]))
    db.commit()
    return data["access_token"]


def access_token(db, account):
    """Valid access token for an account, refreshing it when expired."""
    token = get_token(db, account)
    if token.expires_at and token.expires_at <= datetime.now(timezone.utc):
        return refresh_access_token(db, account)
    return decrypt_token(token.access_token_encrypted)


def log_usage(db, user_id, platform, endpoint, http_status, quota_units=None, duration_ms=None):
    db.add(models.ApiUsageLog(user_id=user_id, platform=platform, endpoint=endpoint,
                              http_status=http_status, quota_units_used=quota_units,
                              duration_ms=duration_ms))
    db.commit()
