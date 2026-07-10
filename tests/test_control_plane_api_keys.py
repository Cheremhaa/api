from datetime import datetime, timezone
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest

module_path = Path(__file__).resolve().parents[1] / "app" / "services" / "control_plane.py"
spec = importlib.util.spec_from_file_location("test_control_plane_service", module_path)
control_plane_module = importlib.util.module_from_spec(spec)
assert spec is not None and spec.loader is not None
spec.loader.exec_module(control_plane_module)
ControlPlaneService = control_plane_module.ControlPlaneService


class FakeRepository:
    def __init__(self, api_key=None):
        self.api_key = api_key

    async def get_api_key_by_prefix(self, prefix: str):
        if self.api_key and self.api_key.prefix == prefix:
            return self.api_key
        return None


def make_api_key(**overrides):
    data = {
        "id": "key_1",
        "org_id": "org_1",
        "prefix": "ak_live_123",
        "secret_hash": "$2b$12$ETxlpWShWN3mFKkLFFdM1uiQjvG0R6B8A6uHfM6P3m6YB8G4YQJ8G",
        "principal_type": "service",
        "principal_id": "svc_1",
        "scopes": ["agents:invoke"],
        "allowed_agents": ["demo-agent"],
        "rate_limit_policy": {"rpm": 60},
        "policy_revision": "policy-v1",
        "revoked_at": None,
    }
    data.update(overrides)
    return SimpleNamespace(**data)


@pytest.mark.asyncio
async def test_validate_api_key_accepts_valid_key(monkeypatch: pytest.MonkeyPatch):
    api_key = make_api_key()
    service = ControlPlaneService(FakeRepository(api_key))
    monkeypatch.setattr(control_plane_module, "verify_password", lambda plain, hashed: plain == "secret-value")

    payload = SimpleNamespace(api_key_prefix="ak_live_123", api_key_secret="secret-value", target_agent_alias="demo-agent")
    result = await service.validate_api_key(payload)

    assert result.valid is True
    assert result.org_id == "org_1"
    assert result.principal_type == "service"
    assert result.principal_id == "svc_1"
    assert result.scopes == ["agents:invoke"]
    assert result.allowed_agents == ["demo-agent"]
    assert result.rate_limit_policy == {"rpm": 60}
    assert result.policy_revision == "policy-v1"


@pytest.mark.asyncio
async def test_validate_api_key_rejects_wrong_secret(monkeypatch: pytest.MonkeyPatch):
    service = ControlPlaneService(FakeRepository(make_api_key()))
    monkeypatch.setattr(control_plane_module, "verify_password", lambda plain, hashed: False)

    payload = SimpleNamespace(api_key_prefix="ak_live_123", api_key_secret="wrong-secret", target_agent_alias="demo-agent")
    result = await service.validate_api_key(payload)

    assert result.valid is False
    assert result.org_id == ""


@pytest.mark.asyncio
async def test_validate_api_key_rejects_revoked_key(monkeypatch: pytest.MonkeyPatch):
    service = ControlPlaneService(FakeRepository(make_api_key(revoked_at=datetime.now(timezone.utc))))
    monkeypatch.setattr(control_plane_module, "verify_password", lambda plain, hashed: True)

    payload = SimpleNamespace(api_key_prefix="ak_live_123", api_key_secret="secret-value", target_agent_alias="demo-agent")
    result = await service.validate_api_key(payload)

    assert result.valid is False


@pytest.mark.asyncio
async def test_validate_api_key_rejects_unknown_prefix(monkeypatch: pytest.MonkeyPatch):
    service = ControlPlaneService(FakeRepository())
    monkeypatch.setattr(control_plane_module, "verify_password", lambda plain, hashed: True)

    payload = SimpleNamespace(api_key_prefix="ak_unknown", api_key_secret="secret-value", target_agent_alias="demo-agent")
    result = await service.validate_api_key(payload)

    assert result.valid is False


@pytest.mark.asyncio
async def test_validate_api_key_rejects_disallowed_target_agent(monkeypatch: pytest.MonkeyPatch):
    service = ControlPlaneService(FakeRepository(make_api_key(allowed_agents=["other-agent"])))
    monkeypatch.setattr(control_plane_module, "verify_password", lambda plain, hashed: True)

    payload = SimpleNamespace(api_key_prefix="ak_live_123", api_key_secret="secret-value", target_agent_alias="demo-agent")
    result = await service.validate_api_key(payload)

    assert result.valid is False
