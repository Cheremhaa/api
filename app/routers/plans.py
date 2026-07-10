from app.dependencies.auth import get_current_user, get_current_user_id
from app.dependencies.services import get_plans_service
from app.db.postgres.models.user import User
from fastapi import APIRouter, Depends
from app.services.plans import PlanService
from app.schemas.plans import PlanWithLimitsResponse

router = APIRouter(
    prefix="/plans",
    tags=["plans"],
)

@router.get("/")
async def get_active_plans(
    service: PlanService = Depends(get_plans_service),
    _ = Depends(get_current_user_id)
):
    return await service.get_plans()


@router.get("/{plan_id}", response_model=PlanWithLimitsResponse)
async def get_plan_with_limits(
    plan_id: int,
    service: PlanService = Depends(get_plans_service),
    _ = Depends(get_current_user_id),
):
    return await service.get_plan_with_limits(plan_id)
