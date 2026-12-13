"""Environment-based configuration. No real secrets are ever committed.

Dev database is SQLite (backend/socialhub.db). Production is PostgreSQL
via DATABASE_URL + docker-compose.yml at the repo root.
"""
import os
from functools import lru_cache

class Settings:
    app_name: str = "SocialHub AI"
    app_secret_key: str = os.environ.get("APP_SECRET_KEY", "dev-only-change-me-in-production")
    token_encryption_key: str | None = os.environ.get("TOKEN_ENCRYPTION_KEY")
    # Dev default: SQLite file next to the backend. Production: set
    # DATABASE_URL=postgresql+psycopg2://user:pass@db:5432/socialhub
    database_url: str = os.environ.get("DATABASE_URL", "sqlite:///./socialhub.db")
    redis_url: str = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
    openai_api_key: str | None = os.environ.get("OPENAI_API_KEY")
    openai_model: str = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
    # Optional OpenAI-compatible base URL. Leave unset for api.openai.com.
    # Local dev via the connected-credential shim (see docs/api-setup.md):
    #   OPENAI_BASE_URL=http://127.0.0.1:9000/v1 with any placeholder OPENAI_API_KEY.
    # The shim attaches auth from secure storage; the raw key is never in .env.
    openai_base_url: str | None = os.environ.get("OPENAI_BASE_URL")
    seed_demo_user: bool = os.environ.get("SEED_DEMO_USER", "0") == "1"
    # Provider credentials -- all optional in dev; absence => honest 501s.
    instagram_app_id: str | None = os.environ.get("INSTAGRAM_APP_ID")
    instagram_app_secret: str | None = os.environ.get("INSTAGRAM_APP_SECRET")
    instagram_redirect_uri: str | None = os.environ.get("INSTAGRAM_REDIRECT_URI")
    meta_app_id: str | None = os.environ.get("META_APP_ID")
    meta_app_secret: str | None = os.environ.get("META_APP_SECRET")
    meta_redirect_uri: str | None = os.environ.get("META_REDIRECT_URI")
    x_client_id: str | None = os.environ.get("X_CLIENT_ID")
    x_client_secret: str | None = os.environ.get("X_CLIENT_SECRET")
    x_redirect_uri: str | None = os.environ.get("X_REDIRECT_URI")
    google_client_id: str | None = os.environ.get("GOOGLE_CLIENT_ID")
    google_client_secret: str | None = os.environ.get("GOOGLE_CLIENT_SECRET")
    google_redirect_uri: str | None = os.environ.get("GOOGLE_REDIRECT_URI")
    storage_bucket: str | None = os.environ.get("STORAGE_BUCKET")

@lru_cache
def get_settings() -> Settings:
    return Settings()
