from pydantic import BaseModel
import uuid


class DraftRegistration(BaseModel):
    id: uuid.UUID
    company_name: str
