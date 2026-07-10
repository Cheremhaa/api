from fastapi import APIRouter, Depends
from app.schemas import InviteCreateResponse, InviteDeleteResponse, InviteRegisterUser, InviteResponse, UserResponse
from app.dependencies.auth import get_current_user
from app.dependencies.services import get_invite_service
from app.db.postgres.models.user import User
from app.services.invites import InviteService
import uuid


router = APIRouter(prefix="/invites", tags=["invites"])


@router.post("", response_model=InviteCreateResponse)
async def create_invite(
    service: InviteService = Depends(get_invite_service),
    user: User = Depends(get_current_user),
):
    invite_id = await service.create_invite(user.id)
    return InviteCreateResponse(id=invite_id, company_id=user.company_id)


@router.delete("/{invite_id}", response_model=InviteDeleteResponse)
async def delete_invite(
    invite_id: uuid.UUID,
    service: InviteService = Depends(get_invite_service),
    user: User = Depends(get_current_user),
):
    deleted = await service.delete_invite(user.id, invite_id)
    return InviteDeleteResponse(deleted=deleted)


@router.get("", response_model=list[InviteResponse])
async def get_company_invites(
    service: InviteService = Depends(get_invite_service),
    user: User = Depends(get_current_user),
):
    invites = await service.get_company_invites(user.id)
    return [
        InviteResponse(
            id=uuid.UUID(doc["id"]),
            company_id=uuid.UUID(doc["company_id"])
        )
        for doc in invites
    ]



@router.post("/register", response_model=UserResponse)
async def register_user_by_invite(
    data: InviteRegisterUser,
    service: InviteService = Depends(get_invite_service),
):
    user_id = await service.register_user_by_invite(data)
    return await service.get_user_by_id(user_id)
