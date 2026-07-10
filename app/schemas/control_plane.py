from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ResolvePachcaIngressRequest(BaseModel):
    chat_id: int
    user_id: int
    thread_message_id: int | None = None
    message_id: int | None = None


class ResolvePachcaIngressResponse(BaseModel):
    org_id: str
    agent_id: str
    bot_id: str
    signing_secret: str
    pachca_org_id: str | None = None


class ResolveAgentRequest(BaseModel):
    org_id: str
    agent_id: str
    agent_alias: str | None = None
    channel_kind: str
    channel_context: dict[str, Any]
    actor_context: dict[str, Any]
    requested_instance_key: str


class CheckBudgetRequest(BaseModel):
    org_id: str
    agent_id: str
    agent_version_id: str
    channel_kind: str
    estimated_complexity: str | None = None
    requested_budget_class: str | None = None


class BudgetDecisionResponse(BaseModel):
    allowed: bool
    budget_decision_id: str
    soft_limit_tokens: int
    hard_limit_tokens: int
    max_tool_calls: int
    max_runtime_ms: int
    warning_thresholds: list[int] = Field(default_factory=list)
    reason: str | None = None


class PublishStateSchema(BaseModel):
    allowed: bool
    blocked_reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ExecutionPackageResponse(BaseModel):
    org_id: str
    agent_id: str
    agent_version_id: str
    status: str
    model: str
    instructions: str
    skills: list[dict[str, Any]] = Field(default_factory=list)
    tools: list[dict[str, Any]] = Field(default_factory=list)
    channel_policy: dict[str, Any]
    sandbox_policy: dict[str, Any]
    budget_policy: dict[str, Any]
    policy_revision: str
    publish_state: PublishStateSchema
    warnings: list[str] = Field(default_factory=list)
    ragConfig: dict[str, Any] | None = None
    stopAfterTurn: bool | None = None
    systemPromptOverride: str | None = None


class PublishReadinessRequest(BaseModel):
    org_id: str
    agent_id: str
    agent_version_id: str
    channel_kind: str


class PublishReadinessResponse(BaseModel):
    allowed: bool
    status: str
    blocked_reasons: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ValidateApiKeyRequest(BaseModel):
    api_key_prefix: str
    api_key_secret: str
    target_agent_alias: str | None = None
    requested_conversation_key: str | None = None


class ValidateApiKeyResponse(BaseModel):
    valid: bool
    org_id: str
    principal_type: str
    principal_id: str
    scopes: list[str] = Field(default_factory=list)
    allowed_agents: list[str] = Field(default_factory=list)
    rate_limit_policy: dict[str, Any] = Field(default_factory=dict)
    policy_revision: str


class UsageReportRequest(BaseModel):
    org_id: str
    agent_id: str
    run_id: str
    tokens_in_delta: int
    tokens_out_delta: int
    estimated_cost_delta: float
    storage_delta_mb: float | None = None


class IncidentRequest(BaseModel):
    org_id: str
    run_id: str | None = None
    agent_id: str | None = None
    channel_kind: str | None = None
    tool_key: str | None = None
    incident_type: str
    severity: str
    summary: str
    provider: str | None = None
    occurred_at: datetime | None = None


class RunSummaryRequest(BaseModel):
    run_id: str
    org_id: str
    agent_id: str
    agent_version_id: str
    instance_key: str
    channel_kind: str
    status: str
    started_at: datetime
    finished_at: datetime | None = None
    first_token_latency_ms: int | None = None
    total_latency_ms: int | None = None
    tokens_in: int | None = None
    tokens_out: int | None = None
    estimated_cost: float | None = None
    trace_id: str
    budget_decision_id: str | None = None
    step_summaries: list[dict[str, Any]] = Field(default_factory=list)
