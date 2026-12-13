"""All 17 tables. UUID PKs, FKs, indexes, created_at/updated_at.
OAuth tokens are stored ENCRYPTED (see app/core/crypto.py) -- never plaintext.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import (Boolean, Column, DateTime, Float, ForeignKey, Index,
                        Integer, String, Text, UniqueConstraint)
from app.database import Base

def _uuid(): return str(uuid.uuid4())
def _now(): return datetime.now(timezone.utc)

class TimestampMixin:
    created_at = Column(DateTime, default=_now, nullable=False)
    updated_at = Column(DateTime, default=_now, onupdate=_now, nullable=False)

class User(Base, TimestampMixin):
    __tablename__ = "users"
    id = Column(String(36), primary_key=True, default=_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    display_name = Column(String(255))
    timezone = Column(String(64), default="Asia/Kolkata")

class ConnectedAccount(Base, TimestampMixin):
    __tablename__ = "connected_accounts"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(32), nullable=False, index=True)  # instagram|x|facebook|youtube
    platform_user_id = Column(String(255))
    username = Column(String(255))
    display_name = Column(String(255))
    profile_url = Column(String(512))
    followers_count = Column(Integer)  # real value from provider only; NULL = unknown
    status = Column(String(32), default="disconnected")  # connected|disconnected|token_expired|error
    last_synced_at = Column(DateTime)
    __table_args__ = (UniqueConstraint("user_id", "platform", "platform_user_id", name="uq_account_user_platform"),)

class OAuthToken(Base, TimestampMixin):
    __tablename__ = "oauth_tokens"
    id = Column(String(36), primary_key=True, default=_uuid)
    account_id = Column(String(36), ForeignKey("connected_accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    access_token_encrypted = Column(Text, nullable=False)  # Fernet ciphertext only
    refresh_token_encrypted = Column(Text)
    token_type = Column(String(32), default="Bearer")
    expires_at = Column(DateTime)
    scope = Column(Text)

class SocialPost(Base, TimestampMixin):
    __tablename__ = "social_posts"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255))
    caption = Column(Text, nullable=False, default="")
    status = Column(String(32), default="draft", index=True)  # draft|scheduled|publishing|published|failed
    idempotency_key = Column(String(255), unique=True, index=True)  # duplicate protection
    scheduled_at = Column(DateTime)
    published_at = Column(DateTime)

class PostMedia(Base, TimestampMixin):
    __tablename__ = "post_media"
    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    media_type = Column(String(16), nullable=False)  # image|video
    storage_key = Column(String(512), nullable=False)
    original_filename = Column(String(255))
    width = Column(Integer); height = Column(Integer); duration_seconds = Column(Float)
    thumbnail_key = Column(String(512))

class PostPlatformTarget(Base, TimestampMixin):
    __tablename__ = "post_platform_targets"
    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    account_id = Column(String(36), ForeignKey("connected_accounts.id", ondelete="CASCADE"), nullable=True, index=True)  # NULL = platform selected but account not yet connected (demo)
    platform = Column(String(32), nullable=False)
    caption_override = Column(Text)
    status = Column(String(32), default="pending")  # pending|published|failed|skipped
    platform_post_id = Column(String(255))
    error_message = Column(Text)
    __table_args__ = (UniqueConstraint("post_id", "account_id", name="uq_target_post_account"),)

class ScheduledPost(Base, TimestampMixin):
    __tablename__ = "scheduled_posts"
    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheduled_at = Column(DateTime, nullable=False, index=True)
    timezone = Column(String(64), default="Asia/Kolkata")
    status = Column(String(32), default="scheduled", index=True)  # scheduled|cancelled|published|failed

class PublishingJob(Base, TimestampMixin):
    __tablename__ = "publishing_jobs"
    id = Column(String(36), primary_key=True, default=_uuid)
    post_id = Column(String(36), ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(32), default="queued", index=True)  # queued|running|completed|failed
    attempts = Column(Integer, default=0)

class PublishingAttempt(Base, TimestampMixin):
    __tablename__ = "publishing_attempts"
    id = Column(String(36), primary_key=True, default=_uuid)
    job_id = Column(String(36), ForeignKey("publishing_jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    target_id = Column(String(36), ForeignKey("post_platform_targets.id", ondelete="CASCADE"), index=True)
    status = Column(String(32), nullable=False)  # success|failed|not_configured
    http_status = Column(Integer)
    error_message = Column(Text)
    retry_after_seconds = Column(Float)

class AnalyticsSnapshot(Base, TimestampMixin):
    __tablename__ = "analytics_snapshots"
    id = Column(String(36), primary_key=True, default=_uuid)
    account_id = Column(String(36), ForeignKey("connected_accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    snapshot_at = Column(DateTime, default=_now, nullable=False, index=True)
    followers_count = Column(Integer)
    following_count = Column(Integer)

class PlatformMetric(Base, TimestampMixin):
    __tablename__ = "platform_metrics"
    id = Column(String(36), primary_key=True, default=_uuid)
    account_id = Column(String(36), ForeignKey("connected_accounts.id", ondelete="CASCADE"), nullable=False, index=True)
    post_id = Column(String(36), ForeignKey("social_posts.id", ondelete="SET NULL"), index=True)
    platform_post_id = Column(String(255))
    metric_name = Column(String(64), nullable=False, index=True)  # views|likes|reposts|...
    metric_value = Column(Float, nullable=False)
    recorded_at = Column(DateTime, default=_now, nullable=False, index=True)
    __table_args__ = (Index("ix_metric_account_name_time", "account_id", "metric_name", "recorded_at"),)

class ApiUsageLog(Base, TimestampMixin):
    __tablename__ = "api_usage_logs"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), index=True)
    platform = Column(String(32), nullable=False, index=True)  # instagram|x|facebook|youtube|openai
    endpoint = Column(String(255), nullable=False)
    http_status = Column(Integer)
    quota_units_used = Column(Float)  # provider-reported units only; NULL = unknown
    duration_ms = Column(Integer)

class AiGeneration(Base, TimestampMixin):
    __tablename__ = "ai_generations"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    kind = Column(String(32), nullable=False)  # caption|hashtags|youtube_seo|repurpose|chat|analyze
    prompt = Column(Text, nullable=False)
    output_text = Column(Text)
    model = Column(String(64))
    tokens_used = Column(Integer)
    prompt_tokens = Column(Integer)
    completion_tokens = Column(Integer)

class MediaAsset(Base, TimestampMixin):
    __tablename__ = "media_assets"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    storage_key = Column(String(512), nullable=False)
    media_type = Column(String(16), nullable=False)
    file_size_bytes = Column(Integer)

class NotificationEvent(Base, TimestampMixin):
    __tablename__ = "notification_events"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_type = Column(String(64), nullable=False)
    title = Column(String(255), nullable=False)
    body = Column(Text)
    is_read = Column(Boolean, default=False)

class ApplicationSetting(Base, TimestampMixin):
    __tablename__ = "application_settings"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(128), nullable=False, index=True)
    value = Column(Text)
    __table_args__ = (UniqueConstraint("user_id", "key", name="uq_setting_user_key"),)

class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"
    id = Column(String(36), primary_key=True, default=_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), index=True)
    action = Column(String(128), nullable=False, index=True)
    entity_type = Column(String(64))
    entity_id = Column(String(36))
    detail = Column(Text)  # NEVER include tokens/secrets here
