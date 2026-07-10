from fastapi import APIRouter, Depends
from app.db.postgres.models.user import User
from app.dependencies.auth import get_current_user
from app.dependencies.services import get_subscription_service
from app.schemas.subscriptions import CurrentSubscriptionResponse
from app.services.subscriptions import SubscriptionService

router = APIRouter(
    prefix="/subscriptions",
    tags=["subscriptions"],
)


@router.get("/current", response_model=CurrentSubscriptionResponse)
async def get_current_subscription(
    service: SubscriptionService = Depends(get_subscription_service),
    user: User = Depends(get_current_user),
):
    return await service.get_current_subscription(user.company_id)
