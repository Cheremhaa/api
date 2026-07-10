import uuid
from pydantic import BaseModel


class TempRegistrationIdSchema(BaseModel):
    id: uuid.UUID
