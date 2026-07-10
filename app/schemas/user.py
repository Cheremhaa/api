import uuid
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    middle_name: str | None = None
    is_admin: bool


class UserCreate(UserBase):
    registration_id: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: uuid.UUID
    company_id: uuid.UUID

    class Config:
        from_attributes = True
