from app.repository.draft_registrations import RegistrationRepository
from app.services.draft_registrations import DraftRegistrationService
from app.repository.users import UserRepository
from app.services.users import UserService
from app.db.postgres.database import get_session
from app.db.redis.client import get_redis
import redis.asyncio as redis
from sqlalchemy.ext.asyncio import AsyncSession
from app.exceptions.users import UserIsNotFound
from fastapi import Depends
from app.db.postgres.models.user import User


from app.utils.unit_of_work import UnitOfWork, IUnitOfWork


from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from config import get_settings

settings = get_settings()
security = HTTPBearer()


def get_uow() -> IUnitOfWork:
    return UnitOfWork()


def get_draft_registration_repository(redis_client: redis.Redis = Depends(get_redis)) -> RegistrationRepository:
    return RegistrationRepository(redis_client)


def get_user_repository(session: AsyncSession = Depends(get_session)) -> UserRepository:
    return UserRepository(session)


def get_user_service(
    uow: IUnitOfWork = Depends(get_uow),
    reg_repo: RegistrationRepository = Depends(get_draft_registration_repository)
) -> UserService:
    return UserService(uow, reg_repo)


def get_draft_registration_service(repo: RegistrationRepository = Depends(get_draft_registration_repository)) -> DraftRegistrationService:
    return DraftRegistrationService(repo)


async def get_current_user_id(auth: HTTPAuthorizationCredentials = Depends(security)) -> str:
    token = auth.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
        return user_id
    except JWTError as e:
        print(f"JWT Error: {e}")
        raise credentials_exception


async def get_current_user(
    user_id: str = Depends(get_current_user_id),
    user_service: UserService = Depends(get_user_service)
) -> User:
    user = await user_service.get_user(user_id)
    if not user:
        raise UserIsNotFound()
    return user
