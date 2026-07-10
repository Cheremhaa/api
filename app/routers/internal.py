from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.database import get_session
from app.dependencies.auth import require_internal_auth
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
from app.services.control_plane import ControlPlaneService

router = APIRouter(prefix="/internal", tags=["internal"], dependencies=[Depends(require_internal_auth)])


def get_control_plane_service(session: AsyncSession = Depends(get_session)) -> ControlPlaneService:
    return ControlPlaneService(ControlPlaneRepository(session))


@router.post("/channels/pachca/resolve-ingress", response_model=ResolvePachcaIngressResponse)
async def resolve_pachca_ingress(
    payload: ResolvePachcaIngressRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
):
    try:
        return await service.resolve_pachca_ingress(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/engine/resolve-agent", response_model=ExecutionPackageResponse)
async def resolve_agent(
    payload: ResolveAgentRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
):
    try:
        return await service.resolve_agent(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/engine/budget/check", response_model=BudgetDecisionResponse)
async def check_budget(
    payload: CheckBudgetRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
    session: AsyncSession = Depends(get_session),
):
    try:
        response = await service.check_budget(payload)
        await session.commit()
        return response
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/engine/publish-readiness", response_model=PublishReadinessResponse)
async def check_publish_readiness(
    payload: PublishReadinessRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
):
    try:
        return await service.check_publish_readiness(payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/engine/api-key/validate", response_model=ValidateApiKeyResponse)
async def validate_api_key(
    payload: ValidateApiKeyRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
):
    return await service.validate_api_key(payload)


@router.post("/usage/report", status_code=status.HTTP_202_ACCEPTED)
async def report_usage(
    payload: UsageReportRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    session: AsyncSession = Depends(get_session),
):
    await service.report_usage(payload, idempotency_key=idempotency_key)
    await session.commit()
    return {"status": "accepted"}


@router.post("/incidents/tool", status_code=status.HTTP_202_ACCEPTED)
async def report_tool_incident(
    payload: IncidentRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
    session: AsyncSession = Depends(get_session),
):
    await service.report_tool_incident(payload)
    await session.commit()
    return {"status": "accepted"}


@router.post("/incidents/channel", status_code=status.HTTP_202_ACCEPTED)
async def report_channel_incident(
    payload: IncidentRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
    session: AsyncSession = Depends(get_session),
):
    await service.report_channel_incident(payload)
    await session.commit()
    return {"status": "accepted"}


@router.post("/runs/ingest", status_code=status.HTTP_202_ACCEPTED)
async def ingest_run_summary(
    payload: RunSummaryRequest,
    service: ControlPlaneService = Depends(get_control_plane_service),
    session: AsyncSession = Depends(get_session),
):
    await service.ingest_run_summary(payload)
    await session.commit()
    return {"status": "accepted"}
