import os
from functools import lru_cache
from typing import Any

from pydantic_settings import BaseSettings
from yookassa import Configuration

ENV = os.getenv("ENV", "dev")
env_file = f".env.{ENV}" if ENV != "prod" else f".env.{ENV}"


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_NAME: str = "postgres"

    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "test"

    SECRET_KEY: str = "your-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    YOOKASSA_SHOP_ID: str = ""
    YOOKASSA_SECRET_KEY: str = ""
    YOOKASSA_RETURN_URL: str = "https://your-site.com/payment/success"

    INTERNAL_BEARER_TOKEN: str = ""
    INTERNAL_HMAC_SECRET: str = ""
    SEED_CONTROL_PLANE_DEV: bool = False

    def model_post_init(self, __context: Any) -> None:
        Configuration.configure(self.YOOKASSA_SHOP_ID, self.YOOKASSA_SECRET_KEY)

    @property
    def database_url_alembic(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    class Config:
        env_file = env_file
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
