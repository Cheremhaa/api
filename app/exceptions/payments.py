from starlette import status
from fastapi.exceptions import HTTPException


class PlanNotFound(HTTPException):
    def __init__(self):
        super().__init__(status_code=400, detail="Тарифный план не найден")


class PaymentCreationFailed(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=400, detail=f"Ошибка при создании платежа: {detail}")


class PaymentNotFound(HTTPException):
    def __init__(self):
        super().__init__(status_code=404, detail="Платеж не найден")


class CreatePaymentForbidden(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Только администратор компании может создавать платёж"
        )


class PaymentIsNotCreatedStatus(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'Данный платёж не имеет статус "Создан"'
        )


class PaymentForFreePlanNotAllowed(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя создать платёж для бесплатного тарифа"
        )


class PaymentAlreadyPending(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="У пользователя уже есть платёж, ожидающий оплаты"
        )


class PaymentAlreadyHasActiveSubscription(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="У пользователя уже есть активная подписка"
        )
