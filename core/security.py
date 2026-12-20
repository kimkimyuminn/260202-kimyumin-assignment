"""학생 PIN은 salt와 함께 단방향 해시로만 보관합니다."""

import hashlib
import hmac
import secrets


def hash_pin(pin: str, salt: str | None = None) -> tuple[str, str]:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", pin.encode("utf-8"), salt.encode("utf-8"), 180_000)
    return digest.hex(), salt


def verify_pin(pin: str, expected_hash: str, salt: str) -> bool:
    actual, _ = hash_pin(pin, salt)
    return hmac.compare_digest(actual, expected_hash)
