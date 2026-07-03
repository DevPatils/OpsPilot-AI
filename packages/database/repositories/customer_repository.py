from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Customer


class CustomerRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Customer]:
        result = await self.session.execute(select(Customer).order_by(Customer.id))
        return list(result.scalars().all())

    async def get(self, customer_id: int) -> Customer | None:
        return await self.session.get(Customer, customer_id)

    async def create(self, **fields) -> Customer:
        customer = Customer(**fields)
        self.session.add(customer)
        await self.session.flush()
        await self.session.refresh(customer)
        return customer

    async def update(self, customer: Customer, **fields) -> Customer:
        for key, value in fields.items():
            setattr(customer, key, value)
        await self.session.flush()
        await self.session.refresh(customer)
        return customer

    async def delete(self, customer: Customer) -> None:
        await self.session.delete(customer)
