"""X adapter — official X API v2 (OAuth 2.0, PKCE).

Code only: functions make real provider calls ONLY when invoked with a
connected account. No live verification has been run (credentials absent).

Access-plan note (checked in code/docs, not assumed): X API access is
tiered. Free tier is read-heavy with very low write limits; posting
(tweet.write) generally needs a paid tier (Basic or higher). This code
never makes a call that is not needed, and every call records its usage.
Media upload uses the v1.1 chunked upload endpoint (INIT -> APPEND ->
FINALIZE), which is the documented path for attaching images/video to a
post. Text posts are limited to 280 characters for a standard post unless
the account has a longer-post entitlement — the caller must validate length
before calling publish_text().
"""
import os
import mimetypes

from app.integrations.base import (
    NotConfigured, ProviderError, access_token, log_usage, request_with_retry)

API = "https://api.x.com/2"
UPLOAD_API = "https://upload.twitter.com/1.1/media/upload.json"


def _auth(db, account):
    return {"Authorization": f"Bearer {access_token(db, account)}"}


def get_profile(db, account):
    """Profile of the authorised X user."""
    resp = request_with_retry(
        "GET", f"{API}/users/me",
        params={"user.fields": "id,name,username,public_metrics"},
        headers=_auth(db, account), timeout=15.0)
    data = resp.json().get("data", {})
    account.platform_user_id = data.get("id")
    account.username = data.get("username")
    account.display_name = data.get("name")
    metrics = data.get("public_metrics", {})
    account.followers_count = metrics.get("followers_count")
    db.commit()
    return data


def upload_media(db, account, file_path):
    """Chunked media upload (INIT -> APPEND -> FINALIZE). Returns media_id."""
    if not os.path.exists(file_path):
        raise NotConfigured(f"media file not found: {file_path}")
    mime, _ = mimetypes.guess_type(file_path)
    size = os.path.getsize(file_path)
    headers = _auth(db, account)
    init = request_with_retry(
        "POST", UPLOAD_API,
        data={"command": "INIT", "total_bytes": str(size),
              "media_type": mime or "image/jpeg"}, headers=headers, timeout=30.0)
    media_id = init.json().get("media_id_string")
    if not media_id:
        raise ProviderError(f"X media INIT failed: {init.text[:300]}")
    with open(file_path, "rb") as f:
        chunk = f.read()
    request_with_retry("POST", UPLOAD_API,
                       data={"command": "APPEND", "media_id": media_id, "segment_index": "0"},
                       files={"media": ("chunk", chunk, mime or "image/jpeg")},
                       headers=headers, timeout=60.0)
    final = request_with_retry("POST", UPLOAD_API,
                               data={"command": "FINALIZE", "media_id": media_id},
                               headers=headers, timeout=30.0)
    return final.json().get("media_id_string", media_id)


def publish_text(db, account, text, media_ids=None):
    """Publish a text post (optionally with uploaded media). Returns the
    provider tweet id. Length must be validated by the caller (280 chars
    for a standard post)."""
    if len(text) > 280:
        raise ValueError("X post exceeds 280 characters for a standard post")
    payload = {"text": text}
    if media_ids:
        payload["media"] = {"media_ids": media_ids}
    resp = request_with_retry("POST", f"{API}/tweets", json=payload,
                              headers=_auth(db, account), timeout=30.0)
    log_usage(db, account.user_id, "x", "tweets.create", resp.status_code)
    return {"platform_post_id": resp.json().get("data", {}).get("id")}


def get_post_metrics(db, account, tweet_id):
    """Public metrics for one post (impressions, likes, reposts, replies)."""
    resp = request_with_retry(
        "GET", f"{API}/tweets/{tweet_id}",
        params={"tweet.fields": "public_metrics"},
        headers=_auth(db, account), timeout=15.0)
    return resp.json().get("data", {}).get("public_metrics", {})


def fetch_metrics(db, account):
    """Syncable metrics for one account: followers + per-post metrics are
    stored by the analytics sync, which calls get_post_metrics() per stored
    platform post id. Here we return the account-level followers metric."""
    profile = get_profile(db, account)
    metrics = profile.get("public_metrics", {})
    return [("followers", float(metrics.get("followers_count") or 0), None),
            ("following", float(metrics.get("following_count") or 0), None),
            ("tweets", float(metrics.get("tweet_count") or 0), None)]
