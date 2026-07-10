from contextlib import contextmanager
import hashlib
import hmac
import time
from dataclasses import dataclass

import pytest
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.testclient import TestClient


INTERNAL_TIMESTAMP_HEADER = "x-internal-timestamp"
INTERNAL_SIGNATURE_HEADER = "x-internal-signature"
DEFAULT_TIMESTAMP_TOLERANCE_SECONDS = 300


@dataclass
class InternalSettings:
    INTERNAL_BEARER_TOKEN: str = ""
    INTERNAL_HMAC_SECRET: str = ""


settings = InternalSettings()


def has_internal_auth_configured() -> bool:
    return bool(settings.INTERNAL_BEARER_TOKEN or settings.INTERNAL_HMAC_SECRET)


def build_internal_signature(payload: bytes, secret: str, timestamp: str) -> str:
    signed_payload = timestamp.encode("utf-8") + b"." + payload
    return hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()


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


from fastapi import Request


async def require_internal_auth(request: Request):
    if not has_internal_auth_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Internal auth is not configured",
        )

    auth_header = request.headers.get("authorization")
    if settings.INTERNAL_BEARER_TOKEN and auth_header == f"Bearer {settings.INTERNAL_BEARER_TOKEN}":
        return

    signature_header = request.headers.get(INTERNAL_SIGNATURE_HEADER)
    timestamp_header = request.headers.get(INTERNAL_TIMESTAMP_HEADER)
    if settings.INTERNAL_HMAC_SECRET and signature_header and timestamp_header:
        body = await request.body()
        if verify_internal_signature(body, signature_header, timestamp_header):
            return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Internal authentication required",
    )


@contextmanager
def override_internal_settings(*, bearer_token: str = "", hmac_secret: str = ""):
    original_bearer = settings.INTERNAL_BEARER_TOKEN
    original_hmac = settings.INTERNAL_HMAC_SECRET
    settings.INTERNAL_BEARER_TOKEN = bearer_token
    settings.INTERNAL_HMAC_SECRET = hmac_secret
    try:
        yield settings
    finally:
        settings.INTERNAL_BEARER_TOKEN = original_bearer
        settings.INTERNAL_HMAC_SECRET = original_hmac


def create_test_client() -> TestClient:
    app = FastAPI()

    @app.get("/internal/ping", dependencies=[Depends(require_internal_auth)])
    async def ping():
        return {"status": "ok"}

    return TestClient(app)


def test_internal_auth_returns_503_without_configuration():
    client = create_test_client()

    with override_internal_settings():
        response = client.get("/internal/ping")

    assert response.status_code == 503


def test_internal_auth_returns_401_without_credentials():
    client = create_test_client()

    with override_internal_settings(bearer_token="shared-token"):
        response = client.get("/internal/ping")

    assert response.status_code == 401


def test_internal_auth_accepts_matching_bearer_token():
    client = create_test_client()

    with override_internal_settings(bearer_token="shared-token"):
        response = client.get("/internal/ping", headers={"Authorization": "Bearer shared-token"})

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_internal_auth_accepts_valid_hmac_signature():
    client = create_test_client()
    body = b""
    timestamp = "1700000000"

    with override_internal_settings(hmac_secret="topsecret"):
        signature = build_internal_signature(body, "topsecret", timestamp)
        response = client.get(
            "/internal/ping",
            headers={
                "X-Internal-Timestamp": timestamp,
                "X-Internal-Signature": signature,
            },
        )

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_internal_auth_rejects_invalid_hmac_signature():
    client = create_test_client()

    with override_internal_settings(hmac_secret="topsecret"):
        response = client.get(
            "/internal/ping",
            headers={
                "X-Internal-Timestamp": "1700000000",
                "X-Internal-Signature": "bad-signature",
            },
        )

    assert response.status_code == 401


def test_internal_auth_rejects_user_jwt_as_internal_auth():
    client = create_test_client()

    with override_internal_settings(bearer_token="shared-token"):
        response = client.get("/internal/ping", headers={"Authorization": "Bearer user-jwt-token"})

    assert response.status_code == 401


@pytest.fixture(autouse=True)
def allow_fixed_timestamp(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(time, "time", lambda: 1700000000)
