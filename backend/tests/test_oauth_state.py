from app.core.oauth_state import create_oauth_state, validate_oauth_state
def test_state_validates():
    s = create_oauth_state("x", "user-1"); assert validate_oauth_state(s, "x") == "user-1"
def test_state_wrong_platform_rejected():
    s = create_oauth_state("x", "user-1"); assert validate_oauth_state(s, "youtube") is None
def test_state_tampered_rejected():
    s = create_oauth_state("x", "user-1"); assert validate_oauth_state(s + "tamper", "x") is None
