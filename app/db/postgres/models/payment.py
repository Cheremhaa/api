from sqlalchemy import Integer, Float, ForeignKey, DateTime, UUID, String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.postgres.database import Base
from datetime import datetime
from enum import IntEnum
import uuid


class PaymentStatus(IntEnum):
    CREATED = 1
    CANCELED = 2
    PAID = 3


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    plan_id: Mapped[int] = mapped_column(Integer, ForeignKey("plans.id"), nullable=False, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    duration: Mapped[str] = mapped_column(String, nullable=False)
    status: Mapped[int] = mapped_column(Integer, default=PaymentStatus.CREATED, nullable=False)
    you_money_payment_id: Mapped[uuid.UUID] = mapped_column(UUID, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID, ForeignKey("users.id"), nullable=False)
