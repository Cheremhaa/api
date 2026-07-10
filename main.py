from contextlib import asynccontextmanager

from app.db.postgres.database import async_session_maker
from app.db.postgres.init_db import init_plans
from app.routers.auth import router as auth_router
from app.routers.internal import router as internal_router
from app.routers.invites import router as invites_router
from app.routers.payments import router as payments_router
from app.routers.plans import router as plans_router
from app.routers.subscriptions import router as subscriptions_router
from app.routers.users import router as users_router
from app.services.control_plane_seed import seed_control_plane_dev_data
from config import get_settings
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_plans()

    if get_settings().SEED_CONTROL_PLANE_DEV:
        async with async_session_maker() as session:
            await seed_coчntrol_plane_dev_data(session)

    yield


app = FastAPI(
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    swagger_ui_parameters={"persistAuthorization": True}
)

API_PREFIX = "/api"

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(users_router, prefix=API_PREFIX)
app.include_router(payments_router, prefix=API_PREFIX)
app.include_router(plans_router, prefix=API_PREFIX)
app.include_router(internal_router, prefix=API_PREFIX)
app.include_router(subscriptions_router, prefix=API_PREFIX)
app.include_router(invites_router, prefix=API_PREFIX)


if __name__ == "__main__":
    uvicorn.run(host="0.0.0.0", port=8000, app=app)
