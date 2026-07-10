from types import SimpleNamespace

import pytest

from app.schemas.control_plane import CheckBudgetRequest
from app.services.control_plane import ControlPlaneService


class FakeRepository:
    def __init__(self, version=None):
        self.version = version
        self.decisions = []

    async def get_agent_version(self, agent_id: str, agent_version_id: str | None = None):
        if self.version is None:
            return None
        if agent_version_id and self.version.id != agent_version_id:
            return None
        return self.version

    async def create_budget_decision(self, payload):
        self.decisions.append(payload)
        return payload


def make_version(**overrides):
    data = {
        "id": "ver_1",
        "publish_allowed": True,
        "budget_policy": {
            "soft_limit_tokens": 1000,
            "hard_limit_tokens": 4000,
            "max_tool_calls": 8,
            "max_runtime_ms": 120000,
            "warning_thresholds": [50, 80],
        },
        "policy_revision": "policy-v1",
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def make_payload(**overrides):
    data = {
        "org_id": "org_1",
        "agent_id": "agent_1",
        "agent_version_id": "ver_1",
        "channel_kind": "web",
        "estimated_complexity": None,
        "requested_budget_class": None,
    }
    data.update(overrides)
    return CheckBudgetRequest(**data)


@pytest.mark.asyncio
async def test_check_budget_allows_published_version():
    repository = FakeRepository(make_version())
    service = ControlPlaneService(repository)

    result = await service.check_budget(make_payload())

    assert result.allowed is True
    assert result.reason is None
    assert len(repository.decisions) == 1
    assert repository.decisions[0].allowed is True


@pytest.mark.asyncio
async def test_check_budget_blocks_unpublished_version():
    repository = FakeRepository(make_version(publish_allowed=False))
    service = ControlPlaneService(repository)

    result = await service.check_budget(make_payload())

    assert result.allowed is False
    assert result.reason == "Agent version is not publishable"
    assert repository.decisions[0].allowed is False


@pytest.mark.asyncio
async def test_check_budget_blocks_zero_hard_limit():
    repository = FakeRepository(make_version(budget_policy={"hard_limit_tokens": 0}))
    service = ControlPlaneService(repository)

    result = await service.check_budget(make_payload())

    assert result.allowed is False
    assert result.reason == "Hard token limit is not configured"
    assert repository.decisions[0].hard_limit_tokens == 0


@pytest.mark.asyncio
async def test_check_budget_blocks_missing_version():
    repository = FakeRepository(version=None)
    service = ControlPlaneService(repository)

    result = await service.check_budget(make_payload())

    assert result.allowed is False
    assert result.reason == "Agent version not found"
    assert repository.decisions[0].agent_version_id == "ver_1"
