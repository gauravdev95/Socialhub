"""Posts: CRUD, drafts, media upload, publish / retry.
Publish without provider credentials -> 501. simulate=true -> SIMULATED job
only, post is NEVER marked published."""
import os, uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database import get_db
from app import models, schemas
from app.api.deps import get_current_user
from app.services.publishing import publish_to_platform
router = APIRouter(prefix="/api/posts", tags=["posts"])
MEDIA_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "..", "media")  # backend/media/
ALLOWED_EXT = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov"}

def _post_or_404(post_id, user, db):
    p = db.query(models.SocialPost).filter(models.SocialPost.id == post_id, models.SocialPost.user_id == user.id).first()
    if not p: raise HTTPException(404, "post not found")
    return p

@router.post("", response_model=schemas.PostOut, status_code=201)
def create_post(data: schemas.PostCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    post = models.SocialPost(user_id=user.id, caption=data.caption, title=data.title,
                             idempotency_key=data.idempotency_key, scheduled_at=data.scheduled_at,
                             status="scheduled" if data.scheduled_at else "draft")
    db.add(post)
    try: db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "duplicate post: idempotency_key already used")
    db.refresh(post)
    for plat in data.platform_targets:
        acc = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.user_id == user.id, models.ConnectedAccount.platform == plat).first()
        # Record the target even without a connected account (account_id NULL);
        # real publish is still blocked until the account is connected.
        db.add(models.PostPlatformTarget(post_id=post.id, account_id=acc.id if acc else None, platform=plat))
    db.commit()
    return post

@router.get("", response_model=list[schemas.PostOut])
def list_posts(user=Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(models.SocialPost).filter(models.SocialPost.user_id == user.id).order_by(models.SocialPost.created_at.desc()).all()

@router.get("/{post_id}", response_model=schemas.PostOut)
def get_post(post_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return _post_or_404(post_id, user, db)

@router.patch("/{post_id}", response_model=schemas.PostOut)
def update_post(post_id: str, data: schemas.PostUpdate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    p = _post_or_404(post_id, user, db)
    if data.caption is not None: p.caption = data.caption
    if data.title is not None: p.title = data.title
    if data.status is not None and data.status in ("draft", "scheduled"):
        p.status = data.status
    db.commit(); db.refresh(p); return p

@router.delete("/{post_id}")
def delete_post(post_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    p = _post_or_404(post_id, user, db)
    db.delete(p); db.commit(); return {"detail": "post deleted"}

@router.post("/{post_id}/media")
def upload_media(post_id: str, file: UploadFile = File(...), user=Depends(get_current_user), db: Session = Depends(get_db)):
    p = _post_or_404(post_id, user, db)
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"unsupported media type {ext}; allowed: {sorted(ALLOWED_EXT)}")
    os.makedirs(MEDIA_DIR, exist_ok=True)
    key = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(MEDIA_DIR, key)
    content = file.file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(400, "file too large (max 50 MB)")
    with open(path, "wb") as f: f.write(content)
    media_type = "video" if ext in (".mp4", ".mov") else "image"
    m = models.PostMedia(post_id=p.id, media_type=media_type, storage_key=key, original_filename=file.filename)
    db.add(m); db.add(models.MediaAsset(user_id=user.id, storage_key=key, media_type=media_type, file_size_bytes=len(content)))
    db.commit()
    return {"media_id": m.id, "storage_key": key, "media_type": media_type, "size_bytes": len(content)}

@router.post("/{post_id}/publish")
def publish(post_id: str, simulate: bool = False, confirm_public: bool = False,
            user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Publish a post. confirm_public=True is required for a public YouTube
    upload; without it YouTube uploads default to private. A post is marked
    'published' ONLY when every target reports provider confirmation."""
    p = _post_or_404(post_id, user, db)
    targets = db.query(models.PostPlatformTarget).filter(models.PostPlatformTarget.post_id == p.id).all()
    if not targets:
        raise HTTPException(409, "no platform targets: connect an account and select at least one platform first")
    if not simulate:
        # Real publish requires configured credentials for every target.
        from app.services.publishing import _configured
        missing = [t.platform for t in targets if not _configured(t.platform)]
        if missing:
            raise HTTPException(501, f"publishing not configured for: {missing}. Set provider credentials (docs/oauth-setup.md). Nothing was published.")
    from app.services.publishing import media_paths_for_post
    media_paths = media_paths_for_post(db, p.id)
    job = models.PublishingJob(post_id=p.id, status="queued")
    db.add(job); db.commit(); db.refresh(job)
    results = []
    for t in targets:
        account = db.query(models.ConnectedAccount).filter(
            models.ConnectedAccount.id == t.account_id).first() if t.account_id else None
        caption = t.caption_override or p.caption
        ok, platform_post_id, msg = publish_to_platform(
            db, t.platform, caption, media_paths, simulate=simulate,
            account=account, confirm_public=confirm_public)
        if simulate:
            t.status = "simulated"
        elif ok:
            t.status = "published"; t.platform_post_id = platform_post_id
        else:
            t.status = "failed"
        t.error_message = msg
        db.add(models.PublishingAttempt(
            job_id=job.id, target_id=t.id,
            status="simulated" if simulate else ("success" if ok else "failed"),
            error_message=msg))
        results.append({"platform": t.platform, "status": t.status, "error": msg,
                        "platform_post_id": t.platform_post_id})
    if simulate:
        p.status = "draft"  # simulated runs NEVER mark a post published
        job.status = "completed"
    elif all(t.status == "published" for t in targets):
        from datetime import datetime, timezone
        p.status = "published"; p.published_at = datetime.now(timezone.utc)
        job.status = "completed"
    else:
        p.status = "failed"; job.status = "failed"
    db.commit()
    return {"job_id": job.id, "simulated": simulate, "status": job.status,
            "detail": "SIMULATED -- not published to any platform" if simulate else
                      ("published to all targets" if job.status == "completed" else "publishing failed for some targets -- see targets"),
            "targets": results}

@router.post("/{post_id}/retry")
def retry(post_id: str, simulate: bool = False, confirm_public: bool = False,
          user=Depends(get_current_user), db: Session = Depends(get_db)):
    return publish(post_id, simulate=simulate, confirm_public=confirm_public, user=user, db=db)
