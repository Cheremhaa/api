from app.db.postgres.models.payment import Payment, PaymentStatus
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import uuid


class PaymentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, payment: Payment) -> Payment:
        self.session.add(payment)
        await self.session.flush()
        await self.session.refresh(payment)
        return payment

    async def get_by_you_money_payment_id(self, payment_id: uuid.UUID) -> Payment | None:
        stmt = select(Payment).where(Payment.you_money_payment_id == payment_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_all_by_user_id(self, user_id: uuid.UUID) -> list[Payment]:
        stmt = (
            select(Payment)
            .where(Payment.user_id == user_id)
            .order_by(Payment.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_pending_by_user_id(self, user_id: uuid.UUID) -> Payment | None:
        stmt = select(Payment).where(
            Payment.user_id == user_id,
            Payment.status == PaymentStatus.CREATED,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
