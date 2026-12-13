# SocialHub AI — Build Report, Phases 0–2 (updated 13 Dec 2026)

This report covers the foundation build (Phases 0, 1, 2) plus the expanded
Steps 1–7 run the same day. Full live status: see DEVELOPMENT_STATUS.md.

## What was built
- Backend: FastAPI + SQLAlchemy + Alembic, 17 tables, all §13 endpoints,
  JWT auth, Fernet token encryption, HMAC OAuth state, rate-limit helpers,
  OpenAI integration (backend-only key), APScheduler dev scheduler,
  media upload to backend/media/, simulated publishing (labelled SIMULATED).
- Mobile: Expo SDK 58 / RN 0.88.2 / TypeScript / Expo Router, dark theme,
  5 bottom tabs + AI Assistant, Publishing History, Scheduling Calendar,
  login/register, configurable API base URL.
- Docs: README, architecture, api-setup, oauth-setup, limitations,
  android-build; .env.example with every §17 placeholder; docker-compose.yml.

## What was verified (commands + results)
- `backend/.venv/bin/python -m pytest -q` → 19 passed, 1 warning (run twice).
- `mobile: npx tsc --noEmit` → exit 0.
- `mobile: npx expo export` → succeeds, dist/ 5.8 MB.
- `alembic upgrade head / downgrade base / upgrade head` → all succeed.
- Live uvicorn curl smoke tests → /health ok; register/login/me 200;
  X connect 501 (not configured); create post + schedule 201; AI caption 503
  (no key); media upload 200; simulated publish 200, post stays draft.
- `npx expo prebuild --platform android` → succeeds (mobile/android/).
- ESLint: not configured (no config file) — no lint run possible.

## What is NOT yet built (Phases 3–9)
Live OAuth verification, real publishing adapters, real analytics sync +
CSV/PDF export, live AI verification, Celery + Redis scheduler,
notifications, security audit, release-signed APK.

## Android APK
No APK exists yet. 10 attempts: daemon IPv4 issue fixed, Gradle 9.4.1
pre-downloaded, proxy systemProps supplied, Hatch CA imported into the JDK
cacerts — then plugin resolution still failed. Root cause proven with a
plain-Java HttpURLConnection test: Java HTTP through the egress proxy times
out on read (curl to the same URL returns 200). Gradle cannot download
dependencies on this VM. Build on a machine with direct internet or via
EAS Build. Exact commands: docs/android-build.md.

## Credentials / developer-app steps the user must supply
1. Meta developer app (Instagram Professional + Facebook Page):
   INSTAGRAM_APP_ID/SECRET/REDIRECT_URI, META_APP_ID/SECRET/REDIRECT_URI.
2. X developer app: X_CLIENT_ID/SECRET/REDIRECT_URI (paid tier needed for writes).
3. Google Cloud OAuth (YouTube Data API v3 + Analytics API):
   GOOGLE_CLIENT_ID/SECRET/REDIRECT_URI.
4. OpenAI: OPENAI_API_KEY (backend only), optional OPENAI_MODEL.
5. TOKEN_ENCRYPTION_KEY (Fernet) + APP_SECRET_KEY.
Full per-platform steps: docs/oauth-setup.md.

## v0.3.0 addendum (13 Dec 2026)
See DEVELOPMENT_STATUS.md for the full v0.3.0 record: 25 pytest passed, ESLint + tsc + expo export clean, OpenAI live-verified via shim (gpt-4o-mini, 713 tokens / $0.000329 for 3 calls), real YouTube/Meta/X adapter code (not live-verified), EAS configured but blocked on Expo login, no APK yet.
