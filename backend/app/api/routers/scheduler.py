from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/scheduler", tags=["scheduler"])

@router.post("", status_code=201)
def create_job(data: schemas.SchedulerCreate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    post = db.query(models.SocialPost).filter(models.SocialPost.id == data.post_id, models.SocialPost.user_id == user.id).first()
    if not post: raise HTTPException(404, "post not found")
    job = models.ScheduledPost(post_id=post.id, user_id=user.id, scheduled_at=data.scheduled_at, timezone=data.timezone)
    post.status = "scheduled"; post.scheduled_at = data.scheduled_at
    db.add(job); db.commit(); db.refresh(job)
    return {"id": job.id, "post_id": job.post_id, "scheduled_at": job.scheduled_at, "timezone": job.timezone, "status": job.status}

@router.get("")
def list_jobs(user=Depends(get_current_user), db: Session = Depends(get_db)):
    jobs = db.query(models.ScheduledPost).filter(models.ScheduledPost.user_id == user.id).order_by(models.ScheduledPost.scheduled_at).all()
    return [{"id": j.id, "post_id": j.post_id, "scheduled_at": j.scheduled_at, "timezone": j.timezone, "status": j.status} for j in jobs]

@router.patch("/{job_id}")
def update_job(job_id: str, data: schemas.SchedulerUpdate, user=Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(models.ScheduledPost).filter(models.ScheduledPost.id == job_id, models.ScheduledPost.user_id == user.id).first()
    if not job: raise HTTPException(404, "scheduled job not found")
    if data.scheduled_at is not None: job.scheduled_at = data.scheduled_at
    if data.status is not None and data.status in ("scheduled", "cancelled"):
        job.status = data.status
    db.commit(); db.refresh(job)
    return {"id": job.id, "post_id": job.post_id, "scheduled_at": job.scheduled_at, "status": job.status}

@router.delete("/{job_id}")
def delete_job(job_id: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(models.ScheduledPost).filter(models.ScheduledPost.id == job_id, models.ScheduledPost.user_id == user.id).first()
    if not job: raise HTTPException(404, "scheduled job not found")
    job.status = "cancelled"; db.commit()
    return {"detail": "scheduled post cancelled"}
