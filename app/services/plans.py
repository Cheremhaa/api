from app.db.postgres.models.plan import Plan
from app.exceptions.plans import PlanNotFound
from app.repository.plans import PlanRepository
from app.repository.plan_limits import PlanLimitsExecutor
from app.schemas.plans import PlanSchemaResponse, PlanWithLimitsResponse


class PlanService:
    def __init__(self, repo: PlanRepository, plan_limits_repo: PlanLimitsExecutor):
        self.repo = repo
        self.plan_limits_repo = plan_limits_repo

    async def get_plans(self) -> list[PlanSchemaResponse]:
        return [self.__map_to_schema_response(i) for i in await self.repo.get_all_active_plans()]

    async def get_plan_with_limits(self, plan_id: int) -> PlanWithLimitsResponse:
        plan = await self.repo.get_by_id(plan_id)
        if not plan:
            raise PlanNotFound()

        limits = await self.plan_limits_repo.get_limits_by_plan_id(plan_id)
        return PlanWithLimitsResponse(
            id=plan.id,
            name=plan.name,
            limits=limits,
        )

    @staticmethod
    def __map_to_schema_response(plan: Plan) -> PlanSchemaResponse:
        return PlanSchemaResponse(
            id=plan.id,
            name=plan.name,
            is_active=plan.is_active
        )
