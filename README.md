# SocialHub AI — Personal Social Media Management (Development Build v0.3.1)

Private, single-user app for Gaurav Yadav / Gaurav With Ai. Platforms: Instagram, X, Facebook, YouTube only — **no WhatsApp**.

## What works now (13 Dec 2026)
- FastAPI backend: auth (JWT), posts CRUD + drafts + media upload to `backend/media/`, scheduler, analytics storage + CSV export, API usage, OpenAI AI endpoints (live-verified with gpt-4o-mini via the connected-credential shim — see DEVELOPMENT_STATUS.md for token counts and costs), real publishing adapters (YouTube upload default-private, Facebook Page post, X text post, Instagram container flow) that return honest 501s without credentials, simulated publishing (labelled SIMULATED, never published).
- Expo React Native app: Home / Accounts / Create / Analytics / Settings tabs + AI Assistant, Publishing History, Scheduling Calendar screens; configurable API base URL; dark charcoal + violet/blue theme; ESLint clean, TypeScript clean.
- Honest behaviour: OAuth/publish/analytics-sync/AI return 501/503 when credentials are missing. No fabricated analytics, no fake publishes.

## Quick start — backend
```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp ../.env.example .env   # fill in keys you have; leave provider keys blank for dev
.venv/bin/alembic upgrade head
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
# GET http://127.0.0.1:8000/health  -> {"status":"ok",...}
# Register: POST /api/auth/register  {"email": "...", "password": "min 8 chars"}
```
Tests: `.venv/bin/python -m pytest -q` (25 tests, v0.3.0).

## Quick start — mobile
```bash
cd mobile && npm install
npm run typecheck        # tsc --noEmit
npm run lint             # eslint (flat config)
npm run export           # expo export (static bundle)
npm start                # Expo Go / emulator; set API URL in Settings:
# emulator -> http://10.0.2.2:8000 ; physical device -> your PC LAN IP:8000 (never localhost)
```
Android APK: rebuilt 13 Dec 2026 — `socialhub-ai-v0.3.1.apk` (86 MB, v0.3.1 / versionCode 3, EAS build `162eaf89`), with the live backend `https://socialhub-ai-backend.onrender.com` as the default API URL, see `docs/android-build.md` and `DEVELOPMENT_STATUS.md`. Uninstall v0.3.0 first. Not yet tested on a real phone.

## Docs
- `docs/architecture.md` — Phase 0 audit, architecture, data model
- `docs/api-setup.md` — every endpoint, with honest status
- `docs/oauth-setup.md` — developer-app steps per platform
- `docs/limitations.md` — what is NOT supported / not yet built
- `docs/e2e-test-checklist.md` — end-to-end checklist (automated / manual / blocked)
- `docs/android-build.md` — APK build procedure and result
- `DEVELOPMENT_STATUS.md` — full status, tests, next phase
