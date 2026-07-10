from app.db.postgres.models.user import User
from app.dependencies.auth import get_current_user
from app.exceptions.payments import CreatePaymentForbidden
from app.schemas.payments import (
    PaymentCreate,
    CreatePaymentResponse,
    WebhookNotification,
    PaymentResponse,
)
from app.dependencies.services import get_payment_service
from app.services.payments import PaymentService
from fastapi import Request, APIRouter, Depends
import uuid

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("", response_model=CreatePaymentResponse)
async def create_payment(
    data: PaymentCreate,
    service: PaymentService = Depends(get_payment_service),
    user: User = Depends(get_current_user)
):
    if not user.is_admin:
        raise CreatePaymentForbidden()

    return await service.create_payment(
        plan_id=data.plan_id,
        duration=data.duration,
        user_id=user.id
    )


@router.get("", response_model=list[PaymentResponse])
async def get_payments(
    service: PaymentService = Depends(get_payment_service),
    user: User = Depends(get_current_user),
):
    if not user.is_admin:
        raise CreatePaymentForbidden()

    return await service.get_payments(user.id)


@router.post("/yookassa/webhook")
async def yookassa_webhook(
    notification: WebhookNotification,
    service: PaymentService = Depends(get_payment_service),
):
    await service.process_payment(notification)
    return {"status": "ok"}
