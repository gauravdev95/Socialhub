"""Adapter tests — no network, no credentials, no live accounts.
Covers honest not-configured behaviour and validation that must fail
before any provider call is made."""
import pytest
from app.services.publishing import publish_to_platform, _configured
from app.integrations import youtube, x as x_adapter
from app.integrations.base import NotConfigured


def test_publish_simulated_never_publishes():
    ok, pid, msg = publish_to_platform(None, "youtube", "hi", [], simulate=True)
    assert ok is False and pid is None and "SIMULATED" in msg


def test_publish_without_account_is_not_configured():
    ok, pid, msg = publish_to_platform(None, "youtube", "hi", [], simulate=False)
    assert ok is False and "not_configured" in msg


def test_publish_without_credentials_is_not_configured():
    # No provider credentials are set in the test env, so _configured is False.
    assert _configured("youtube") is False
    assert _configured("x") is False
    assert _configured("instagram") is False
    assert _configured("facebook") is False


def test_youtube_upload_missing_file_raises():
    with pytest.raises(NotConfigured):
        youtube.upload_video(None, None, "/nonexistent/video.mp4", title="t")


def test_x_post_too_long_rejected_before_any_call():
    with pytest.raises(ValueError):
        x_adapter.publish_text(None, None, "x" * 281)


def test_youtube_invalid_privacy_rejected():
    with pytest.raises(ValueError):
        youtube.upload_video(None, None, "/nonexistent/video.mp4", title="t",
                             privacy_status="everyone")
