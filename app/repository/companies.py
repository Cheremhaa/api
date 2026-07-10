from sqlalchemy.ext.asyncio import AsyncSession
from app.db.postgres.models.company import Company


class CompanyRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_company(self, name: str) -> Company:
        company = Company(name=name)
        self.session.add(company)
        await self.session.flush()
        return company
