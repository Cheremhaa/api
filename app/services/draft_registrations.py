from app.repository.draft_registrations import RegistrationRepository
from app.db.redis.models.draft_registrations import DraftRegistration
from app.schemas import CreateCompanySchema
import uuid


class DraftRegistrationService:
    def __init__(self, repo: RegistrationRepository):
        self.repo = repo
    
    async def create_company(self, request: CreateCompanySchema) -> uuid.UUID:
        draft = self.__map_to_db_model(request)
        await self.repo.create_registration(draft)
        return draft.id

    @staticmethod
    def __map_to_db_model(request: CreateCompanySchema) -> DraftRegistration:
        return DraftRegistration(
            id=uuid.uuid4(),
            company_name=request.name,
        )
