from app.schemas.control_plane import (
    BudgetDecisionResponse,
    ExecutionPackageResponse,
    PublishReadinessResponse,
    ResolvePachcaIngressResponse,
    ValidateApiKeyResponse,
)


def test_execution_package_response_keys():
    payload = ExecutionPackageResponse(
        org_id="org_1",
        agent_id="agent_1",
        agent_version_id="ver_1",
        status="active",
        model="openai/gpt-4o",
        instructions="You are helpful.",
        skills=[],
        tools=[],
        channel_policy={"kind": "web", "mode": "new_thread", "can_stream": True},
        sandbox_policy={"kind": "virtual", "network_policy": "restricted"},
        budget_policy={"class": "standard", "soft_limit_tokens": 1000, "hard_limit_tokens": 2000, "max_tool_calls": 4, "max_runtime_ms": 30000},
        policy_revision="policy-v1",
        publish_state={"allowed": True, "blocked_reasons": [], "warnings": []},
        warnings=[],
    )

    assert set(payload.model_dump().keys()) == {
        "org_id",
        "agent_id",
        "agent_version_id",
        "status",
        "model",
        "instructions",
        "skills",
        "tools",
        "channel_policy",
        "sandbox_policy",
        "budget_policy",
        "policy_revision",
        "publish_state",
        "warnings",
        "ragConfig",
        "stopAfterTurn",
        "systemPromptOverride",
    }


def test_budget_decision_response_keys():
    payload = BudgetDecisionResponse(
        allowed=True,
        budget_decision_id="bdg_1",
        soft_limit_tokens=1000,
        hard_limit_tokens=2000,
        max_tool_calls=4,
        max_runtime_ms=30000,
        warning_thresholds=[50, 80],
        reason=None,
    )

    assert set(payload.model_dump().keys()) == {
        "allowed",
        "budget_decision_id",
        "soft_limit_tokens",
        "hard_limit_tokens",
        "max_tool_calls",
        "max_runtime_ms",
        "warning_thresholds",
        "reason",
    }


def test_resolve_pachca_ingress_response_keys():
    payload = ResolvePachcaIngressResponse(
        org_id="org_1",
        agent_id="agent_1",
        bot_id="bot_1",
        signing_secret="secret",
        pachca_org_id="pachca_org_1",
    )

    assert set(payload.model_dump().keys()) == {
        "org_id",
        "agent_id",
        "bot_id",
        "signing_secret",
        "pachca_org_id",
    }


def test_validate_api_key_response_keys():
    payload = ValidateApiKeyResponse(
        valid=True,
        org_id="org_1",
        principal_type="service",
        principal_id="svc_1",
        scopes=["agents:invoke"],
        allowed_agents=["demo-agent"],
        rate_limit_policy={"rpm": 60},
        policy_revision="policy-v1",
    )

    assert set(payload.model_dump().keys()) == {
        "valid",
        "org_id",
        "principal_type",
        "principal_id",
        "scopes",
        "allowed_agents",
        "rate_limit_policy",
        "policy_revision",
    }


def test_publish_readiness_response_keys():
    payload = PublishReadinessResponse(
        allowed=True,
        status="active",
        blocked_reasons=[],
        warnings=[],
    )

    assert set(payload.model_dump().keys()) == {
        "allowed",
        "status",
        "blocked_reasons",
        "warnings",
    }

