from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

from config import get_settings
from app.db.postgres.models.user import User
from app.exceptions.users import UserIsNotFound
from app.services.users import UserService
from app.dependencies.services import get_user_service
from app.utils.internal_auth import (
    INTERNAL_SIGNATURE_HEADER,
    INTERNAL_TIMESTAMP_HEADER,
    has_internal_auth_configured,
    verify_internal_signature,
)

settings = get_settings()
security = HTTPBearer()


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


async def require_internal_auth(request: Request) -> None:
    if not has_internal_auth_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Internal auth is not configured",
        )

    auth_header = request.headers.get("authorization")
    if settings.INTERNAL_BEARER_TOKEN and auth_header == f"Bearer {settings.INTERNAL_BEARER_TOKEN}":
        return

    signature_header = request.headers.get(INTERNAL_SIGNATURE_HEADER)
    timestamp_header = request.headers.get(INTERNAL_TIMESTAMP_HEADER)
    if settings.INTERNAL_HMAC_SECRET and signature_header and timestamp_header:
        body = await request.body()
        if verify_internal_signature(body, signature_header, timestamp_header):
            return

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Internal authentication required",
    )
