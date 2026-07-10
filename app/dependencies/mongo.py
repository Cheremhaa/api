from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.db.mongo.client import get_mongo_db
from app.repository.plan_limits import PlanLimitsExecutor
from app.repository.limit_overrides import LimitOverridesExecutor
from app.repository.invites import InviteRepository


def get_mongo_database() -> AsyncIOMotorDatabase:
    return get_mongo_db()


def get_plan_limits_repository(
    db: AsyncIOMotorDatabase = Depends(get_mongo_database)
) -> PlanLimitsExecutor:
    return PlanLimitsExecutor(db)


def get_limit_overrides_repository(
    db: AsyncIOMotorDatabase = Depends(get_mongo_database)
) -> LimitOverridesExecutor:
    return LimitOverridesExecutor(db)


def get_invites_repository(
    db: AsyncIOMotorDatabase = Depends(get_mongo_database)
) -> InviteRepository:
    return InviteRepository(db)
