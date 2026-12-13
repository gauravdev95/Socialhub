"""SocialHub AI backend entrypoint. Dev DB: SQLite; prod: PostgreSQL."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import Base, engine, SessionLocal
from app import models  # noqa: F401  (registers tables)
from app.core.config import get_settings
from app.core.security import hash_password
from app.api.routers import auth, accounts, posts, scheduler, analytics, ai, usage
from app.workers.scheduler import start_scheduler, stop_scheduler
log = logging.getLogger("socialhub")

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    if get_settings().seed_demo_user:
        db = SessionLocal()
        if not db.query(models.User).first():
            db.add(models.User(email="demo@socialhub.local", password_hash=hash_password("ChangeMe123!"), display_name="Demo User"))
            db.commit(); log.warning("Seeded DEMO user demo@socialhub.local / ChangeMe123! -- change or disable via SEED_DEMO_USER=0")
        db.close()
    start_scheduler()
    yield
    stop_scheduler()

app = FastAPI(title="SocialHub AI", version="0.3.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
for r in (auth.router, accounts.router, posts.router, scheduler.router, analytics.router, ai.router, usage.router):
    app.include_router(r)

@app.get("/health")
def health():
    return {"status": "ok", "app": "SocialHub AI", "version": "0.3.0",
            "database_url_scheme": get_settings().database_url.split(":", 1)[0],
            "openai_configured": bool(get_settings().openai_api_key)}
