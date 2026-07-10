from pydantic import BaseModel


class PlanSchemaResponse(BaseModel):
    id: int
    name: str
    is_active: bool


class PlanWithLimitsResponse(BaseModel):
    id: int
    name: str
    limits: dict[str, int]
