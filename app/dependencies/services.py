from fastapi import Depends
from app.dependencies.database import get_uow, get_draft_registration_repository, get_plans_repository
from app.repository.draft_registrations import RegistrationRepository
from app.repository.plans import PlanRepository
from app.services.draft_registrations import DraftRegistrationService
from app.services.plans import PlanService
from app.services.users import UserService
from app.services.payments import PaymentService
from app.services.subscriptions import SubscriptionService
from app.services.invites import InviteService
from app.repository.invites import InviteRepository
from app.utils.unit_of_work import IUnitOfWork
from app.clients.you_money.client import YooMoneyClient
from app.dependencies.mongo import (
    get_limit_overrides_repository,
    get_plan_limits_repository,
    get_invites_repository,
)
from app.repository.plan_limits import PlanLimitsExecutor
from app.repository.limit_overrides import LimitOverridesExecutor


def get_user_service(
    uow: IUnitOfWork = Depends(get_uow),
    reg_repo: RegistrationRepository = Depends(get_draft_registration_repository)
) -> UserService:
    return UserService(uow, reg_repo)


def get_draft_registration_service(repo: RegistrationRepository = Depends(get_draft_registration_repository)) -> DraftRegistrationService:
    return DraftRegistrationService(repo)


def get_plans_service(
    repo: PlanRepository = Depends(get_plans_repository),
    plan_limits_repo: PlanLimitsExecutor = Depends(get_plan_limits_repository),
) -> PlanService:
    return PlanService(repo, plan_limits_repo)


def get_yoomoney_client() -> YooMoneyClient:
    return YooMoneyClient()


def get_payment_service(
    uow: IUnitOfWork = Depends(get_uow),
    yoomoney_client: YooMoneyClient = Depends(get_yoomoney_client)
) -> PaymentService:
    return PaymentService(
        uow,
        yoomoney_client=yoomoney_client
    )


def get_subscription_service(
    uow: IUnitOfWork = Depends(get_uow),
    plan_limits_repo: PlanLimitsExecutor = Depends(get_plan_limits_repository),
    limit_overrides_repo: LimitOverridesExecutor = Depends(get_limit_overrides_repository),
) -> SubscriptionService:
    return SubscriptionService(
        uow=uow,
        plan_limits_repo=plan_limits_repo,
        limit_overrides_repo=limit_overrides_repo,
    )


def get_invite_service(
    uow: IUnitOfWork = Depends(get_uow),
    invites_repo: InviteRepository = Depends(get_invites_repository),
    plan_limits_repo: PlanLimitsExecutor = Depends(get_plan_limits_repository),
    limit_overrides_repo: LimitOverridesExecutor = Depends(get_limit_overrides_repository),
) -> InviteService:
    return InviteService(
        uow=uow,
        invites_repo=invites_repo,
        plan_limits_repo=plan_limits_repo,
        limit_overrides_repo=limit_overrides_repo,
    )
