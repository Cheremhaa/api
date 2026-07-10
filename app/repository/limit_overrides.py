from typing import Any
from motor.motor_asyncio import AsyncIOMotorDatabase
import uuid


class LimitOverridesExecutor:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["overrides_limits"]

    async def get_limits_by_subscription_id(self, subscription_id: uuid.UUID) -> dict[str, Any]:
        doc = await self.collection.find_one({"subscription_id": str(subscription_id)})
        if not doc:
            return {}
        return doc.get("limits", {})
