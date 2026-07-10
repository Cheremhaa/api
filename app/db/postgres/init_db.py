from sqlalchemy import select
from app.db.postgres.database import async_session_maker
from app.db.postgres.models.plan import Plan
from app.db.postgres.models.user import User
from app.db.postgres.models.company import Company
from app.db.mongo.client import get_mongo_db
import uuid


async def init_plans():
    plans_data = [
        {"name": "free", "price": 0.0, "is_active": True},
        {"name": "pro", "price": 100.0, "is_active": True},
        {"name": "pro+", "price": 200.0, "is_active": True},
        {"name": "vip", "price": 500.0, "is_active": False},
    ]
    plans_limits = {
        "free": {
             "max_invite_users_in_company": 5
        },
        "pro": {
            "max_invite_users_in_company": 50
        },
        "pro+": {
            "max_invite_users_in_company": 200
        },
        "vip": {
            "max_invite_users_in_company": 1000
        },
    }

    plan_ids_for_limits: dict[str, int] = {}

    async with async_session_maker() as session:
        async with session.begin():
            for plan_data in plans_data:
                stmt = select(Plan).where(Plan.name == plan_data["name"])
                result = await session.execute(stmt)
                existing_plan = result.scalar_one_or_none()

                if not existing_plan:
                    new_plan = Plan(**plan_data)
                    session.add(new_plan)

            for plan_data in plans_data:
                plan_name = plan_data["name"]
                stmt = select(Plan).where(Plan.name == plan_name)
                result = await session.execute(stmt)
                plan = result.scalar_one_or_none()
                if plan:
                    plan_ids_for_limits[plan_name] = plan.id

            company_id = uuid.UUID("282737b3-a9d6-4703-a016-90cf500338e0")
            company = await session.get(Company, company_id)
            if not company:
                session.add(Company(
                    id=company_id,
                    name="string",
                ))

            user_id = uuid.UUID("c078894f-305f-4cf0-9ec3-f847a7e41fc4")
            user = await session.get(User, user_id)
            if not user:
                session.add(User(
                    id=user_id,
                    email="user@example.com",
                    hashed_password="$2b$12$o5V.CD6.PJrleH/o89AaNuOyXzKJ0kxBfuu8Zx8aJdTfXResbJGpO",
                    first_name="string",
                    last_name="string",
                    middle_name="string",
                    is_admin=True,
                    company_id=company_id,
                ))
        await session.commit()

    mongo_db = get_mongo_db()
    for plan_name, plan_id in plan_ids_for_limits.items():
        limits = plans_limits.get(plan_name, {})
        await mongo_db["default_limits_plan"].update_one(
            {"plan_id": plan_id},
            {"$set": {"limits": limits}, "$setOnInsert": {"plan_id": plan_id}},
            upsert=True,
        )
