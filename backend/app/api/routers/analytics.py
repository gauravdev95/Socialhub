"""Analytics: ONLY values stored in the DB (from real provider syncs) or
explicitly labelled SAMPLE DATA (?sample=true). Never fabricated."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app import models
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/analytics", tags=["analytics"])
SAMPLE = {"label": "SAMPLE DATA -- for UI development only, not real statistics",
          "followers": {"instagram": 1250, "x": 340, "facebook": 860, "youtube": 3350},
          "views_7d": 4120, "engagement_rate": 0.042}

@router.get("/overview")
def overview(sample: bool = False, user=Depends(get_current_user), db: Session = Depends(get_db)):
    accounts = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.user_id == user.id).all()
    posts = db.query(models.SocialPost).filter(models.SocialPost.user_id == user.id).count()
    published = db.query(models.SocialPost).filter(models.SocialPost.user_id == user.id, models.SocialPost.status == "published").count()
    total_views = db.query(func.coalesce(func.sum(models.PlatformMetric.metric_value), 0)).filter(
        models.PlatformMetric.metric_name == "views").scalar() or 0
    last_sync = db.query(func.max(models.ConnectedAccount.last_synced_at)).filter(models.ConnectedAccount.user_id == user.id).scalar()
    out = {"connected_accounts": len(accounts),
           "total_followers": sum(a.followers_count or 0 for a in accounts),
           "total_posts": posts, "published_posts": published, "total_views": float(total_views),
           "engagement_rate": None, "last_synced_at": last_sync,
           "accounts": [{"platform": a.platform, "status": a.status, "followers_count": a.followers_count} for a in accounts]}
    if sample:
        out["sample"] = SAMPLE
    return out

@router.get("/platform/{platform}")
def platform_analytics(platform: str, user=Depends(get_current_user), db: Session = Depends(get_db)):
    if platform not in ("instagram", "x", "facebook", "youtube"):
        raise HTTPException(400, f"unsupported platform: {platform}")
    rows = db.query(models.PlatformMetric).join(models.ConnectedAccount, models.PlatformMetric.account_id == models.ConnectedAccount.id).filter(
        models.ConnectedAccount.user_id == user.id, models.ConnectedAccount.platform == platform).all()
    return {"platform": platform, "metrics": [{"name": r.metric_name, "value": r.metric_value, "recorded_at": r.recorded_at} for r in rows],
            "note": "Empty until a real analytics sync runs (POST /api/analytics/sync)."}

@router.get("/posts")
def top_posts(user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.PlatformMetric.metric_name, func.sum(models.PlatformMetric.metric_value)).join(
        models.SocialPost, models.PlatformMetric.post_id == models.SocialPost.id).filter(
        models.SocialPost.user_id == user.id).group_by(models.PlatformMetric.metric_name).all()
    return {"totals_by_metric": {name: float(v) for name, v in rows}}

@router.get("/comparison")
def comparison(user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.ConnectedAccount.platform, func.coalesce(func.sum(models.PlatformMetric.metric_value), 0)).outerjoin(
        models.PlatformMetric, models.PlatformMetric.account_id == models.ConnectedAccount.id).filter(
        models.ConnectedAccount.user_id == user.id).group_by(models.ConnectedAccount.platform).all()
    return {"by_platform": {p: float(v) for p, v in rows},
            "warning": "Metrics are not directly comparable across platforms; definitions differ (see docs/limitations.md)."}

@router.post("/sync")
def sync(user=Depends(get_current_user), db: Session = Depends(get_db)):
    """Real analytics sync: per connected account, fetch metrics from the
    provider adapter and store them as PlatformMetric rows + an
    AnalyticsSnapshot. Accounts without credentials/tokens are reported as
    skipped, never fabricated. Returns per-account results."""
    from datetime import datetime, timedelta, timezone
    from app.integrations import youtube, meta, x as x_adapter
    from app.integrations.base import NotConfigured, ProviderError
    accounts = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.user_id == user.id, models.ConnectedAccount.status == "connected").all()
    if not accounts:
        return {"status": "no_accounts", "synced": 0, "detail": "No connected accounts; nothing to sync."}
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=28)
    results = []
    stored = 0
    for acc in accounts:
        try:
            if acc.platform == "youtube":
                metrics = youtube.fetch_metrics(db, acc, start.isoformat(), end.isoformat())
            elif acc.platform in ("instagram", "facebook"):
                metrics = meta.fetch_metrics(db, acc)
            elif acc.platform == "x":
                metrics = x_adapter.fetch_metrics(db, acc)
            else:
                raise NotConfigured(f"no analytics adapter for {acc.platform}")
        except NotConfigured as e:
            results.append({"platform": acc.platform, "status": "skipped", "detail": str(e)})
            continue
        except ProviderError as e:
            results.append({"platform": acc.platform, "status": "error",
                            "detail": f"provider error (HTTP {e.http_status}): {e}"})
            continue
        for name, value, post_id in metrics:
            db.add(models.PlatformMetric(account_id=acc.id, post_id=post_id,
                                         metric_name=name, metric_value=float(value)))
            stored += 1
        db.add(models.AnalyticsSnapshot(account_id=acc.id, followers_count=acc.followers_count))
        acc.last_synced_at = datetime.now(timezone.utc)
        db.commit()
        results.append({"platform": acc.platform, "status": "synced", "metrics_stored": len(metrics)})
    return {"status": "done", "synced": stored, "results": results,
            "last_synced_at": datetime.now(timezone.utc).isoformat()}


@router.get("/export.csv")
def export_csv(user=Depends(get_current_user), db: Session = Depends(get_db)):
    """CSV export of stored metrics only — real data, never fabricated."""
    import csv, io
    from fastapi.responses import StreamingResponse
    rows = db.query(models.PlatformMetric).join(
        models.ConnectedAccount, models.PlatformMetric.account_id == models.ConnectedAccount.id).filter(
        models.ConnectedAccount.user_id == user.id).order_by(models.PlatformMetric.recorded_at).all()
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["platform", "metric", "value", "recorded_at", "post_id"])
    for r in rows:
        acc = db.query(models.ConnectedAccount).filter(models.ConnectedAccount.id == r.account_id).first()
        w.writerow([acc.platform if acc else "", r.metric_name, r.metric_value, r.recorded_at, r.post_id or ""])
    buf.seek(0)
    return StreamingResponse(iter([buf.read()]), media_type="text/csv",
                             headers={"Content-Disposition": "attachment; filename=socialhub-analytics.csv"})
