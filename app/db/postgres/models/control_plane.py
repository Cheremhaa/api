from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.postgres.database import Base


class Agent(Base):
    __tablename__ = "agents"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    model: Mapped[str] = mapped_column(Text)
    instructions: Mapped[str] = mapped_column(Text)
    channels: Mapped[list] = mapped_column(JSONB, default=list)
    tools: Mapped[list] = mapped_column(JSONB, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"), onupdate=datetime.utcnow)


class AgentVersion(Base):
    __tablename__ = "agent_versions"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    agent_id: Mapped[str] = mapped_column(ForeignKey("agents.id", ondelete="CASCADE"), index=True)
    version_number: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default="draft")
    model: Mapped[str] = mapped_column(Text)
    instructions: Mapped[str] = mapped_column(Text, default="")
    skills: Mapped[list] = mapped_column(JSONB, default=list)
    tools: Mapped[list] = mapped_column(JSONB, default=list)
    channel_policy: Mapped[dict] = mapped_column(JSONB, default=dict)
    sandbox_policy: Mapped[dict] = mapped_column(JSONB, default=dict)
    budget_policy: Mapped[dict] = mapped_column(JSONB, default=dict)
    publish_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    publish_blocked_reasons: Mapped[list] = mapped_column(JSONB, default=list)
    publish_warnings: Mapped[list] = mapped_column(JSONB, default=list)
    policy_revision: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"), onupdate=datetime.utcnow)


class ChannelBinding(Base):
    __tablename__ = "channel_bindings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    agent_id: Mapped[str] = mapped_column(ForeignKey("agents.id", ondelete="CASCADE"), index=True)
    channel_kind: Mapped[str] = mapped_column(String(64), index=True)
    external_chat_id: Mapped[str] = mapped_column(Text, index=True)
    external_user_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    bot_id: Mapped[str] = mapped_column(Text)
    signing_secret: Mapped[str] = mapped_column(Text)
    pachca_org_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    agent_version_id: Mapped[str | None] = mapped_column(ForeignKey("agent_versions.id"), nullable=True)
    tool_bindings: Mapped[list] = mapped_column(JSONB, default=list)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class ApiKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    org_id: Mapped[str] = mapped_column(Text, index=True)
    prefix: Mapped[str] = mapped_column(Text, unique=True, index=True)
    secret_hash: Mapped[str] = mapped_column(Text)
    principal_type: Mapped[str] = mapped_column(String(32))
    principal_id: Mapped[str] = mapped_column(Text)
    scopes: Mapped[list] = mapped_column(JSONB, default=list)
    allowed_agents: Mapped[list] = mapped_column(JSONB, default=list)
    rate_limit_policy: Mapped[dict] = mapped_column(JSONB, default=dict)
    policy_revision: Mapped[str] = mapped_column(Text)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))


class BudgetDecision(Base):
    __tablename__ = "budget_decisions"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    org_id: Mapped[str] = mapped_column(Text, index=True)
    agent_id: Mapped[str] = mapped_column(Text, index=True)
    agent_version_id: Mapped[str] = mapped_column(Text, index=True)
    channel_kind: Mapped[str] = mapped_column(String(64))
    allowed: Mapped[bool] = mapped_column(Boolean)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    soft_limit_tokens: Mapped[int] = mapped_column(Integer, default=0)
    hard_limit_tokens: Mapped[int] = mapped_column(Integer, default=0)
    max_tool_calls: Mapped[int] = mapped_column(Integer, default=0)
    max_runtime_ms: Mapped[int] = mapped_column(Integer, default=0)
    warning_thresholds: Mapped[list] = mapped_column(JSONB, default=list)
    policy_revision: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))


class UsageEvent(Base):
    __tablename__ = "usage_events"

    idempotency_key: Mapped[str] = mapped_column(Text, primary_key=True)
    run_id: Mapped[str] = mapped_column(Text, index=True)
    org_id: Mapped[str] = mapped_column(Text, index=True)
    agent_id: Mapped[str] = mapped_column(Text, index=True)
    tokens_in_delta: Mapped[int] = mapped_column(Integer, default=0)
    tokens_out_delta: Mapped[int] = mapped_column(Integer, default=0)
    estimated_cost_delta: Mapped[float] = mapped_column(Numeric(12, 6), default=0)
    storage_delta_mb: Mapped[float | None] = mapped_column(Numeric(12, 6), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    org_id: Mapped[str] = mapped_column(Text, index=True)
    run_id: Mapped[str | None] = mapped_column(Text, nullable=True, index=True)
    agent_id: Mapped[str | None] = mapped_column(Text, nullable=True, index=True)
    channel_kind: Mapped[str | None] = mapped_column(String(64), nullable=True)
    tool_key: Mapped[str | None] = mapped_column(Text, nullable=True)
    incident_type: Mapped[str] = mapped_column(String(64))
    severity: Mapped[str] = mapped_column(String(32))
    summary: Mapped[str] = mapped_column(Text)
    provider: Mapped[str | None] = mapped_column(Text, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))


class RunIngest(Base):
    __tablename__ = "run_ingests"

    run_id: Mapped[str] = mapped_column(Text, primary_key=True)
    org_id: Mapped[str] = mapped_column(Text, index=True)
    agent_id: Mapped[str] = mapped_column(Text, index=True)
    agent_version_id: Mapped[str] = mapped_column(Text)
    instance_key: Mapped[str] = mapped_column(Text)
    channel_kind: Mapped[str] = mapped_column(String(64))
    status: Mapped[str] = mapped_column(String(32))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    first_token_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    total_latency_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tokens_in: Mapped[int | None] = mapped_column(Integer, nullable=True)
    tokens_out: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estimated_cost: Mapped[float | None] = mapped_column(Numeric(12, 6), nullable=True)
    trace_id: Mapped[str] = mapped_column(Text)
    budget_decision_id: Mapped[str | None] = mapped_column(Text, nullable=True)
    step_summaries: Mapped[list] = mapped_column(JSONB, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("NOW()"))
