"""Social account connections. Real OAuth URL generation + token exchange;
no account is ever marked 'connected' without a provider token exchange.
If provider credentials are absent -> honest 501, never a fake connection."""
import httpx
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.core.config import get_settings
from app.core.crypto import encrypt_token
from app.core.oauth_state import create_oauth_state, validate_oauth_state
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/accounts", tags=["accounts"])
PLATFORMS = ["instagram", "x", "facebook", "youtube"]
AUTH_URLS = {
    "instagram": "https://www.facebook.com/v21.0/dialog/oauth",
    "facebook": "https://www.facebook.com/v21.0/dialog/oauth",
    "x": "https://twitter.com/i/oauth2/authorize",
    "youtube": "https://accounts.google.com/o/oauth2/v2/auth",
}
def _creds(platform):
    s = get_settings()
    return {"instagram": (s.instagram_app_id, s.instagram_app_secret, s.instagram_redirect_uri),
            "facebook": (s.meta_app_id, s.meta_app_secret, s.meta_redirect_uri),
            "x": (s.x_client_id, s.x_client_secret, s.x_redirect_uri),
            "youtube": (s.google_client_id, s.google_client_secret, s.google_redirect_uri)}[platform]

@router.get("", response_model=list[schemas.AccountOut])
def list_accounts(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(models.ConnectedAccount).filter(models.ConnectedAccount.user_id == user.id).all()

@router.post("/{platform}/connect")
def connect(platform: str, user=Depends(get_current_user)):
    if platform not in PLATFORMS:
        raise HTTPException(400, f"unsupported platform: {platform}")
    cid, secret, redirect = _creds(platform)
    if not cid or not secret or not redirect:
        raise HTTPException(501, f"{platform} OAuth is not configured: set the {platform.upper()} client id/secret/redirect URI (see docs/oauth-setup.md)")
    state = create_oauth_state(platform, user.id)
    scopes = {"instagram": "instagram_basic,instagram_content_publish,pages_read_engagement",
              "facebook": "pages_manage_posts,pages_read_engagement,pages_show_list",
              "x": "tweet.read tweet.write users.read offline.access",
              "youtube": "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly https://www.googleapis.com/auth/yt-analytics.readonly"}[platform]
    params = {"client_id": cid, "redirect_uri": redirect, "state": state, "response_type": "code", "scope": scopes}
    if platform == "x":
        params["code_challenge"] = "socialhub-challenge"; params["code_challenge_method"] = "plain"
    from urllib.parse import urlencode
    return {"authorization_url": AUTH_URLS[platform] + "?" + urlencode(params), "state": state,
            "note": "Open authorization_url, authorise in the provider, then the provider redirects to the callback."}

@router.get("/{platform}/callback")
def callback(platform: str, code: str = Query(...), state: str = Query(...), db: Session = Depends(get_db)):
    if platform not in PLATFORMS:
        raise HTTPException(400, f"unsupported platform: {platform}")
    user_id = validate_oauth_state(state, platform)
    if not user_id:
        raise HTTPException(400, "invalid or expired OAuth state")
    cid, secret, redirect = _creds(platform)
    if not cid or not secret or not redirect:
        raise HTTPException(501, f"{platform} OAuth is not configured")
    # Exchange the code for tokens at the provider (real HTTP call, timeout 15s).
    try:
        if platform in ("instagram", "facebook"):
            r = httpx.get("https://graph.facebook.com/v21.0/oauth/access_token",
                          params={"client_id": cid, "client_secret": secret, "redirect_uri": redirect, "code": code}, timeout=15)
        elif platform == "youtube":
            r = httpx.post("https://oauth2.googleapis.com/token",
                           data={"client_id": cid, "client_secret": secret, "redirect_uri": redirect, "code": code, "grant_type": "authorization_code"}, timeout=15)
        else:
            r = httpx.post("https://api.x.com/2/oauth2/token",
                           data={"client_id": cid, "client_secret": secret, "redirect_uri": redirect, "code": code, "grant_type": "authorization_code", "code_verifier": "socialhub-challenge"}, timeout=15)
    except httpx.HTTPError as e:
        raise HTTPException(502, f"provider token exchange failed: {e}")
    if r.status_code != 200:
        raise HTTPException(502, f"provider token exchange failed (HTTP {r.status_code}): {r.text[:300]}")
    data = r.json()
    account = models.ConnectedAccount(user_id=user_id, platform=platform, status="connected")
    db.add(account); db.commit(); db.refresh(account)
    token = models.OAuthToken(account_id=account.id, access_token_encrypted=encrypt_token(data["access_token"]),
                              refresh_token_encrypted=encrypt_token(data["refresh_token"]) if data.get("refresh_token") else None,
                              expires_at=None, scope=data.get("scope"))
    db.add(token); db.commit()
    # Best-effort profile fetch (fills platform_user_id / username / followers).
    # A failure here does NOT fail the connection; the profile can be fetched later.
    try:
        from app.integrations import youtube, meta, x as x_adapter
        if platform == "youtube":
            youtube.get_channel(db, account)
        elif platform == "x":
            x_adapter.get_profile(db, account)
        elif platform == "instagram":
            meta.instagram_profile(db, account)
    except Exception:
        pass
    return {"detail": f"{platform} account connected", "account_id": account.id}

@router.get("/{account_id}/status")
def status(account_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    acc = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.id == account_id, models.ConnectedAccount.user_id == user.id).first()
    if not acc: raise HTTPException(404, "account not found")
    token = db.query(models.OAuthToken).filter(models.OAuthToken.account_id == acc.id).first()
    return {"account_id": acc.id, "platform": acc.platform, "status": acc.status,
            "has_token": bool(token), "token_expires_at": token.expires_at if token else None,
            "followers_count": acc.followers_count, "last_synced_at": acc.last_synced_at}

@router.delete("/{account_id}")
def disconnect(account_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    acc = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.id == account_id, models.ConnectedAccount.user_id == user.id).first()
    if not acc: raise HTTPException(404, "account not found")
    db.query(models.OAuthToken).filter(models.OAuthToken.account_id == acc.id).delete()
    db.delete(acc); db.commit()
    return {"detail": "account disconnected; stored tokens deleted"}
