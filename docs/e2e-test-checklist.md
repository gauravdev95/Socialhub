# SocialHub AI — End-to-End Test Checklist

Every item is marked: **automated** (pytest / tsc / ESLint), **manual**
(human steps on a device), or **blocked** (needs provider credentials or an
Expo account). Simulated operations are always labelled SIMULATED.

## Account connection
| # | Check | Status |
|---|-------|--------|
| 1 | Register + login + /me return 200 | automated (`tests/test_auth.py`) |
| 2 | OAuth state is HMAC-signed, 10-min TTL, single-use | automated (`tests/test_oauth_state.py`) |
| 3 | `POST /api/accounts/{platform}/connect` returns a real provider auth URL when credentials are set | manual — needs Meta/X/Google app |
| 4 | Same endpoint returns honest 501 when credentials are absent | automated (smoke test, v0.2.0) |
| 5 | Callback exchanges the code, stores the token encrypted, fetches the profile | manual — needs provider app + test account |
| 6 | Disconnect deletes the stored token | manual — needs a connected account |
| 7 | Token refresh works when the access token expires (Google refresh token, Meta long-lived exchange, X refresh) | manual — needs a connected account; code in `app/integrations/base.py` |
| 8 | Token persistence across backend restarts (Fernet key from env, not ephemeral) | manual — set `TOKEN_ENCRYPTION_KEY` and restart |

## Content creation + media
| # | Check | Status |
|---|-------|--------|
| 9 | Create post with caption validation (mobile, Zod) | automated (tsc + ESLint); manual on device |
| 10 | Duplicate idempotency_key returns 409 | automated (`tests/test_posts.py`) |
| 11 | Image upload stores the file and returns media_id | automated (smoke test, v0.2.0) |
| 12 | Unsupported media type / >50 MB file rejected | manual |
| 13 | Draft save, edit, delete | manual on device |

## Publishing
| # | Check | Status |
|---|-------|--------|
| 14 | Simulated publish returns SIMULATED and the post stays a draft | automated (smoke test, v0.2.0) |
| 15 | Real publish without credentials returns 501 and publishes nothing | automated (smoke test, v0.2.0) |
| 16 | YouTube upload defaults to private; public only with explicit `confirm_public=true` | code review — needs Google credentials + test video to verify live |
| 17 | YouTube scheduled publication (publishAt, future date) | manual — blocked on Google credentials |
| 18 | Facebook Page text post publishes and returns a provider post id | manual — blocked on Meta credentials + Page |
| 19 | X text post publishes (<=280 chars); >280 rejected before any call | automated (`tests/test_integrations.py` — validation only) |
| 20 | Instagram publish returns a clear not-configured message until public media URLs exist | code review — blocked on Meta credentials |
| 21 | Failed publish records the error per target and the post is NOT marked published | manual — blocked on credentials |
| 22 | Retry re-attempts only failed targets | manual — blocked on credentials |

## Analytics
| # | Check | Status |
|---|-------|--------|
| 23 | Overview returns honest zeros with no data (no fabricated numbers) | automated (smoke test, v0.2.0) |
| 24 | Sync with no accounts returns `no_accounts` | automated (smoke test, v0.2.0) |
| 25 | Sync stores real provider metrics + snapshots, updates last_synced_at | manual — blocked on credentials |
| 26 | CSV export contains only stored metrics | manual — blocked on credentials |
| 27 | Sample analytics are labelled SAMPLE DATA | automated (smoke test, v0.2.0) |

## AI
| # | Check | Status |
|---|-------|--------|
| 28 | Caption (Hindi) live via backend, gpt-4o-mini | **done live 13 Dec 2026** — 285 tokens, $0.000131 |
| 29 | Caption (Hinglish) live via backend, gpt-4o-mini | **done live 13 Dec 2026** — 320 tokens, $0.000152 |
| 30 | Hashtags live via backend, gpt-4o-mini | **done live 13 Dec 2026** — 108 tokens, $0.000045 |
| 31 | AI returns 503 with no key, never invents output | automated (`tests/test_auth.py` covers AI-503) |
| 32 | YouTube SEO / repurpose / chat / analyse-performance live | manual — same shim setup as 28-30, not yet run |
| 33 | Analyse-performance refuses to invent figures with no stored metrics | code review |

## Mobile / backend communication
| # | Check | Status |
|---|-------|--------|
| 34 | tsc --noEmit passes | automated — done in v0.3.0 |
| 35 | ESLint passes | automated — done in v0.3.0 |
| 36 | Expo export succeeds | automated — done in v0.3.0 |
| 37 | Mobile talks to backend on emulator (10.0.2.2:8000) and on a physical device via LAN IP / HTTPS | manual — needs a built APK (blocked: EAS login, see docs/android-build.md) |
| 38 | Alembic upgrade + downgrade + upgrade succeeds | automated — done in v0.2.0, re-run in v0.3.0 |

## Rate limits
| # | Check | Status |
|---|-------|--------|
| 39 | Retry-After parsing, backoff + jitter, retry only 429/5xx | automated (`tests/test_rate_limit.py`) |
| 40 | YouTube quota units logged per call (documented costs only) | code review — blocked on credentials |
| 41 | OpenAI usage (tokens + cost) returned per AI call | **done live** (items 28-30) |
