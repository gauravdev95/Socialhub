"""OpenAI integration -- backend only. Key from OPENAI_API_KEY env.
Missing key -> 503, never invented output. Timeout 30s, structured JSON."""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.core.config import get_settings
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/ai", tags=["ai"])

def _client():
    s = get_settings()
    if not s.openai_api_key:
        raise HTTPException(503, "OpenAI is not configured: set OPENAI_API_KEY on the backend (never in the app).")
    from openai import OpenAI
    kwargs = {"api_key": s.openai_api_key, "timeout": 30.0}
    if s.openai_base_url:
        kwargs["base_url"] = s.openai_base_url
    if s.openai_base_url and ("127.0.0.1" in s.openai_base_url or "localhost" in s.openai_base_url):
        # Local shim: direct connection, no egress proxy. The VM's proxy env
        # vars are malformed for httpx (InvalidURL ':1]') and would break
        # the OpenAI client before any request is sent.
        import httpx
        kwargs["http_client"] = httpx.Client(proxy=None, trust_env=False, timeout=30.0)
    return OpenAI(**kwargs), s.openai_model

def _usage(resp):
    u = getattr(resp, "usage", None)
    if not u:
        return {"prompt_tokens": None, "completion_tokens": None, "total_tokens": None}
    return {"prompt_tokens": getattr(u, "prompt_tokens", None),
            "completion_tokens": getattr(u, "completion_tokens", None),
            "total_tokens": getattr(u, "total_tokens", None)}

def _chat_json(system: str, user_prompt: str, kind: str, user, db):
    client, model = _client()
    try:
        resp = client.chat.completions.create(model=model, response_format={"type": "json_object"},
            messages=[{"role": "system", "content": system + " Reply ONLY with valid JSON."},
                      {"role": "user", "content": user_prompt}], timeout=30)
    except Exception as e:
        raise HTTPException(502, f"OpenAI request failed: {e}")
    text = resp.choices[0].message.content or "{}"
    usage = _usage(resp)
    db.add(models.AiGeneration(user_id=user.id, kind=kind, prompt=user_prompt, output_text=text, model=model,
                               tokens_used=usage["total_tokens"], prompt_tokens=usage["prompt_tokens"],
                               completion_tokens=usage["completion_tokens"]))
    db.add(models.ApiUsageLog(user_id=user.id, platform="openai", endpoint=f"/api/ai/{kind}", http_status=200))
    db.commit()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = {"raw": text}
    if isinstance(parsed, dict):
        parsed["usage"] = usage
        parsed["model"] = model
    return parsed

@router.post("/caption")
def caption(data: schemas.AiIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    lang = data.language or "English"
    return _chat_json(f"You write social-media captions in {lang} (Hindi, Hinglish or English as requested), platform-aware.",
        f"Write 3 captions for this topic, each under 220 characters, plus 5 hashtags. Topic: {data.prompt} Platform: {data.platform or 'any'}. JSON keys: captions (list), hashtags (list).",
        "caption", user, db)

@router.post("/hashtags")
def hashtags(data: schemas.AiIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return _chat_json("You suggest relevant social-media hashtags.",
        f"Suggest 10 hashtags for: {data.prompt}. JSON keys: hashtags (list).", "hashtags", user, db)

@router.post("/youtube-seo")
def youtube_seo(data: schemas.AiIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return _chat_json("You are a YouTube SEO assistant. Give titles, description, tags, chapters and thumbnail text.",
        f"Video topic: {data.prompt}. JSON keys: titles (list of 3), description, tags (list), chapters (list), thumbnail_text.",
        "youtube_seo", user, db)

@router.post("/repurpose")
def repurpose(data: schemas.AiIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    return _chat_json("You repurpose long-form content into short-form posts per platform.",
        f"Repurpose this into one Instagram caption, one X post (under 280 chars) and one Facebook post: {data.prompt}. JSON keys: instagram, x, facebook.",
        "repurpose", user, db)

@router.post("/chat")
def chat(data: schemas.AiIn, user=Depends(get_current_user), db: Session = Depends(get_db)):
    client, model = _client()
    try:
        resp = client.chat.completions.create(model=model, messages=[
            {"role": "system", "content": "You are SocialHub AI, a social-media assistant. Answer concisely; never invent analytics numbers."},
            {"role": "user", "content": data.prompt}], timeout=30)
    except Exception as e:
        raise HTTPException(502, f"OpenAI request failed: {e}")
    text = resp.choices[0].message.content or ""
    db.add(models.AiGeneration(user_id=user.id, kind="chat", prompt=data.prompt, output_text=text, model=model)); db.commit()
    return {"reply": text, "model": model}

@router.post("/analyze-performance")
def analyze(user=Depends(get_current_user), db: Session = Depends(get_db)):
    from sqlalchemy import func
    total = db.query(func.count(models.PlatformMetric.id)).join(models.ConnectedAccount, models.PlatformMetric.account_id == models.ConnectedAccount.id).filter(models.ConnectedAccount.user_id == user.id).scalar()
    if not total:
        return {"analysis": "Insufficient data: no analytics metrics are stored yet. Connect accounts and run an analytics sync first; I will not invent performance figures.", "data_points": 0}
    rows = db.query(models.PlatformMetric.metric_name, func.sum(models.PlatformMetric.metric_value)).group_by(models.PlatformMetric.metric_name).all()
    summary = ", ".join(f"{n}: {float(v)}" for n, v in rows)
    return _chat_json("You are an analytics analyst. Analyse ONLY the stored metrics given; do not invent numbers.",
        f"Stored metrics: {summary}. Which metric is strongest, and what should the creator publish next? JSON keys: summary, strongest_metric, recommendation.",
        "analyze", user, db)
