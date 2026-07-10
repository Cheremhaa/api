from typing import Any
from motor.motor_asyncio import AsyncIOMotorDatabase


class PlanLimitsExecutor:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db["default_limits_plan"]

    async def get_limits_by_plan_id(self, plan_id: int) -> dict[str, Any]:
        doc = await self.collection.find_one({"plan_id": plan_id})
        if not doc:
            return {}
        return doc.get("limits", {})
