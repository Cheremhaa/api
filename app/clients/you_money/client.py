from yookassa.domain.response import PaymentResponse
from yookassa import Payment

from app.clients.you_money.models import YouMoneyPaymentResponse
from config import get_settings
import uuid


settings = get_settings()


# Todo: по-хорошему переписать на собственный клиент, потому что sdk синхронная, а роутер вызывает сервис асинхронно.
class YooMoneyClient:
    def __init__(self):
        self.return_url = settings.YOOKASSA_RETURN_URL

    def create_payment(self, amount: float) -> YouMoneyPaymentResponse:
        payment = self.__create_payment_in_youmoney(amount)
        return YouMoneyPaymentResponse(
            payment_id=payment.id,
            confirmation_url=payment.confirmation.confirmation_url
        )

    def __create_payment_in_youmoney(self, amount: float = 0) -> PaymentResponse:
        return Payment.create({
            "amount": {
                "value": f"{amount:.2f}",
                "currency": "RUB"
            },
            "confirmation": {
                "type": "redirect",
                "return_url": self.return_url
            },
            "capture": True,
            "metadata": {}
        }, str(uuid.uuid4()))
