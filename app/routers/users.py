from fastapi import APIRouter, Depends
from app.schemas import UserResponse
from app.schemas.users import UserListResponse
from app.dependencies.auth import get_current_user
from app.dependencies.services import get_user_service
from app.services.users import UserService
from app.db.postgres.models.user import User
import uuid

router = APIRouter(
    prefix="/users",
    tags=["users"]
)


@router.get("/me", response_model=UserResponse)
async def get_me(user: User = Depends(get_current_user)):
    return user


@router.get("/company", response_model=list[UserListResponse])
async def get_company_users(
    service: UserService = Depends(get_user_service),
    user: User = Depends(get_current_user),
):
    return await service.get_company_users(str(user.id))


@router.delete("/company/{user_id}", response_model=dict)
async def delete_company_user(
    user_id: uuid.UUID,
    service: UserService = Depends(get_user_service),
    user: User = Depends(get_current_user),
):
    deleted = await service.delete_company_user(str(user.id), str(user_id))
    return {"deleted": deleted}
