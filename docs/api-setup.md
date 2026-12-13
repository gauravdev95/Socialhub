# API Setup — all endpoints (base: http://127.0.0.1:8000)

Auth: Bearer JWT from `POST /api/auth/login` (or `/register`). All routes below need it except `/health`, `/api/auth/login`, `/api/auth/register`.

| Area | Endpoints | Status in v0.2.0 |
|---|---|---|
| Auth | POST /api/auth/login, POST /api/auth/logout, GET /api/auth/me (+ POST /api/auth/register, extra) | Working |
| Accounts | GET /api/accounts; POST /api/accounts/{instagram\|x\|facebook\|youtube}/connect; GET /api/accounts/{platform}/callback; DELETE /api/accounts/{id}; GET /api/accounts/{id}/status | Connect returns 501 until provider creds are set, then returns the real provider authorization URL. Callback exchanges the code at the provider. |
| Posts | POST/GET /api/posts; GET/PATCH/DELETE /api/posts/{id}; POST /api/posts/{id}/media (multipart, jpg/png/webp/mp4/mov, max 50 MB, stored in backend/media/); POST /api/posts/{id}/publish; POST /api/posts/{id}/retry | Working. Real publish: 501 until creds exist. `?simulate=true` runs a SIMULATED job only, post stays draft. Duplicate `idempotency_key` -> 409. |
| Scheduler | POST/GET /api/scheduler; PATCH/DELETE /api/scheduler/{id} | Working. Default timezone Asia/Kolkata. Worker marks due posts failed (not_configured) until providers exist. |
| Analytics | GET /api/analytics/overview (?sample=true for labelled sample); GET /api/analytics/platform/{platform}; GET /api/analytics/posts; GET /api/analytics/comparison; POST /api/analytics/sync | Overview/posts/comparison return stored values only. Sync: `no_accounts` when none connected, else 501 until creds exist. |
| AI | POST /api/ai/caption, /hashtags, /youtube-seo, /repurpose, /chat, /analyze-performance | Working code; 503 when OPENAI_API_KEY is unset. Structured JSON outputs. |
| Usage | GET /api/usage/overview, /platforms, /history | Working; quotas reported as null (unknown). |
| Health | GET /health | Working. |

## Rate limits
`app/core/rate_limit.py`: Retry-After parsing, exponential backoff + jitter (cap 60 s), retry only 429/5xx — never 401/403/400. No fixed quota values are assumed anywhere.
