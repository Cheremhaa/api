from sqlalchemy.ext.asyncio import AsyncSession
from app.db.postgres.models.user import User
from sqlalchemy import select


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_user(self, user_data: dict) -> User:
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)

        return user
    
    async def get_user_by_email(self, email: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.email == email)
        )

        return result.scalar_one_or_none()

    async def get_user_by_id(self, user_id: str) -> User | None:
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )

        return result.scalar_one_or_none()

    async def get_users_by_company_id(self, company_id: str) -> list[User]:
        result = await self.session.execute(
            select(User).where(User.company_id == company_id)
        )
        return list(result.scalars().all())

    async def delete_user_by_id_and_company(self, user_id: str, company_id: str) -> bool:
        result = await self.session.execute(
            select(User).where(User.id == user_id, User.company_id == company_id)
        )
        user = result.scalar_one_or_none()
        if not user:
            return False

        await self.session.delete(user)
        return True

    async def count_users_by_company_id(self, company_id: str) -> int:
        result = await self.session.execute(
            select(User).where(User.company_id == company_id)
        )
        return len(result.scalars().all())
