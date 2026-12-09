from __future__ import annotations

import hmac
import time
from hashlib import sha256


def issue_session(secret: str, expires_at: int) -> str:
    payload = str(expires_at)
    signature = hmac.new(secret.encode(), payload.encode(), sha256).hexdigest()
    return f"{payload}.{signature}"


def verify_session(secret: str, token: str | None, now: int | None = None) -> bool:
    if not token:
        return False
    try:
        expiry_text, supplied_signature = token.split(".", maxsplit=1)
        expiry = int(expiry_text)
    except (ValueError, TypeError):
        return False
    current_time = int(time.time()) if now is None else now
    if expiry <= current_time:
        return False
    expected_signature = hmac.new(
        secret.encode(), expiry_text.encode(), sha256
    ).hexdigest()
    return hmac.compare_digest(supplied_signature, expected_signature)
