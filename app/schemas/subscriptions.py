from datetime import datetime
import uuid

from pydantic import BaseModel
from app.schemas.plans import PlanSchemaResponse


class CurrentSubscriptionResponse(BaseModel):
    id: uuid.UUID | None
    company_id: uuid.UUID
    plan: PlanSchemaResponse
    start_date: datetime | None
    end_date: datetime | None
    limits: dict[str, int]
