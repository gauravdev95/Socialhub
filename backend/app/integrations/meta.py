"""Meta adapters — official Meta Graph API v21.0 (Instagram + Facebook).

Code only: functions make real provider calls ONLY when invoked with a
connected account. No live verification has been run (credentials absent).

Instagram requirements (documented, see docs/oauth-setup.md):
- Professional account (Business or Creator) linked to a Facebook Page.
- Personal consumer accounts CANNOT publish through the API.
- Image publishing: container POST /{ig-user-id}/media then
  POST /{ig-user-id}/media_publish. Reels: same flow with
  media_type=REELS and a video_url. Carousel: children containers +
  media_type=CAROUSEL. Stories are only supported where the account and
  permissions allow; this code does not claim them.
- Media must be reachable at a public https URL for container creation;
  local files must be uploaded to storage first (not implemented here).

Facebook requirements:
- Publishing and insights require a Facebook *Page* (not a personal profile)
  and the pages_manage_posts / pages_read_engagement permissions.
- Page token: exchange the user token for the Page access token via
  GET /me/accounts and store it on the account (see connect_page()).
"""
from app.integrations.base import (
    NotConfigured, ProviderError, access_token, log_usage, request_with_retry)

GRAPH = "https://graph.facebook.com/v21.0"


def _auth(db, account):
    return {"access_token": access_token(db, account)}


def _page_token(db, account):
    """Page access token for a Facebook Page account (stored as the account
    token after connect_page(); falls back to the user token)."""
    return access_token(db, account)


def instagram_profile(db, account):
    """Profile + follower count for the connected Instagram Professional account."""
    if not account.platform_user_id:
        raise NotConfigured("Instagram account has no platform user id; reconnect it")
    resp = request_with_retry(
        "GET", f"{GRAPH}/{account.platform_user_id}",
        params={**_auth(db, account), "fields": "id,username,account_type,media_count,followers_count"},
        timeout=15.0)
    data = resp.json()
    account.username = data.get("username")
    account.followers_count = data.get("followers_count")
    db.commit()
    return data


def instagram_publish(db, account, media_url, caption="", media_type="IMAGE",
                      video_url=None, children=None):
    """Publish an image / Reel / carousel to Instagram.

    media_type: IMAGE | REELS | CAROUSEL. For REELS pass video_url.
    For CAROUSEL pass children = list of container ids created first.
    Returns the published media id. Publishing is a two-step flow
    (container -> publish) and success is only reported after the provider
    confirms the publish step."""
    if not account.platform_user_id:
        raise NotConfigured("Instagram account has no platform user id; reconnect it")
    if media_type == "REELS" and not video_url:
        raise ValueError("REELS publishing requires a video_url")
    params = {**_auth(db, account), "caption": caption}
    if media_type == "CAROUSEL":
        params["media_type"] = "CAROUSEL"
        params["children"] = ",".join(children or [])
    elif media_type == "REELS":
        params["media_type"] = "REELS"
        params["video_url"] = video_url
    else:
        params["image_url"] = media_url
    container = request_with_retry(
        "POST", f"{GRAPH}/{account.platform_user_id}/media", data=params, timeout=30.0)
    container_id = container.json().get("id")
    if not container_id:
        raise ProviderError(f"Instagram container creation failed: {container.text[:300]}")
    published = request_with_retry(
        "POST", f"{GRAPH}/{account.platform_user_id}/media_publish",
        data={**_auth(db, account), "creation_id": container_id}, timeout=60.0)
    return {"platform_post_id": published.json().get("id"), "container_id": container_id}


def instagram_insights(db, account, metrics=("reach", "impressions", "profile_views")):
    """Account insights for the last 28 days (what the API returns)."""
    if not account.platform_user_id:
        raise NotConfigured("Instagram account has no platform user id; reconnect it")
    resp = request_with_retry(
        "GET", f"{GRAPH}/{account.platform_user_id}/insights",
        params={**_auth(db, account), "metric": ",".join(metrics), "period": "day"},
        timeout=15.0)
    return resp.json()


def facebook_pages(db, account):
    """Pages the authorised user administers (for Page selection)."""
    resp = request_with_retry("GET", f"{GRAPH}/me/accounts",
                              params={**_auth(db, account), "fields": "id,name,access_token"},
                              timeout=15.0)
    return resp.json().get("data", [])


def facebook_publish(db, account, message="", link=None, photo_url=None,
                     video_url=None, is_reel=False):
    """Publish to a Facebook Page: text post, photo, video, or Reel.
    Exactly one of link/photo_url/video_url may be given with the message.
    Reels require a video_url and the Page's Reels permission."""
    if not account.platform_user_id:
        raise NotConfigured("Facebook account has no Page id; select a Page first")
    token = _page_token(db, account)
    base = {"access_token": token, "message": message}
    if video_url:
        endpoint = f"{GRAPH}/{account.platform_user_id}/videos"
        payload = {**base, "file_url": video_url}
        if is_reel:
            payload["video_type"] = "REEL"
    elif photo_url:
        endpoint = f"{GRAPH}/{account.platform_user_id}/photos"
        payload = {**base, "url": photo_url}
    else:
        endpoint = f"{GRAPH}/{account.platform_user_id}/feed"
        payload = base
        if link:
            payload["link"] = link
    resp = request_with_retry("POST", endpoint, data=payload, timeout=60.0)
    return {"platform_post_id": resp.json().get("id")}


def facebook_insights(db, account, metrics=("page_impressions", "page_engaged_users")):
    """Page insights for the last 28 days."""
    if not account.platform_user_id:
        raise NotConfigured("Facebook account has no Page id; select a Page first")
    resp = request_with_retry(
        "GET", f"{GRAPH}/{account.platform_user_id}/insights",
        params={"access_token": _page_token(db, account), "metric": ",".join(metrics),
                "period": "day", "date_preset": "last_28d"},
        timeout=15.0)
    return resp.json()


def fetch_metrics(db, account):
    """Syncable metrics for one account. Returns (metric_name, value, post_id) tuples."""
    if account.platform == "instagram":
        profile = instagram_profile(db, account)
        out = [("followers", float(profile.get("followers_count") or 0), None)]
        try:
            ins = instagram_insights(db, account)
            for row in ins.get("data", []):
                vals = row.get("values", [])
                if vals:
                    out.append((row.get("name"), float(vals[-1].get("value") or 0), None))
        except ProviderError:
            pass  # insights may be unavailable for the account type; profile still synced
        return out
    if account.platform == "facebook":
        ins = facebook_insights(db, account)
        out = []
        for row in ins.get("data", []):
            vals = row.get("values", [])
            if vals:
                out.append((row.get("name"), float(vals[-1].get("value") or 0), None))
        return out
    raise NotConfigured(f"Meta metrics not supported for {account.platform}")
