import uuid
from pydantic import BaseModel


class InviteCreateResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID


class InviteDeleteResponse(BaseModel):
    deleted: bool


class InviteResponse(BaseModel):
    id: uuid.UUID
    company_id: uuid.UUID


class InviteRegisterUser(BaseModel):
    invite_id: uuid.UUID
    email: str
    first_name: str
    last_name: str
    middle_name: str | None = None
    password: str
