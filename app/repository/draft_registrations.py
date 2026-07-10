import redis.asyncio as redis
from app.db.redis.models.draft_registrations import DraftRegistration


class RegistrationRepository:
    __EXP_TIME_FOR_REGISTRATION_DRAFT_IN_SECONDS = 60 * 15

    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client

    async def create_registration(self, draft: DraftRegistration):
        await self.redis.set(
            str(draft.id),
            draft.model_dump_json(),
            ex=self.__EXP_TIME_FOR_REGISTRATION_DRAFT_IN_SECONDS
        )

    async def get_registration(self, registration_id: str) -> DraftRegistration | None:
        draft_json = await self.redis.get(registration_id)
        if draft_json is None:
            return None
        return DraftRegistration.model_validate_json(draft_json)

    async def delete_registration(self, registration_id: str) -> int | None:
        return await self.redis.delete(registration_id)

    async def delete_registration(self, registration_id: str) -> None:
        await self.redis.delete(registration_id)
