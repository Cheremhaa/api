import hmac
import time
from hashlib import sha256

from config import get_settings

settings = get_settings()

INTERNAL_SIGNATURE_ALGORITHM = "sha256"
INTERNAL_TIMESTAMP_HEADER = "x-internal-timestamp"
INTERNAL_SIGNATURE_HEADER = "x-internal-signature"
DEFAULT_TIMESTAMP_TOLERANCE_SECONDS = 300


def has_internal_auth_configured() -> bool:
    return bool(settings.INTERNAL_BEARER_TOKEN or settings.INTERNAL_HMAC_SECRET)


def build_internal_signature(payload: bytes, secret: str, timestamp: str) -> str:
    signed_payload = timestamp.encode("utf-8") + b"." + payload
    return hmac.new(secret.encode("utf-8"), signed_payload, sha256).hexdigest()


def has_fresh_internal_timestamp(timestamp: str, tolerance_seconds: int = DEFAULT_TIMESTAMP_TOLERANCE_SECONDS) -> bool:
    try:
        timestamp_value = int(timestamp)
    except (TypeError, ValueError):
        return False

    return abs(int(time.time()) - timestamp_value) <= tolerance_seconds


def verify_internal_signature(payload: bytes, signature: str, timestamp: str) -> bool:
    if not settings.INTERNAL_HMAC_SECRET or not has_fresh_internal_timestamp(timestamp):
        return False

    expected = build_internal_signature(payload, settings.INTERNAL_HMAC_SECRET, timestamp)
    return hmac.compare_digest(expected, signature)
