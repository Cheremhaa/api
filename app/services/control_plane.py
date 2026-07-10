import uuid
from datetime import UTC, datetime

from app.db.postgres.models.control_plane import BudgetDecision, Incident, RunIngest, UsageEvent
from app.repository.control_plane import ControlPlaneRepository
from app.schemas.control_plane import (
    BudgetDecisionResponse,
    CheckBudgetRequest,
    ExecutionPackageResponse,
    IncidentRequest,
    PublishReadinessRequest,
    PublishReadinessResponse,
    ResolveAgentRequest,
    ResolvePachcaIngressRequest,
    ResolvePachcaIngressResponse,
    RunSummaryRequest,
    UsageReportRequest,
    ValidateApiKeyRequest,
    ValidateApiKeyResponse,
)
from app.utils.auth import verify_password


class ControlPlaneService:
    def __init__(self, repository: ControlPlaneRepository):
        self.repository = repository

    async def resolve_pachca_ingress(
        self,
        payload: ResolvePachcaIngressRequest,
    ) -> ResolvePachcaIngressResponse:
        binding = await self.repository.get_pachca_binding(payload.chat_id, payload.user_id)
        if not binding:
            raise ValueError("Pachca binding not found")

        return ResolvePachcaIngressResponse(
            org_id=binding.agent_id.split(":", 1)[0] if ":" in binding.agent_id else binding.agent_id,
            agent_id=binding.agent_id,
            bot_id=binding.bot_id,
            signing_secret=binding.signing_secret,
            pachca_org_id=binding.pachca_org_id,
        )

    async def resolve_agent(self, payload: ResolveAgentRequest) -> ExecutionPackageResponse:
        version = await self.repository.get_agent_version(payload.agent_id)
        if not version:
            raise ValueError("Published agent version not found")

        return ExecutionPackageResponse(
            org_id=payload.org_id,
            agent_id=payload.agent_id,
            agent_version_id=version.id,
            status=version.status,
            model=version.model,
            instructions=version.instructions,
            skills=version.skills,
            tools=version.tools,
            channel_policy=version.channel_policy,
            sandbox_policy=version.sandbox_policy,
            budget_policy=version.budget_policy,
            policy_revision=version.policy_revision,
            publish_state={
                "allowed": version.publish_allowed,
                "blocked_reasons": version.publish_blocked_reasons,
                "warnings": version.publish_warnings,
            },
            warnings=version.publish_warnings,
        )

    async def check_budget(self, payload: CheckBudgetRequest) -> BudgetDecisionResponse:
        version = await self.repository.get_agent_version(payload.agent_id, payload.agent_version_id)
        if not version:
            decision = await self._persist_budget_decision(
                payload=payload,
                agent_version_id=payload.agent_version_id,
                allowed=False,
                reason="Agent version not found",
                budget_policy={},
                policy_revision="",
            )
            return self._map_budget_decision(decision)

        budget_policy = version.budget_policy or {}
        allowed = True
        reason = None

        if not version.publish_allowed:
            allowed = False
            reason = "Agent version is not publishable"
        elif int(budget_policy.get("hard_limit_tokens", 0)) <= 0:
            allowed = False
            reason = "Hard token limit is not configured"

        decision = await self._persist_budget_decision(
            payload=payload,
            agent_version_id=version.id,
            allowed=allowed,
            reason=reason,
            budget_policy=budget_policy,
            policy_revision=version.policy_revision,
        )
        return self._map_budget_decision(decision)

    async def check_publish_readiness(self, payload: PublishReadinessRequest) -> PublishReadinessResponse:
        version = await self.repository.get_agent_version(payload.agent_id, payload.agent_version_id)
        if not version:
            raise ValueError("Agent version not found")

        return PublishReadinessResponse(
            allowed=version.publish_allowed,
            status=version.status,
            blocked_reasons=list(version.publish_blocked_reasons or []),
            warnings=list(version.publish_warnings or []),
        )

    async def validate_api_key(self, payload: ValidateApiKeyRequest) -> ValidateApiKeyResponse:
        if not payload.api_key_prefix or not payload.api_key_secret:
            return self._build_invalid_api_key_response()

        api_key = await self.repository.get_api_key_by_prefix(payload.api_key_prefix)
        if not api_key or api_key.revoked_at is not None:
            return self._build_invalid_api_key_response()

        if not verify_password(payload.api_key_secret, api_key.secret_hash):
            return self._build_invalid_api_key_response()

        allowed_agents = list(api_key.allowed_agents or [])
        if allowed_agents and payload.target_agent_alias and payload.target_agent_alias not in allowed_agents:
            return self._build_invalid_api_key_response()

        return ValidateApiKeyResponse(
            valid=True,
            org_id=api_key.org_id,
            principal_type=api_key.principal_type,
            principal_id=api_key.principal_id,
            scopes=list(api_key.scopes or []),
            allowed_agents=allowed_agents,
            rate_limit_policy=dict(api_key.rate_limit_policy or {}),
            policy_revision=api_key.policy_revision,
        )

    def _build_invalid_api_key_response(self) -> ValidateApiKeyResponse:
        return ValidateApiKeyResponse(
            valid=False,
            org_id="",
            principal_type="",
            principal_id="",
            scopes=[],
            allowed_agents=[],
            rate_limit_policy={},
            policy_revision="",
        )

    async def _persist_budget_decision(
        self,
        *,
        payload: CheckBudgetRequest,
        agent_version_id: str,
        allowed: bool,
        reason: str | None,
        budget_policy: dict,
        policy_revision: str,
    ) -> BudgetDecision:
        decision = BudgetDecision(
            id=f"bdg_{uuid.uuid4().hex}",
            org_id=payload.org_id,
            agent_id=payload.agent_id,
            agent_version_id=agent_version_id,
            channel_kind=payload.channel_kind,
            allowed=allowed,
            reason=reason,
            soft_limit_tokens=int(budget_policy.get("soft_limit_tokens", 0)),
            hard_limit_tokens=int(budget_policy.get("hard_limit_tokens", 0)),
            max_tool_calls=int(budget_policy.get("max_tool_calls", 0)),
            max_runtime_ms=int(budget_policy.get("max_runtime_ms", 0)),
            warning_thresholds=list(budget_policy.get("warning_thresholds", [])),
            policy_revision=policy_revision,
        )
        return await self.repository.create_budget_decision(decision)

    def _map_budget_decision(self, decision: BudgetDecision) -> BudgetDecisionResponse:
        return BudgetDecisionResponse(
            allowed=decision.allowed,
            budget_decision_id=decision.id,
            soft_limit_tokens=decision.soft_limit_tokens,
            hard_limit_tokens=decision.hard_limit_tokens,
            max_tool_calls=decision.max_tool_calls,
            max_runtime_ms=decision.max_runtime_ms,
            warning_thresholds=list(decision.warning_thresholds or []),
            reason=decision.reason,
        )

    async def _create_incident(self, payload: IncidentRequest) -> None:
        incident = Incident(
            id=f"inc_{uuid.uuid4().hex}",
            org_id=payload.org_id,
            run_id=payload.run_id,
            agent_id=payload.agent_id,
            channel_kind=payload.channel_kind,
            tool_key=payload.tool_key,
            incident_type=payload.incident_type,
            severity=payload.severity,
            summary=payload.summary,
            provider=payload.provider,
            occurred_at=payload.occurred_at or datetime.now(UTC),
        )
        await self.repository.create_incident(incident)

    async def report_usage(self, payload: UsageReportRequest, idempotency_key: str | None = None) -> None:
        if not idempotency_key:
            return None

        existing = await self.repository.get_usage_event(idempotency_key)
        if existing:
            return None

        event = UsageEvent(
            idempotency_key=idempotency_key,
            run_id=payload.run_id,
            org_id=payload.org_id,
            agent_id=payload.agent_id,
            tokens_in_delta=payload.tokens_in_delta,
            tokens_out_delta=payload.tokens_out_delta,
            estimated_cost_delta=payload.estimated_cost_delta,
            storage_delta_mb=payload.storage_delta_mb,
        )
        await self.repository.create_usage_event(event)
        return None

    async def report_tool_incident(self, payload: IncidentRequest) -> None:
        await self._create_incident(payload)

    async def report_channel_incident(self, payload: IncidentRequest) -> None:
        await self._create_incident(payload)

    async def ingest_run_summary(self, payload: RunSummaryRequest) -> None:
        run = RunIngest(
            run_id=payload.run_id,
            org_id=payload.org_id,
            agent_id=payload.agent_id,
            agent_version_id=payload.agent_version_id,
            instance_key=payload.instance_key,
            channel_kind=payload.channel_kind,
            status=payload.status,
            started_at=payload.started_at,
            finished_at=payload.finished_at,
            first_token_latency_ms=payload.first_token_latency_ms,
            total_latency_ms=payload.total_latency_ms,
            tokens_in=payload.tokens_in,
            tokens_out=payload.tokens_out,
            estimated_cost=payload.estimated_cost,
            trace_id=payload.trace_id,
            budget_decision_id=payload.budget_decision_id,
            step_summaries=payload.step_summaries,
        )
        await self.repository.upsert_run_ingest(run)
