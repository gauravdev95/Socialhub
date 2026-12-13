"""YouTube adapter — official YouTube Data API v3 + YouTube Analytics API.

Code only: every function here makes a real provider call ONLY when invoked
with a connected account; nothing in this module is executed at import time
and no live verification has been run (blocked on credentials + the user's
hold on touching social accounts, 13 Dec 2026).

Quota (YouTube Data API v3, documented per-call costs — re-check the docs
before relying on them): channels.list = 1 unit, playlistItems.list = 1,
videos.list = 1, videos.insert (upload) = 1600, thumbnails.set = 50,
search.list = 100. Default daily quota is 10,000 units for a new project.
Uploads default to privacyStatus "private"; scheduled publication uses
status.publishAt with privacyStatus "private" and requires the publish time
to be in the future. Shorts are NEVER classified from a filename: a video
only qualifies as a Short if the provider reports it as one (duration <= 60 s
and vertical) — this code does not label anything a Short.
"""
import os
import mimetypes
from datetime import datetime, timezone

from app.integrations.base import (
    NotConfigured, ProviderError, access_token, log_usage, request_with_retry)
from app import models

DATA_API = "https://www.googleapis.com/youtube/v3"
ANALYTICS_API = "https://youtubeanalytics.googleapis.com/v2"
UPLOAD_API = "https://www.googleapis.com/upload/youtube/v3"
QUOTA = {"channels.list": 1, "playlistItems.list": 1, "videos.list": 1,
         "videos.insert": 1600, "thumbnails.set": 50, "search.list": 100}


def _auth(db, account):
    return {"Authorization": f"Bearer {access_token(db, account)}"}


def get_channel(db, account):
    """Channel info + statistics for the authorised channel (mine=true)."""
    resp = request_with_retry("GET", f"{DATA_API}/channels",
                              params={"part": "snippet,statistics", "mine": "true"},
                              headers=_auth(db, account))
    log_usage(db, account.user_id, "youtube", "channels.list", resp.status_code, QUOTA["channels.list"])
    items = resp.json().get("items", [])
    if not items:
        raise ProviderError("no YouTube channel found for this account")
    ch = items[0]
    account.platform_user_id = ch["id"]
    account.username = ch["snippet"].get("title")
    account.display_name = ch["snippet"].get("title")
    account.followers_count = int(ch["statistics"].get("subscriberCount", 0))
    db.commit()
    return {"channel_id": ch["id"], "title": ch["snippet"].get("title"),
            "description": ch["snippet"].get("description"),
            "subscribers": int(ch["statistics"].get("subscriberCount", 0)),
            "views": int(ch["statistics"].get("viewCount", 0)),
            "videos": int(ch["statistics"].get("videoCount", 0))}


def list_videos(db, account, max_results=25):
    """Videos on the authorised channel, via its uploads playlist."""
    ch = request_with_retry("GET", f"{DATA_API}/channels",
                            params={"part": "contentDetails", "mine": "true"},
                            headers=_auth(db, account)).json()
    items = ch.get("items", [])
    if not items:
        raise ProviderError("no YouTube channel found for this account")
    playlist = items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
    resp = request_with_retry("GET", f"{DATA_API}/playlistItems",
                              params={"part": "snippet,contentDetails", "playlistId": playlist,
                                      "maxResults": min(max_results, 50)},
                              headers=_auth(db, account))
    log_usage(db, account.user_id, "youtube", "playlistItems.list", resp.status_code, QUOTA["playlistItems.list"])
    return [{"video_id": it["contentDetails"]["videoId"],
             "title": it["snippet"].get("title"),
             "published_at": it["snippet"].get("publishedAt")} for it in resp.json().get("items", [])]


def video_analytics(db, account, video_id, start_date, end_date):
    """Per-video analytics (views, watch time, likes, comments, subscribers
    gained/lost). Dates are YYYY-MM-DD. Returns the raw report rows."""
    resp = request_with_retry(
        "GET", f"{ANALYTICS_API}/reports",
        params={"ids": "channel==MINE", "startDate": start_date, "endDate": end_date,
                "metrics": "views,estimatedMinutesWatched,likes,comments,subscribersGained,subscribersLost",
                "dimensions": "video", "filters": f"video=={video_id}"},
        headers=_auth(db, account))
    return resp.json()


def channel_analytics(db, account, start_date, end_date):
    """Channel-level daily analytics for a date range (YYYY-MM-DD)."""
    resp = request_with_retry(
        "GET", f"{ANALYTICS_API}/reports",
        params={"ids": "channel==MINE", "startDate": start_date, "endDate": end_date,
                "metrics": "views,estimatedMinutesWatched,subscribersGained,subscribersLost",
                "dimensions": "day"},
        headers=_auth(db, account))
    return resp.json()


def upload_video(db, account, file_path, title, description="", tags=None,
                 privacy_status="private", publish_at=None, thumbnail_path=None):
    """Upload a video. Defaults to private; pass publish_at (ISO 8601, future)
    with privacy_status="private" for scheduled publication. Returns the
    provider video id and URL. NEVER uploads publicly without the caller
    explicitly passing privacy_status="public" — the router must require an
    explicit user confirmation for that."""
    if privacy_status not in ("private", "unlisted", "public"):
        raise ValueError(f"invalid privacy_status: {privacy_status}")
    if not os.path.exists(file_path):
        raise NotConfigured(f"video file not found: {file_path}")
    size = os.path.getsize(file_path)
    mime, _ = mimetypes.guess_type(file_path)
    mime = mime or "video/mp4"
    status = {"privacyStatus": privacy_status, "title": title, "description": description}
    if publish_at:
        if privacy_status != "private":
            raise ValueError("scheduled publication requires privacyStatus=private + publishAt")
        status["publishAt"] = publish_at
    body = {"snippet": {"title": title, "description": description, "tags": tags or []},
            "status": status}
    # Resumable upload: initiate, then PUT the bytes.
    init = request_with_retry(
        "POST", f"{UPLOAD_API}/videos?uploadType=resumable&part=snippet,status",
        json=body, headers={**_auth(db, account), "Content-Type": "application/json",
                            "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": mime},
        timeout=30.0)
    upload_url = init.headers.get("Location")
    if not upload_url:
        raise ProviderError("YouTube did not return a resumable upload URL")
    with open(file_path, "rb") as f:
        data = f.read()
    put = request_with_retry("PUT", upload_url, data=data,
                             headers={"Content-Type": mime}, timeout=300.0)
    log_usage(db, account.user_id, "youtube", "videos.insert", put.status_code, QUOTA["videos.insert"])
    video_id = put.json()["id"]
    if thumbnail_path and os.path.exists(thumbnail_path):
        with open(thumbnail_path, "rb") as f:
            thumb = request_with_retry(
                "POST", f"{DATA_API}/thumbnails/set",
                params={"videoId": video_id}, data=f.read(),
                headers={**_auth(db, account), "Content-Type": "image/jpeg"}, timeout=60.0)
        log_usage(db, account.user_id, "youtube", "thumbnails.set", thumb.status_code, QUOTA["thumbnails.set"])
    return {"video_id": video_id, "url": f"https://www.youtube.com/watch?v={video_id}",
            "privacy_status": privacy_status, "scheduled_for": publish_at}


def fetch_metrics(db, account, start_date, end_date):
    """Syncable metrics for one account: channel totals + per-video views.
    Returns a list of (metric_name, value, post_id_or_None) tuples for storage."""
    ch = get_channel(db, account)
    out = [("followers", float(ch["subscribers"]), None),
           ("views", float(ch["views"]), None)]
    report = channel_analytics(db, account, start_date, end_date)
    rows = report.get("rows", [])
    if rows:
        views = sum(r[1] for r in rows if len(r) > 1)
        out.append(("views_range", float(views), None))
        out.append(("watch_minutes_range", float(sum(r[2] for r in rows if len(r) > 2)), None))
    return out
