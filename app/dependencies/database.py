import redis.asyncio as redis
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.database import get_session
from app.db.redis.client import get_redis
from app.repository.draft_registrations import RegistrationRepository
from app.repository.plans import PlanRepository
from app.repository.users import UserRepository
from app.repository.payments import PaymentRepository
from app.utils.unit_of_work import UnitOfWork, IUnitOfWork


def get_uow() -> IUnitOfWork:
    return UnitOfWork()


def get_draft_registration_repository(redis_client: redis.Redis = Depends(get_redis)) -> RegistrationRepository:
    return RegistrationRepository(redis_client)


def get_user_repository(session: AsyncSession = Depends(get_session)) -> UserRepository:
    return UserRepository(session)


def get_plans_repository(session: AsyncSession = Depends(get_session)) -> PlanRepository:
    return PlanRepository(session)


def get_payment_plans_repository(session: AsyncSession = Depends(get_session)) -> PaymentRepository:
    return PaymentRepository(session)
