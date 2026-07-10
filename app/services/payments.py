from app.exceptions.payments import PlanNotFound, PaymentCreationFailed, PaymentNotFound, PaymentIsNotCreatedStatus, PaymentForFreePlanNotAllowed, PaymentAlreadyPending, PaymentAlreadyHasActiveSubscription
from datetime import datetime, timedelta
from app.db.postgres.models.payment import Payment, PaymentStatus
from app.db.postgres.models.subscription import Subscription
from app.clients.you_money.client import YooMoneyClient
from app.schemas.payments import CreatePaymentResponse, WebhookNotification, PaymentResponse
from app.utils.payments import PaymentDuration
from app.utils.unit_of_work import IUnitOfWork
import uuid


class PaymentService:
    def __init__(
            self,
            uow: IUnitOfWork,
            yoomoney_client: YooMoneyClient
    ):
        self.uow = uow
        self.yoomoney_client = yoomoney_client

    async def create_payment(self, plan_id: int, duration: PaymentDuration, user_id: uuid.UUID) -> CreatePaymentResponse:
        async with self.uow:
            pending_payment = await self.uow.payment_plans.get_pending_by_user_id(user_id)
            if pending_payment:
                raise PaymentAlreadyPending()

            company_id = await self.__get_company_id(user_id)
            if company_id is not None:
                active_subscription = await self.uow.subscriptions.get_current_by_company_id(company_id)
                if active_subscription:
                    raise PaymentAlreadyHasActiveSubscription()

            plan = await self.uow.plans.get_by_id(plan_id)
            if not plan:
                raise PlanNotFound()

            if plan.price == 0:
                raise PaymentForFreePlanNotAllowed()

            try:
                payment = self.yoomoney_client.create_payment(plan.price)
            except Exception as e:
                raise PaymentCreationFailed(str(e))

            new_payment = Payment(
                plan_id=plan.id,
                amount=plan.price,
                status=PaymentStatus.CREATED,
                you_money_payment_id=uuid.UUID(payment.payment_id),
                duration=duration,
                user_id=user_id,
            )
            await self.uow.payment_plans.add(
                new_payment
            )
            await self.uow.commit()

            return CreatePaymentResponse(
                confirmation_url=payment.confirmation_url
            )

    async def get_payments(self, user_id: uuid.UUID) -> list[PaymentResponse]:
        async with self.uow:
            payments = await self.uow.payment_plans.get_all_by_user_id(user_id)
            return [
                PaymentResponse(
                    id=p.id,
                    plan_id=p.plan_id,
                    amount=p.amount,
                    duration=PaymentDuration(p.duration),
                    status=p.status,
                    you_money_payment_id=str(p.you_money_payment_id),
                    created_at=p.created_at,
                    user_id=str(p.user_id),
                )
                for p in payments
            ]

    async def process_payment(self, notification: WebhookNotification) -> None:
        async with self.uow:
            payment = await self.uow.payment_plans.get_by_you_money_payment_id(uuid.UUID(notification.object.id))
            if not payment:
                raise PaymentNotFound()

            if payment.status != PaymentStatus.CREATED:
                raise PaymentIsNotCreatedStatus()

            if notification.object.status == "succeeded":
                payment.status = PaymentStatus.PAID
                start_date = datetime.now()
                end_date = self.__calculate_end_date(start_date, payment.duration)
                company_id = await self.__get_company_id(payment.user_id)
                if company_id is not None:
                    await self.__create_subscription(
                        company_id=company_id,
                        plan_id=payment.plan_id,
                        start_date=start_date,
                        end_date=end_date,
                    )
            else:
                payment.status = PaymentStatus.CANCELED

            await self.uow.commit()

    async def __create_subscription(
        self,
        company_id: uuid.UUID,
        plan_id: int,
        start_date: datetime,
        end_date: datetime,
    ) -> None:
        active_subscription = await self.uow.subscriptions.get_current_by_company_id(company_id)
        if active_subscription:
            return

        new_subscription = Subscription(
            company_id=company_id,
            plan_id=plan_id,
            start_date=start_date,
            end_date=end_date,
        )
        await self.uow.subscriptions.add(new_subscription)

    async def __get_company_id(self, user_id: uuid.UUID) -> uuid.UUID | None:
        user = await self.uow.users.get_user_by_id(str(user_id))
        if user is None:
            return None
        return user.company_id

    def __calculate_end_date(self, start_date: datetime, duration: PaymentDuration) -> datetime:
        if duration == PaymentDuration.MONTHLY:
            return start_date + timedelta(days=30)
        if duration == PaymentDuration.THREE_MONTHS:
            return start_date + timedelta(days=90)
        if duration == PaymentDuration.SIX_MONTHS:
            return start_date + timedelta(days=180)
        if duration == PaymentDuration.YEAR:
            return start_date + timedelta(days=365)
        return start_date
