import uuid
from app.exceptions.invites import InviteForbidden, InviteLimitExceeded, InviteNotFound
from app.repository.invites import InviteRepository
from app.repository.plan_limits import PlanLimitsExecutor
from app.repository.limit_overrides import LimitOverridesExecutor
from app.schemas import InviteRegisterUser
from app.utils.unit_of_work import IUnitOfWork
from app.utils.auth import hash_password
from app.exceptions.users import UserEmailExist


class InviteService:
    def __init__(
        self,
        uow: IUnitOfWork,
        invites_repo: InviteRepository,
        plan_limits_repo: PlanLimitsExecutor,
        limit_overrides_repo: LimitOverridesExecutor,
    ):
        self.uow = uow
        self.invites_repo = invites_repo
        self.plan_limits_repo = plan_limits_repo
        self.limit_overrides_repo = limit_overrides_repo

    async def create_invite(self, user_id: uuid.UUID) -> uuid.UUID:
        async with self.uow:
            user = await self.uow.users.get_user_by_id(str(user_id))
            if not user or not user.is_admin:
                raise InviteForbidden()

            max_invites = await self.__get_max_invite_limit(user.company_id)
            users_count = await self.uow.users.count_users_by_company_id(str(user.company_id))
            invites_count = await self.invites_repo.count_by_company_id(user.company_id)

            if max_invites < (users_count + invites_count + 1):
                raise InviteLimitExceeded()

        return await self.invites_repo.create_invite(user.company_id)

    async def delete_invite(self, user_id: uuid.UUID, invite_id: uuid.UUID) -> bool:
        async with self.uow:
            user = await self.uow.users.get_user_by_id(str(user_id))
            if not user or not user.is_admin:
                raise InviteForbidden()

            return await self.invites_repo.delete_by_id_and_company(invite_id, user.company_id)

    async def register_user_by_invite(self, data: InviteRegisterUser) -> uuid.UUID:
        async with self.uow:
            invite = await self.invites_repo.get_by_id(data.invite_id)
            if not invite:
                raise InviteNotFound()

            user = await self.uow.users.get_user_by_email(data.email)
            if user:
                raise UserEmailExist()

            user_data = {
                "email": data.email,
                "first_name": data.first_name,
                "last_name": data.last_name,
                "middle_name": data.middle_name,
                "hashed_password": hash_password(data.password),
                "company_id": uuid.UUID(invite["company_id"]),
                "is_admin": False,
            }
            new_user = await self.uow.users.create_user(user_data)
            await self.invites_repo.delete_by_id(data.invite_id)
            await self.uow.commit()
        return new_user.id

    async def get_user_by_id(self, user_id: uuid.UUID):
        async with self.uow:
            return await self.uow.users.get_user_by_id(str(user_id))

    async def get_company_invites(self, user_id: uuid.UUID) -> list[dict]:
        async with self.uow:
            user = await self.uow.users.get_user_by_id(str(user_id))
            if not user or not user.is_admin:
                raise InviteForbidden()

        return await self.invites_repo.list_by_company_id(user.company_id)

    async def get_company_users(self, user_id: uuid.UUID):
        async with self.uow:
            user = await self.uow.users.get_user_by_id(str(user_id))
            if not user or not user.is_admin:
                raise InviteForbidden()

            return await self.uow.users.get_users_by_company_id(str(user.company_id))

    async def delete_company_user(self, user_id: uuid.UUID, target_user_id: uuid.UUID) -> bool:
        async with self.uow:
            user = await self.uow.users.get_user_by_id(str(user_id))
            if not user or not user.is_admin:
                raise InviteForbidden()

            deleted = await self.uow.users.delete_user_by_id_and_company(
                str(target_user_id), str(user.company_id)
            )
            if deleted:
                await self.uow.commit()
            return deleted

    async def __get_max_invite_limit(self, company_id: uuid.UUID) -> int:
        current = await self.__get_current_subscription(company_id)
        limits = current.get("limits", {})
        limit = limits.get("max_invite_users_in_company")
        return int(limit or 0)

    async def __get_current_subscription(self, company_id: uuid.UUID) -> dict:
        result = await self.uow.subscriptions.get_current_with_plan_by_company_id(company_id)
        if result:
            subscription, plan = result
            limits = await self.__build_limits(subscription.plan_id, subscription.id)
            return {"limits": limits, "plan_id": plan.id}

        free_plan = await self.uow.plans.get_by_name("free")
        if not free_plan:
            return {"limits": {}}
        limits = await self.plan_limits_repo.get_limits_by_plan_id(free_plan.id)
        return {"limits": limits, "plan_id": free_plan.id}

    async def __build_limits(self, plan_id: int, subscription_id: uuid.UUID) -> dict:
        default_limits = await self.plan_limits_repo.get_limits_by_plan_id(plan_id)
        overrides = await self.limit_overrides_repo.get_limits_by_subscription_id(subscription_id)
        return {**default_limits, **overrides}
