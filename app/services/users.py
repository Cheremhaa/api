from app.repository.draft_registrations import RegistrationRepository
from app.utils.unit_of_work import IUnitOfWork
from app.schemas import UserCreate
from app.utils.auth import hash_password, create_access_token, verify_password
from app.exceptions.draft_registrations import DraftRegistrationNotFoundException
from app.exceptions.users import UserEmailExist, InvalidCredentialsException, UserForbidden


class UserService:
    def __init__(self, uow: IUnitOfWork, reg_repo: RegistrationRepository):
        self.uow = uow
        self.reg_repo = reg_repo

    async def create_admin(self, user_in: UserCreate) -> str:
        draft = await self.reg_repo.get_registration(user_in.registration_id)
        if not draft:
            raise DraftRegistrationNotFoundException()
        
        async with self.uow:
            user = await self.uow.users.get_user_by_email(user_in.email)
            if user:
                raise UserEmailExist()
            
            company = await self.uow.companies.create_company(name=draft.company_name)
            user_data = user_in.model_dump()
            password = user_data.pop("password")
            user_data["hashed_password"] = hash_password(password)
            user_data.pop("registration_id")
            user_data["company_id"] = company.id
            user_data["is_admin"] = True
            user = await self.uow.users.create_user(user_data)
            await self.reg_repo.delete_registration(user_in.registration_id)
            return create_access_token(data={"sub": str(user.id)})

    async def get_user(self, user_id: str):
        async with self.uow:
            return await self.uow.users.get_user_by_id(user_id)

    async def get_company_users(self, user_id: str):
        async with self.uow:
            user = await self.uow.users.get_user_by_id(user_id)
            if not user or not user.is_admin:
                raise UserForbidden()
            return await self.uow.users.get_users_by_company_id(str(user.company_id))

    async def delete_company_user(self, user_id: str, target_user_id: str) -> bool:
        async with self.uow:
            user = await self.uow.users.get_user_by_id(user_id)
            if not user or not user.is_admin:
                raise UserForbidden()

            deleted = await self.uow.users.delete_user_by_id_and_company(
                target_user_id, str(user.company_id)
            )
            if deleted:
                await self.uow.commit()
            return deleted

    async def authenticate_user(self, email: str, password: str) -> str:
        async with self.uow:
            user = await self.uow.users.get_user_by_email(email)
            if not user:
                raise InvalidCredentialsException()

            if not verify_password(password, user.hashed_password):
                raise InvalidCredentialsException()

            return create_access_token(data={"sub": str(user.id)})
