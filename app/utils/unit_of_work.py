from abc import ABC, abstractmethod
from app.db.postgres.database import async_session_maker
from app.repository.users import UserRepository
from app.repository.companies import CompanyRepository
from app.repository.plans import PlanRepository
from app.repository.payments import PaymentRepository
from app.repository.subscriptions import SubscriptionRepository


class IUnitOfWork(ABC):
    users: UserRepository
    companies: CompanyRepository
    plans: PlanRepository
    payment_plans: PaymentRepository
    subscriptions: SubscriptionRepository

    @abstractmethod
    def __init__(self):
        ...

    @abstractmethod
    async def __aenter__(self):
        ...

    @abstractmethod
    async def __aexit__(self, *args):
        ...

    @abstractmethod
    async def commit(self):
        ...

    @abstractmethod
    async def rollback(self):
        ...


class UnitOfWork(IUnitOfWork):
    def __init__(self):
        self.session_factory = async_session_maker
        self._committed = False

    async def __aenter__(self):
        self.session = self.session_factory()
        self._committed = False
        self.users = UserRepository(self.session)
        self.companies = CompanyRepository(self.session)
        self.plans = PlanRepository(self.session)
        self.payment_plans = PaymentRepository(self.session)
        self.subscriptions = SubscriptionRepository(self.session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            await self.rollback()
        elif not self._committed:
            await self.commit()
        await self.session.close()

    async def commit(self):
        await self.session.commit()
        self._committed = True

    async def rollback(self):
        await self.session.rollback()
