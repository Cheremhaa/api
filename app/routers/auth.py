from fastapi import APIRouter, Depends
from app.schemas import UserCreate, Token, CreateCompanySchema, TempRegistrationIdSchema, UserLogin
from app.services.draft_registrations import DraftRegistrationService
from app.dependencies.services import get_draft_registration_service, get_user_service
from app.services.users import UserService

router = APIRouter(
    prefix="/auth",
    tags=["auth"]
)


@router.post("/registration/user", response_model=Token)
async def register(
    user_in: UserCreate,
    service: UserService = Depends(get_user_service)
):
    access_token = await service.create_admin(user_in)
    return Token(access_token=access_token)


@router.post("/login", response_model=Token)
async def login(
    user_in: UserLogin,
    service: UserService = Depends(get_user_service)
):
    access_token = await service.authenticate_user(user_in.email, user_in.password)
    return Token(access_token=access_token)


@router.post("/registration/company", response_model=TempRegistrationIdSchema)
async def create_company(
    request: CreateCompanySchema,
    service: DraftRegistrationService = Depends(get_draft_registration_service)
):
    registration_id = await service.create_company(request)
    return TempRegistrationIdSchema(id=registration_id)
