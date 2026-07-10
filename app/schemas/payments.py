from app.utils.payments import PaymentDuration
from pydantic import BaseModel
from enum import Enum
from datetime import datetime


class PaymentType(str, Enum):
    YouMoney = "YouMoney"


class PaymentCreate(BaseModel):
    plan_id: int
    duration: PaymentDuration
    payment_type: PaymentType = PaymentType.YouMoney


class CreatePaymentResponse(BaseModel):
    confirmation_url: str


class PaymentResponse(BaseModel):
    id: int
    plan_id: int
    amount: float
    duration: PaymentDuration
    status: int
    you_money_payment_id: str
    created_at: datetime
    user_id: str


class WebhookPaymentObject(BaseModel):
    id: str
    status: str


class WebhookNotification(BaseModel):
    type: str
    event: str
    object: WebhookPaymentObject
