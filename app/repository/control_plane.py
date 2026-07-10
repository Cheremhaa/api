from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.models.control_plane import AgentVersion, ApiKey, BudgetDecision, ChannelBinding, Incident, RunIngest, UsageEvent


class ControlPlaneRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_pachca_binding(self, chat_id: int, user_id: int | None = None) -> ChannelBinding | None:
        stmt = select(ChannelBinding).where(
            ChannelBinding.channel_kind == "pachca",
            ChannelBinding.external_chat_id == str(chat_id),
            ChannelBinding.enabled.is_(True),
        )
        if user_id is not None:
            stmt = stmt.where(or_(ChannelBinding.external_user_id.is_(None), ChannelBinding.external_user_id == str(user_id)))
        result = await self.session.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def get_agent_version(self, agent_id: str, agent_version_id: str | None = None) -> AgentVersion | None:
        stmt = select(AgentVersion).where(AgentVersion.agent_id == agent_id)
        if agent_version_id:
            stmt = stmt.where(AgentVersion.id == agent_version_id)
        else:
            stmt = stmt.where(AgentVersion.publish_allowed.is_(True)).order_by(AgentVersion.version_number.desc())
        result = await self.session.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def get_api_key_by_prefix(self, prefix: str) -> ApiKey | None:
        stmt = select(ApiKey).where(ApiKey.prefix == prefix)
        result = await self.session.execute(stmt.limit(1))
        return result.scalar_one_or_none()

    async def create_budget_decision(self, payload: BudgetDecision) -> BudgetDecision:
        self.session.add(payload)
        await self.session.flush()
        return payload

    async def get_usage_event(self, idempotency_key: str) -> UsageEvent | None:
        return await self.session.get(UsageEvent, idempotency_key)

    async def create_usage_event(self, payload: UsageEvent) -> UsageEvent:
        self.session.add(payload)
        await self.session.flush()
        return payload

    async def create_incident(self, payload: Incident) -> Incident:
        self.session.add(payload)
        await self.session.flush()
        return payload

    async def upsert_run_ingest(self, payload: RunIngest) -> RunIngest:
        existing = await self.session.get(RunIngest, payload.run_id)
        if existing:
            existing.org_id = payload.org_id
            existing.agent_id = payload.agent_id
            existing.agent_version_id = payload.agent_version_id
            existing.instance_key = payload.instance_key
            existing.channel_kind = payload.channel_kind
            existing.status = payload.status
            existing.started_at = payload.started_at
            existing.finished_at = payload.finished_at
            existing.first_token_latency_ms = payload.first_token_latency_ms
            existing.total_latency_ms = payload.total_latency_ms
            existing.tokens_in = payload.tokens_in
            existing.tokens_out = payload.tokens_out
            existing.estimated_cost = payload.estimated_cost
            existing.trace_id = payload.trace_id
            existing.budget_decision_id = payload.budget_decision_id
            existing.step_summaries = payload.step_summaries
            await self.session.flush()
            return existing

        self.session.add(payload)
        await self.session.flush()
        return payload
