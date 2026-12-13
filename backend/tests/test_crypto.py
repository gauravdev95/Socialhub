from app.core.crypto import encrypt_token, decrypt_token
def test_encrypt_decrypt_roundtrip():
    ct = encrypt_token("ya29.secret-token"); assert ct != "ya29.secret-token"; assert decrypt_token(ct) == "ya29.secret-token"
def test_decrypt_bad_token_raises():
    import pytest; pytest.raises(ValueError, decrypt_token, "not-a-fernet-token")
