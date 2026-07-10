from typing import Any
import uuid

from app.exceptions.subscriptions import SubscriptionNotFound
from app.repository.limit_overrides import LimitOverridesExecutor
from app.repository.plan_limits import PlanLimitsExecutor
from app.schemas.subscriptions import CurrentSubscriptionResponse
from app.schemas.plans import PlanSchemaResponse
from app.utils.unit_of_work import IUnitOfWork


class SubscriptionService:
    def __init__(
        self,
        uow: IUnitOfWork,
        plan_limits_repo: PlanLimitsExecutor,
        limit_overrides_repo: LimitOverridesExecutor,
    ):
        self.uow = uow
        self.plan_limits_repo = plan_limits_repo
        self.limit_overrides_repo = limit_overrides_repo

    async def get_current_subscription(self, company_id: uuid.UUID) -> CurrentSubscriptionResponse:
        async with self.uow:
            result = await self.uow.subscriptions.get_current_with_plan_by_company_id(company_id)
            if result:
                subscription, plan = result
                limits = await self.__build_limits(subscription.plan_id, subscription.id)

                return CurrentSubscriptionResponse(
                    id=subscription.id,
                    company_id=subscription.company_id,
                    plan=PlanSchemaResponse(
                        id=plan.id,
                        name=plan.name,
                        is_active=plan.is_active,
                    ),
                    start_date=subscription.start_date,
                    end_date=subscription.end_date,
                    limits=limits,
                )

            free_plan = await self.uow.plans.get_by_name("free")
            if not free_plan:
                raise SubscriptionNotFound()

            limits = await self.plan_limits_repo.get_limits_by_plan_id(free_plan.id)

            return CurrentSubscriptionResponse(
                id=None,
                company_id=company_id,
                plan=PlanSchemaResponse(
                    id=free_plan.id,
                    name=free_plan.name,
                    is_active=free_plan.is_active,
                ),
                start_date=None,
                end_date=None,
                limits=limits,
            )

    async def __build_limits(self, plan_id: int, subscription_id: uuid.UUID) -> dict[str, Any]:
        default_limits = await self.plan_limits_repo.get_limits_by_plan_id(plan_id)
        overrides = await self.limit_overrides_repo.get_limits_by_subscription_id(subscription_id)
        return {**default_limits, **overrides}
