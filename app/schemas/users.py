import uuid
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    first_name: str
    last_name: str
    middle_name: str | None = None


class UserCreate(UserBase):
    registration_id: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: uuid.UUID
    company_id: uuid.UUID
    is_admin: bool

    class Config:
        from_attributes = True


class UserListResponse(UserBase):
    id: uuid.UUID
    company_id: uuid.UUID
    is_admin: bool

    class Config:
        from_attributes = True
