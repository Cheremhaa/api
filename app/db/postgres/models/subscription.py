from sqlalchemy import Column, Integer, ForeignKey, DateTime, UUID
from app.db.postgres.database import Base
from sqlalchemy.orm import MappedColumn
from datetime import datetime
import uuid


class Subscription(Base):
    __tablename__ = "subscriptions"

    id: MappedColumn[uuid.UUID] = Column(UUID, primary_key=True, default=uuid.uuid4)
    company_id: MappedColumn[uuid.UUID] = Column(UUID, ForeignKey('companies.id'))
    plan_id: MappedColumn[int] = Column(Integer, ForeignKey('plans.id'), nullable=False)
    start_date: MappedColumn[datetime] = Column(DateTime, nullable=False)
    end_date: MappedColumn[datetime] = Column(DateTime, nullable=False)
