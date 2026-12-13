# SocialHub AI — Development Status (v0.3.0, 13 Dec 2026)

## v0.3.0 — what changed since v0.2.0
- **Git checkpoint:** repo initialised; `v0.2.0 checkpoint` commit (77 files, no secrets/venv/db tracked). Local identity only (`SocialHub AI Builder <builder@socialhub.local>`); nothing pushed anywhere.
- **OpenAI live verification — DONE.** Model default `gpt-4o-mini` everywhere (backend config, `.env.example`, docs). Raw key never read/printed/stored; backend uses the local shim (`~/workspace/supoclip/openai-shim.py`, port 9000) with a placeholder key + `OPENAI_BASE_URL` (new setting). Bug found + fixed: the OpenAI SDK crashed on the VM's malformed proxy env vars (`httpx.InvalidURL: Invalid port: ':1]'`); local-shim requests now use `httpx.Client(proxy=None, trust_env=False)`. Live results through `POST /api/ai/caption` (gpt-4o-mini): Hindi 285 tokens / $0.000131 / ~₹0.012; Hinglish 320 tokens / $0.000152 / ~₹0.014; hashtags 108 tokens / $0.000045 / ~₹0.004. Total 713 tokens, $0.000329, ~₹0.029 (pricing $0.15/1M in + $0.60/1M out; ₹ at Rs 89/$ approx). Note: the Hindi captions came back in Romanised Hindi, not Devanagari. AI endpoints now return `usage` + `model` and store the token split (Alembic `002_ai_token_split`).
- **Android APK / EAS — BUILT (see "Android APK — BUILT" below).** `mobile/eas.json` added (preview = APK, production = app-bundle). eas-cli 28.3.1 installed via npm. Expo account `gauravyadav95` connected via a stored access token (custom.expo, verified `eas whoami` = gauravyadav95). Project linked as `@gauravyadav95/socialhub-ai`, projectId `1e9c8b37-6373-4b33-9391-a8add73e6d36` (commit `6f8af09`). Local Gradle remains blocked (Java HTTP through the egress proxy times out — proven in v0.2.0). Real icon/splash designed: `assets/icon.png` + `adaptive-icon.png` (1024x1024 hub mark) + `assets/splash.png` (1280x720). App version 0.3.0, versionCode 2, package `com.gauravdev95.socialhubai`.
- **Quality:** ESLint flat config added (`mobile/eslint.config.js`, eslint 9.39.5); the 2 errors + 2 warnings found were fixed properly (Zod schemas now wired via `@hookform/resolvers`, display names added, unescaped entity reworded). `tsc --noEmit`, ESLint, and `expo export` all pass.
- **Real platform adapters (code, not live-verified):** `backend/app/integrations/` — `base.py` (proxy-safe httpx, token refresh for all 4 platforms, Retry-After + backoff + jitter, usage logging), `youtube.py` (Data API v3 + Analytics API: channel, video list, analytics, resumable upload default-private, scheduled publication via publishAt, thumbnail; Shorts never classified from filename), `meta.py` (Graph API v21.0: Instagram Professional profile/publish image-Reel-carousel/insights, Facebook Page selection/publish text-photo-video-Reel/insights), `x.py` (API v2: profile, chunked media upload, text post with 280-char validation, post metrics). Wired into the publish flow (`confirm_public` required for public YouTube uploads; a post is marked published ONLY when every target reports provider confirmation) and the analytics sync (stores real metrics + snapshots, per-account results, skipped/error states). CSV export added (`GET /api/analytics/export.csv`, stored data only). PDF export: not implemented (no PDF library in the project yet) — pending.
- **Hold / resume (13 Dec 2026):** the user briefly said not to open/touch the four social accounts; work paused on live-account activity, then the user clarified "Continue all 4" and the hold was lifted. No browser sign-in, no account opening, and no live publishing happened at any point — all platform work in v0.3.0 is code + local tests only.
- **Docs:** `docs/e2e-test-checklist.md` added (41 items: automated / manual / blocked). README, `docs/android-build.md`, `docs/limitations.md` updated for v0.3.0.

## Completed (carried from v0.2.0)
- **Backend (FastAPI):** all endpoints in the master prompt §13 — auth, accounts, posts (CRUD, media upload, publish, retry), scheduler, analytics, AI, usage, `GET /health`.
- **Database:** 17 SQLAlchemy tables, UUID PKs, FKs, indexes, timestamps; Alembic migrations `001_initial` + `002_ai_token_split`.
- **Security:** JWT auth, PBKDF2 passwords, Fernet-encrypted OAuth tokens (never logged in plaintext), HMAC-signed OAuth state (10-min TTL), rate-limit helpers (Retry-After, exponential backoff + jitter, retry 429/5xx only).
- **Scheduler:** APScheduler in-process (dev); Celery + Redis documented as the production path.
- **Mobile (Expo SDK 58, RN 0.88.2):** dark charcoal + violet/blue theme; tabs Home/Accounts/Create/Analytics/Settings; screens: Home Dashboard, Connected Accounts, Create Post (image/video pick, platform picker, AI caption, save draft, schedule, simulate publish, real publish), Analytics Dashboard, AI Assistant, Settings (configurable API URL, demo-mode toggle, credential checklist, usage), Publishing History, Scheduling Calendar; login/register with React Hook Form + Zod; loading/empty/error states; token in SecureStore.
- **Demo workflow (labelled DEVELOPMENT MODE / SAMPLE DATA):** create post → upload image → select platforms → save draft → schedule → simulated publish (SIMULATED, post stays draft, never marked published). Sample analytics only via `?sample=true`, labelled SAMPLE DATA.

## Tests executed (actual results, v0.3.0 run 13 Dec 2026)
- Backend pytest: **25 passed, 1 warning in 137 s** (was 19 in v0.2.0; +6 new adapter tests in `tests/test_integrations.py`, no network) — auth, token encryption, OAuth state, duplicate-post (idempotency 409), 429 helpers, AI-503, honest empty analytics, adapter not-configured behaviour, X 280-char validation, YouTube privacy validation.
- Frontend: **`npx tsc --noEmit` exit 0**; **ESLint exit 0** (0 errors, 0 warnings, after fixing 2 errors + 2 warnings).
- `npx expo export`: **succeeds** — `mobile/dist/`.
- Alembic: **upgrade head + downgrade base + upgrade head all succeed** on a fresh SQLite DB (head = `002_ai_token_split`). Fixed during this run: migration 002 was not idempotent (001 creates tables from current models, so the columns already existed on fresh DBs) — 002 now adds columns only when missing.
- API smoke tests (live uvicorn :8001, fresh DB, no credentials, no social accounts touched): `/health` ok (v0.3.0, openai_configured false); register 201; login + /me 200; accounts list `[]`; `POST /api/accounts/x/connect` → 501; `POST /api/ai/caption` → 503 (no key); create post 201; simulated publish 200 with SIMULATED targets and post remaining draft; analytics overview honest zeros; CSV export 200; usage quotas `null`.
- OpenAI live (via shim, see above): Hindi/Hinglish captions + hashtags all 200 with real token counts and costs.

## Android APK — BUILT (13 Dec 2026, finished 11:40 IST)
- **APK exists and is verified.** EAS Build `e0bf410a-7de6-4ce3-95f3-7ad29bf968f1`, profile `preview`, status `finished`, 11:22–11:40 IST (05:52:58–06:10:23 UTC), commit `6f8af09`. Logs: https://expo.dev/accounts/gauravyadav95/projects/socialhub-ai/builds/e0bf410a-7de6-4ce3-95f3-7ad29bf968f1
- File: `socialhub-ai-v0.3.0.apk` in the repo root — **86 MB (85.3 MB)**, verified with `aapt2 dump badging`: package `com.gauravdev95.socialhubai`, versionCode 2, versionName 0.3.0, label "SocialHub AI", launchable activity `com.gauravdev95.socialhubai.MainActivity`; valid ZIP with `AndroidManifest.xml` + `classes.dex` (1,264 entries). The APK is gitignored (`*.apk`), not committed. Download URL (Expo artifact): https://expo.dev/artifacts/eas/dOgPdnCOcctYYxnZQS3CPWLAAWOLv5PSHZ9ZMNuuHhY.apk
- How it got built: first EAS attempt `b75206fd` ERRORED in 12 s — EAS runs strict `npm ci`, which failed ERESOLVE on `@types/react ~19.0.10` vs react-native 0.88.2's peer `^19.1.1`, then on `react-native-worklets ^0.14.1` vs reanimated 4.7.1's peer `0.13.x`. Fixed in commit `6f8af09`: `@types/react ~19.2.0`, `react-native-worklets ~0.13.2`, plus `mobile/.npmrc` (`legacy-peer-deps=true`); strict `npm ci` verified passing in a clean copy, tsc 0, ESLint 0, `expo export` ok. Two transient upload failures on the way ("socket hang up" to keystore.expo.dev / storage.googleapis.com through the egress proxy) succeeded on retry; a fingerprint-upload hang-up on the successful build was non-fatal.
- **Not yet tested on a real phone** — install and smoke-test is the next step.

## Build status — Android APK
- **APK produced — see above.** Local Gradle is still blocked on this VM (Java HTTP through the egress proxy times out; proven in v0.2.0, 10 attempts); EAS cloud build is the working route.

## Known issues
1. APK built (see above) but not yet installed/tested on the user's real phone.
2. Pytest is slow (~137 s) because PBKDF2 uses 200,000 iterations; acceptable.
3. Expo SDK 58 / RN 0.88.2 / React 19.3.0 (upgraded in v0.2.0 to resolve a router mismatch).
4. `mobile/android/` is generated by prebuild and is gitignored; regenerate with `npx expo prebuild` after changing `app.json`.
5. PDF export not implemented (no PDF library yet) — pending.
6. Instagram publishing needs a publicly reachable media URL; object storage upload is not configured yet, so that path returns a clear not-configured message.
7. The Hindi caption test returned Romanised Hindi, not Devanagari — prompt wording may need tuning for Devanagari output.

## Pending (v0.3.0 remainder / next phase)
- Live OAuth verification against real provider apps (needs the credentials below) — then one publishing adapter end-to-end (YouTube first), then Meta, then X.
- Live AI verification for YouTube SEO / repurpose / chat / analyse-performance (same shim setup as the caption tests).
- PDF export, Celery + Redis scheduler, notifications, security audit, offline/poor-network testing.
- Install the APK on the user's real phone and smoke-test (login, dashboard, backend URL in Settings — the APK defaults to the emulator URL, a physical device needs the reachable backend URL).

## Required external credentials (user must supply)
1. Meta developer app — Instagram (Professional account) + Facebook Page: `INSTAGRAM_APP_ID/SECRET/REDIRECT_URI`, `META_APP_ID/SECRET/REDIRECT_URI`.
2. X developer app — `X_CLIENT_ID/SECRET/REDIRECT_URI`; note paid API tier is generally needed for writes.
3. Google Cloud OAuth — YouTube Data API v3 + Analytics API: `GOOGLE_CLIENT_ID/SECRET/REDIRECT_URI`.
4. OpenAI — live verification already done via the connected-credential shim; for production use, `OPENAI_API_KEY` on the backend only (never in the app or Git).
5. `TOKEN_ENCRYPTION_KEY` (Fernet) + `APP_SECRET_KEY` — generate, never commit.
6. Expo — DONE 13 Dec 2026: account `gauravyadav95` connected via stored access token (custom.expo connector, `~/workspace/custom-connectors/custom.expo/`); first token was rejected by Expo as invalid and was replaced by the user. Never ask for the password/token in chat; the token is stored only in the secure connector.
7. WoopSocial is a separate, already-connected integration (gauravyadavgh@gmail.com, 0 social accounts, needs a free trial before X links) — untouched by this project.

## Next phase
Install the APK on the real phone and smoke-test it first. Then supply the credentials above (Google first for YouTube), then: verify OAuth callback live → YouTube upload end-to-end (private) → Meta → X. User also wants (13 Dec 2026, voice call) separate one-tap connectors in the app — one each for YouTube, Instagram, Facebook and X — so after installing the app he can tap to connect directly, with no manual input from him, using the connected credentials; that is a follow-up feature, not yet built.
