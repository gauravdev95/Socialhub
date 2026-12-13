# OAuth Setup — what the user must supply (nothing here is pre-configured)

## Instagram (via Meta)
1. Create a Meta developer app at developers.facebook.com; add the Instagram Graph API product.
2. Use a **Professional** account (Business or Creator) — personal accounts cannot publish via the API.
3. Permissions to request: `instagram_basic`, `instagram_content_publish`, `pages_read_engagement` (plus a connected Facebook Page).
4. Set redirect URI to `http://127.0.0.1:8000/api/accounts/instagram/callback` (production: your HTTPS domain).
5. App Review is required for most permissions before non-test users can connect.
6. Put `INSTAGRAM_APP_ID`, `INSTAGRAM_APP_SECRET`, `INSTAGRAM_REDIRECT_URI` in `backend/.env`.

## Facebook (Page)
1. Same Meta app; add Facebook Login + Pages API.
2. Publishing/insights require a **Facebook Page** (not a personal profile) with `pages_manage_posts`, `pages_read_engagement`, `pages_show_list`.
3. Set `META_APP_ID`, `META_APP_SECRET`, `META_REDIRECT_URI` (`.../api/accounts/facebook/callback`).

## X (Twitter)
1. Create a project/app at developer.x.com.
2. OAuth 2.0 with PKCE; scopes `tweet.read tweet.write users.read offline.access`.
3. **Important:** most write access now needs a paid X API tier (Basic or higher); the free tier is read-heavy and limited. Check current pricing at developer.x.com before relying on posting.
4. Set `X_CLIENT_ID`, `X_CLIENT_SECRET`, `X_REDIRECT_URI` (`.../api/accounts/x/callback`).

## YouTube
1. Google Cloud project; enable YouTube Data API v3 + YouTube Analytics API.
2. Create OAuth 2.0 client (Web application); scopes: `youtube.upload`, `youtube.readonly`, `yt-analytics.readonly`.
3. Set redirect URI to `.../api/accounts/youtube/callback`; add your Google account as a test user while the app is in Testing mode.
4. YouTube enforces a daily quota (quota units per operation); uploads also have per-day limits. Monitor in Google Cloud Console.
5. Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`.

## OpenAI
Set `OPENAI_API_KEY` (backend only, never in the app) and optionally `OPENAI_MODEL` (default `gpt-4o-mini`).

## Token encryption
Generate `TOKEN_ENCRYPTION_KEY`: `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Without it, tokens are encrypted with an ephemeral key that does not survive restarts.
