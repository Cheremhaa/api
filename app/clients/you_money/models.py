from pydantic import BaseModel


class YouMoneyPaymentResponse(BaseModel):
    payment_id: str
    confirmation_url: str
