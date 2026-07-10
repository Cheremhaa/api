from typing import Any, Generator, Mapping
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from config import get_settings

settings = get_settings()

mongo_client = AsyncIOMotorClient(settings.MONGO_URI)


def get_mongo() -> Generator[AsyncIOMotorClient[Mapping[str, Any]], Any, None]:
    yield mongo_client


def get_mongo_db() -> AsyncIOMotorDatabase:
    return mongo_client[settings.MONGO_DB_NAME]
