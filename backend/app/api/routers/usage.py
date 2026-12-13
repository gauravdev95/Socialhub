"""API usage: real stored logs only. Quotas are NOT invented -- unknown
quotas are reported as null with a note to check provider docs."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app import models
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/usage", tags=["usage"])

@router.get("/overview")
def overview(user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.ApiUsageLog.platform, func.count(models.ApiUsageLog.id)).filter(models.ApiUsageLog.user_id == user.id).group_by(models.ApiUsageLog.platform).all()
    return {"calls_by_platform": {p: c for p, c in rows},
            "quotas": {"instagram": None, "x": None, "facebook": None, "youtube": None, "openai": None},
            "note": "Quota limits are provider-defined and change over time; no fixed values are assumed here. See docs/api-setup.md."}

@router.get("/platforms")
def platforms(user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.ApiUsageLog.platform, models.ApiUsageLog.http_status, func.count(models.ApiUsageLog.id)).filter(
        models.ApiUsageLog.user_id == user.id).group_by(models.ApiUsageLog.platform, models.ApiUsageLog.http_status).all()
    return [{"platform": p, "http_status": s, "calls": c} for p, s, c in rows]

@router.get("/history")
def history(limit: int = 50, user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.ApiUsageLog).filter(models.ApiUsageLog.user_id == user.id).order_by(models.ApiUsageLog.created_at.desc()).limit(min(limit, 200)).all()
    return [{"platform": r.platform, "endpoint": r.endpoint, "http_status": r.http_status, "at": r.created_at} for r in rows]
