# Architecture — SocialHub AI v0.2.0

## Phase 0 audit (verified 13 Dec 2026, Asia/Kolkata)
- Fresh repo: no existing `~/workspace/socialhub-ai` before this build.
- Node v24.22.1, npm 10.9.4, Python 3.12.3 — available.
- Docker NOT in PATH, no `psql`/`postgres`/`redis-server`/`expo`/`eas` in PATH.
- JDK 17 at `~/jdk17`, Android SDK at `~/android-sdk` (platform android-34, build-tools 34.0.0), reusable APK builder `~/workspace/apk-tools/build_apk.sh`.
- WoopSocial is already connected as gauravyadavgh@gmail.com with 0 social accounts linked and needs a free trial before X can link — separate, untouched by this project.

## Stack (as built)
- Mobile: Expo SDK 53, React Native 0.79, TypeScript, Expo Router, TanStack Query, Zustand, React Hook Form + Zod, Reanimated. Package `com.gauravdev95.socialhubai`.
- Backend: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic (001 initial), JWT (PyJWT), PBKDF2 password hashing, Fernet token encryption, APScheduler in-process (dev).
- Dev DB: SQLite `backend/socialhub.db`. Production: PostgreSQL via `DATABASE_URL` + `docker-compose.yml` (postgres:16 + redis:7). Models are Postgres-compatible.
- Scheduler: APScheduler checks due posts every 60 s in dev. Production path: Celery + Redis (not yet implemented).
- AI: OpenAI SDK, backend-only `OPENAI_API_KEY`, model from `OPENAI_MODEL` (default gpt-4o-mini), 30 s timeout, structured JSON (`response_format json_object`).

## Data model — 17 tables
users, connected_accounts, oauth_tokens (Fernet-encrypted), social_posts, post_media, post_platform_targets (account_id NULL = platform selected, account not yet connected), scheduled_posts, publishing_jobs, publishing_attempts, analytics_snapshots, platform_metrics, api_usage_logs, ai_generations, media_assets, notification_events, application_settings, audit_logs. All UUID PKs, FKs, indexes, created_at/updated_at. See `backend/app/models.py`.

## Honesty rules (enforced in code)
- A post is `published` only after a provider confirms it. Simulated runs keep the post a draft and are labelled SIMULATED.
- Analytics endpoints return only stored DB values; sample data is only returned with `?sample=true` and is labelled SAMPLE DATA.
- Quotas are never invented: usage endpoints return `null` for unknown quotas.
- OAuth tokens are encrypted at rest; never logged in plaintext.
