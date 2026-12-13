"""In-process scheduler (APScheduler) for DEV.

Checks due scheduled posts every 60s. With no provider credentials the
attempt is recorded as not_configured and the post is NOT marked published.
PRODUCTION path: Celery + Redis (see docs/architecture.md) -- replace this
module with Celery beat + workers; do not run APScheduler in prod at scale.
"""
import logging
from datetime import datetime, timezone
from apscheduler.schedulers.background import BackgroundScheduler
from app.database import SessionLocal
from app import models
from app.services.publishing import publish_to_platform
log = logging.getLogger("socialhub.scheduler")
_sched: BackgroundScheduler | None = None

def process_due_posts():
    db = SessionLocal()
    try:
        now = datetime.now(timezone.utc)
        due = db.query(models.ScheduledPost).filter(models.ScheduledPost.status == "scheduled", models.ScheduledPost.scheduled_at <= now).all()
        for job in due:
            post = db.query(models.SocialPost).filter(models.SocialPost.id == job.post_id).first()
            if not post: continue
            targets = db.query(models.PostPlatformTarget).filter(models.PostPlatformTarget.post_id == post.id).all()
            if not targets:
                job.status = "failed"; continue
            pj = models.PublishingJob(post_id=post.id, status="failed"); db.add(pj); db.commit()
            for t in targets:
                ok, _, msg = publish_to_platform(t.platform, post.caption, [])
                db.add(models.PublishingAttempt(job_id=pj.id, target_id=t.id, status="not_configured", error_message=msg))
            job.status = "failed"
            log.info("scheduled post %s: publishing not configured, marked failed (not published)", post.id)
        db.commit()
    finally:
        db.close()

def start_scheduler():
    global _sched
    _sched = BackgroundScheduler(timezone="Asia/Kolkata")
    _sched.add_job(process_due_posts, "interval", minutes=1, id="due-posts")
    _sched.start()

def stop_scheduler():
    if _sched: _sched.shutdown(wait=False)
