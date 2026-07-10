from datetime import UTC, datetime

import pytest

from app.schemas.control_plane import IncidentRequest, RunSummaryRequest, UsageReportRequest
from app.services.control_plane import ControlPlaneService


class FakeRepository:
    def __init__(self):
        self.usage_events = {}
        self.incidents = []
        self.run_ingests = {}

    async def get_usage_event(self, idempotency_key: str):
        return self.usage_events.get(idempotency_key)

    async def create_usage_event(self, payload):
        self.usage_events[payload.idempotency_key] = payload
        return payload

    async def create_incident(self, payload):
        self.incidents.append(payload)
        return payload

    async def upsert_run_ingest(self, payload):
        self.run_ingests[payload.run_id] = payload
        return payload


@pytest.mark.asyncio
async def test_report_usage_is_idempotent():
    repository = FakeRepository()
    service = ControlPlaneService(repository)
    payload = UsageReportRequest(
        org_id="org_1",
        agent_id="agent_1",
        run_id="run_1",
        tokens_in_delta=10,
        tokens_out_delta=20,
        estimated_cost_delta=0.12,
        storage_delta_mb=1.5,
    )

    await service.report_usage(payload, idempotency_key="usage-1")
    await service.report_usage(payload, idempotency_key="usage-1")

    assert len(repository.usage_events) == 1
    event = repository.usage_events["usage-1"]
    assert event.run_id == "run_1"
    assert event.tokens_out_delta == 20


@pytest.mark.asyncio
async def test_report_tool_incident_inserts_record():
    repository = FakeRepository()
    service = ControlPlaneService(repository)
    payload = IncidentRequest(
        org_id="org_1",
        run_id="run_1",
        agent_id="agent_1",
        tool_key="rag_search",
        incident_type="tool_timeout",
        severity="warning",
        summary="Tool call timed out",
        provider="vector-db",
    )

    await service.report_tool_incident(payload)

    assert len(repository.incidents) == 1
    incident = repository.incidents[0]
    assert incident.tool_key == "rag_search"
    assert incident.summary == "Tool call timed out"


@pytest.mark.asyncio
async def test_report_channel_incident_inserts_record():
    repository = FakeRepository()
    service = ControlPlaneService(repository)
    payload = IncidentRequest(
        org_id="org_1",
        run_id="run_2",
        agent_id="agent_1",
        channel_kind="pachca",
        incident_type="delivery_failed",
        severity="error",
        summary="Failed to deliver channel reply",
        provider="pachca",
    )

    await service.report_channel_incident(payload)

    assert len(repository.incidents) == 1
    incident = repository.incidents[0]
    assert incident.channel_kind == "pachca"
    assert incident.summary == "Failed to deliver channel reply"


@pytest.mark.asyncio
async def test_ingest_run_summary_upserts_record():
    repository = FakeRepository()
    service = ControlPlaneService(repository)
    payload = RunSummaryRequest(
        run_id="run_1",
        org_id="org_1",
        agent_id="agent_1",
        agent_version_id="ver_1",
        instance_key="conv_1",
        channel_kind="web",
        status="completed",
        started_at=datetime.now(UTC),
        finished_at=datetime.now(UTC),
        first_token_latency_ms=150,
        total_latency_ms=800,
        tokens_in=120,
        tokens_out=250,
        estimated_cost=0.45,
        trace_id="trace_1",
        budget_decision_id="bdg_1",
        step_summaries=[{"tool": "rag_search", "status": "ok"}],
    )

    await service.ingest_run_summary(payload)
    updated = payload.model_copy(update={"status": "failed"})
    await service.ingest_run_summary(updated)

    assert len(repository.run_ingests) == 1
    assert repository.run_ingests["run_1"].status == "failed"
