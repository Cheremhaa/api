from datetime import datetime
import uuid
from motor.motor_asyncio import AsyncIOMotorDatabase


class InviteRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["invites"]
        self._indexes_ensured = False

    async def _ensure_indexes(self) -> None:
        if self._indexes_ensured:
            return
        await self.collection.create_index(
            [("created_at", 1)],
            expireAfterSeconds=60 * 60 * 24,
        )
        await self.collection.create_index(
            [("id", 1)],
            unique=True,
        )
        await self.collection.create_index(
            [("company_id", 1)],
        )
        self._indexes_ensured = True

    async def create_invite(self, company_id: uuid.UUID) -> uuid.UUID:
        await self._ensure_indexes()
        invite_id = uuid.uuid4()
        await self.collection.insert_one(
            {
                "id": str(invite_id),
                "company_id": str(company_id),
                "created_at": datetime.utcnow(),
            }
        )
        return invite_id

    async def get_by_id(self, invite_id: uuid.UUID) -> dict | None:
        await self._ensure_indexes()
        return await self.collection.find_one({"id": str(invite_id)})

    async def count_by_company_id(self, company_id: uuid.UUID) -> int:
        await self._ensure_indexes()
        return await self.collection.count_documents({"company_id": str(company_id)})

    async def delete_by_id_and_company(self, invite_id: uuid.UUID, company_id: uuid.UUID) -> bool:
        await self._ensure_indexes()
        result = await self.collection.delete_one(
            {"id": str(invite_id), "company_id": str(company_id)}
        )
        return result.deleted_count > 0

    async def delete_by_id(self, invite_id: uuid.UUID) -> None:
        await self._ensure_indexes()
        await self.collection.delete_one({"id": str(invite_id)})

    async def list_by_company_id(self, company_id: uuid.UUID) -> list[dict]:
        await self._ensure_indexes()
        cursor = self.collection.find({"company_id": str(company_id)})
        return [doc async for doc in cursor]
