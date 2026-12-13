# Limitations — read before relying on this build

- **Publishing adapters are real code now (v0.3.0), but NOT live-verified.** YouTube upload (defaults private), Facebook Page text post, X text post, and Instagram container flow are implemented against the official APIs. Until provider credentials + developer apps exist, publish returns 501. Simulated runs are labelled SIMULATED and publish nothing. Instagram publishing additionally needs a publicly reachable media URL (object storage not configured yet).
- **No real OAuth connections verified yet.** Connect returns 501 until credentials are set; callback code exists and fetches the profile best-effort, but has not been verified against a live provider (no test accounts/keys were supplied).
- **No real analytics.** Overview returns stored values (zero on a fresh DB). Sample data is only shown when explicitly requested and is labelled SAMPLE DATA.
- **Instagram:** Professional account required; personal accounts cannot publish via the official API. Stories/Reels/Carousel support depends on permissions and app review.
- **X:** write access generally needs a paid API tier; free-tier limits change frequently — verify at developer.x.com.
- **Facebook:** a Page is required; personal-profile posting is not supported and is never attempted (no scraping).
- **YouTube:** Community posts are NOT claimed as supported. Uploads are quota-limited.
- **AI:** returns 503 without OPENAI_API_KEY. Live-verified 13 Dec 2026 via the connected-credential shim (gpt-4o-mini): Hindi caption 285 tokens / $0.000131, Hinglish caption 320 tokens / $0.000152, hashtags 108 tokens / $0.000045. YouTube SEO / repurpose / chat / analyse live runs are still pending.
- **No APK yet.** Local Gradle cannot download dependencies on this VM (Java HTTP through the egress proxy times out). EAS Build is configured but needs an Expo account login the user has not provided.
- **Dev DB is SQLite;** production needs PostgreSQL (docker-compose provided; Docker is not installed on this VM).
- **Scheduler is APScheduler in-process;** production needs Celery + Redis.
- **Media storage is local disk** (`backend/media/`); production needs S3/Supabase Storage. No FFmpeg processing yet.
- **No push notifications, no offline queue.** EAS Build is configured (`mobile/eas.json`) but needs an Expo account login; no build has been submitted.
