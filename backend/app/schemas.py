"""Pydantic v2 request/response schemas with validation."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, field_validator
PLATFORMS = {"instagram", "x", "facebook", "youtube"}

class RegisterIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8)
    display_name: Optional[str] = None

class LoginIn(BaseModel):
    email: str; password: str

class TokenOut(BaseModel):
    access_token: str; token_type: str = "bearer"

class UserOut(BaseModel):
    id: str; email: str; display_name: Optional[str] = None; timezone: str = "Asia/Kolkata"

class AccountOut(BaseModel):
    id: str; platform: str; username: Optional[str] = None; display_name: Optional[str] = None
    status: str; followers_count: Optional[int] = None; last_synced_at: Optional[datetime] = None

class PostCreate(BaseModel):
    caption: str = Field(default="", max_length=10000)
    title: Optional[str] = Field(default=None, max_length=255)
    platform_targets: list[str] = Field(default_factory=list)
    idempotency_key: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    @field_validator("platform_targets")
    @classmethod
    def _valid_platforms(cls, v):
        bad = set(v) - PLATFORMS
        if bad: raise ValueError(f"unsupported platform(s): {sorted(bad)}")
        return v

class PostUpdate(BaseModel):
    caption: Optional[str] = Field(default=None, max_length=10000)
    title: Optional[str] = Field(default=None, max_length=255)
    status: Optional[str] = None

class PostOut(BaseModel):
    id: str; caption: str; title: Optional[str] = None; status: str
    scheduled_at: Optional[datetime] = None; published_at: Optional[datetime] = None

class SchedulerCreate(BaseModel):
    post_id: str; scheduled_at: datetime; timezone: str = "Asia/Kolkata"

class SchedulerUpdate(BaseModel):
    scheduled_at: Optional[datetime] = None; status: Optional[str] = None

class AiIn(BaseModel):
    prompt: str = Field(min_length=1, max_length=8000)
    platform: Optional[str] = None; language: Optional[str] = None
    @field_validator("platform")
    @classmethod
    def _plat(cls, v):
        if v and v not in PLATFORMS: raise ValueError(f"unsupported platform: {v}")
        return v

class NotConfigured(BaseModel):
    detail: str
    missing: list[str] = []
    docs: str = "docs/oauth-setup.md"
