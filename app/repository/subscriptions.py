from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.postgres.models.subscription import Subscription
from app.db.postgres.models.plan import Plan
from sqlalchemy import select
import uuid


class SubscriptionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, subscription: Subscription) -> Subscription:
        self.session.add(subscription)
        await self.session.flush()
        await self.session.refresh(subscription)
        return subscription

    async def get_by_company_id(self, company_id: uuid.UUID) -> Subscription | None:
        stmt = select(Subscription).where(Subscription.company_id == company_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_current_by_company_id(self, company_id: uuid.UUID) -> Subscription | None:
        now = datetime.now()
        stmt = (
            select(Subscription)
            .where(
                Subscription.company_id == company_id,
                Subscription.start_date <= now,
                Subscription.end_date >= now,
            )
            .order_by(Subscription.end_date.desc())
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_current_with_plan_by_company_id(
        self, company_id: uuid.UUID
    ) -> tuple[Subscription, Plan] | None:
        now = datetime.now()
        stmt = (
            select(Subscription, Plan)
            .join(Plan, Subscription.plan_id == Plan.id)
            .where(
                Subscription.company_id == company_id,
                Subscription.start_date <= now,
                Subscription.end_date >= now,
            )
            .order_by(Subscription.end_date.desc())
        )
        result = await self.session.execute(stmt)
        return result.first()
