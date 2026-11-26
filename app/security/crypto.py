"""Fernet symmetric AES field-level encryption for sensitive text at rest."""
import logging
from cryptography.fernet import Fernet, InvalidToken
from app.config import settings

logger = logging.getLogger("moodmentor.security.crypto")

_fernet_instance = None


def get_fernet() -> Fernet:
    global _fernet_instance
    if _fernet_instance is None:
        key = settings.ENCRYPTION_KEY.encode() if isinstance(settings.ENCRYPTION_KEY, str) else settings.ENCRYPTION_KEY
        _fernet_instance = Fernet(key)
    return _fernet_instance


def encrypt_text(plaintext: str) -> str:
    """Encrypt sensitive journal note text using AES Fernet."""
    if not plaintext:
        return ""
    fernet = get_fernet()
    encrypted_bytes = fernet.encrypt(plaintext.encode("utf-8"))
    return encrypted_bytes.decode("utf-8")


def decrypt_text(ciphertext: str) -> str:
    """Decrypt sensitive journal note ciphertext."""
    if not ciphertext:
        return ""
    fernet = get_fernet()
    try:
        decrypted_bytes = fernet.decrypt(ciphertext.encode("utf-8"))
        return decrypted_bytes.decode("utf-8")
    except InvalidToken as exc:
        logger.error("Fernet token decryption failed: corrupted data or wrong key.")
        raise ValueError("Decryption failed: corrupted data or invalid key.") from exc
