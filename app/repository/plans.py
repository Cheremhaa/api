from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres.models.plan import Plan


class PlanRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_active_plans(self) -> list[Plan]:
        stmt = select(Plan).where(Plan.is_active == True)
        return [i for i in await self.db.scalars(stmt)]

    async def get_by_id(self, plan_id: int) -> Plan | None:
        stmt = select(Plan).where(Plan.id == plan_id)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Plan | None:
        stmt = select(Plan).where(Plan.name == name)
        res = await self.db.execute(stmt)
        return res.scalar_one_or_none()
