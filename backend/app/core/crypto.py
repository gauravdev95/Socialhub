"""Fernet token encryption. Tokens are NEVER stored or logged in plaintext.

TOKEN_ENCRYPTION_KEY must be a urlsafe-base64 32-byte key
(generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())").
If unset in dev, an ephemeral key is generated and a warning logged -- tokens
encrypted with it will NOT survive a restart. Production must set the key.
"""
import logging, os
from cryptography.fernet import Fernet, InvalidToken
log = logging.getLogger("socialhub.crypto")
_key = os.environ.get("TOKEN_ENCRYPTION_KEY")
if _key:
    _fernet = Fernet(_key.encode())
else:
    log.warning("TOKEN_ENCRYPTION_KEY not set: using ephemeral key; encrypted tokens will not survive restart")
    _fernet = Fernet(Fernet.generate_key())

def encrypt_token(plaintext: str) -> str:
    return _fernet.encrypt(plaintext.encode()).decode()

def decrypt_token(ciphertext: str) -> str:
    try:
        return _fernet.decrypt(ciphertext.encode()).decode()
    except InvalidToken as e:
        raise ValueError("token decryption failed") from e
