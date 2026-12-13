"""Publishing dispatch — real official-API adapters (Phase 4, v0.3.0).

publish_to_platform() returns (ok, platform_post_id, message) and NEVER
claims success without a provider confirmation. With no credentials or no
connected account it returns not_configured. simulate=True is the
DEVELOPMENT-MODE path: it records a SIMULATED attempt and explicitly does
not publish anything.

Safety: YouTube uploads default to privacyStatus "private". A public
upload requires confirm_public=True, which the router only accepts as an
explicit query parameter — the user must confirm it. Instagram publishing
needs a publicly reachable media URL; local files alone are not enough
(storage upload is not configured yet), so that path returns a clear
not_configured message instead of failing silently.
"""
import os

from app.core.config import get_settings
from app.integrations.base import NotConfigured, ProviderError
from app.integrations import youtube, meta, x as x_adapter


def _configured(platform: str) -> bool:
    s = get_settings()
    return bool({"instagram": s.instagram_app_id, "facebook": s.meta_app_id,
                 "x": s.x_client_id, "youtube": s.google_client_id}[platform])


def publish_to_platform(db, platform: str, caption: str, media_paths: list[str],
                        simulate: bool = False, account=None, confirm_public: bool = False):
    if simulate:
        return False, None, "SIMULATED -- not published to any platform (development mode only)"
    if account is None:
        return False, None, f"not_configured: no connected {platform} account (connect it first)"
    if not _configured(platform):
        return False, None, f"not_configured: {platform} credentials missing (see docs/oauth-setup.md)"
    try:
        if platform == "youtube":
            videos = [p for p in media_paths if p.lower().endswith((".mp4", ".mov", ".mkv", ".webm"))]
            if not videos:
                return False, None, "not_configured: YouTube publish requires an uploaded video file"
            title = caption.split("\n")[0][:100] or "SocialHub AI video"
            res = youtube.upload_video(db, account, videos[0], title=title,
                                       description=caption,
                                       privacy_status="public" if confirm_public else "private")
            return True, res["video_id"], f"published to YouTube as {res['privacy_status']}: {res['url']}"
        if platform == "instagram":
            return False, None, ("not_configured: Instagram publishing needs a publicly reachable "
                                 "media URL (object storage upload is not configured yet); "
                                 "local files cannot be published to Instagram")
        if platform == "facebook":
            res = meta.facebook_publish(db, account, message=caption)
            return True, res["platform_post_id"], "published to Facebook Page"
        if platform == "x":
            res = x_adapter.publish_text(db, account, caption)
            return True, res["platform_post_id"], "published to X"
        return False, None, f"unsupported platform: {platform}"
    except NotConfigured as e:
        return False, None, f"not_configured: {e}"
    except (ProviderError, ValueError) as e:
        return False, None, f"provider error: {e}"


def media_paths_for_post(db, post_id: str):
    """Local file paths of a post's uploaded media (backend/media/)."""
    from app import models
    out = []
    for m in db.query(models.PostMedia).filter(models.PostMedia.post_id == post_id).all():
        p = os.path.join(os.path.dirname(__file__), "..", "..", "media", os.path.basename(m.storage_key))
        p = os.path.normpath(p)
        if os.path.exists(p):
            out.append(p)
    return out
