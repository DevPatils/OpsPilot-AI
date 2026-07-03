from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Order


class OrderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Order]:
        result = await self.session.execute(select(Order).order_by(Order.id))
        return list(result.scalars().all())

    async def get(self, order_id: int) -> Order | None:
        return await self.session.get(Order, order_id)

    async def create(self, **fields) -> Order:
        order = Order(**fields)
        self.session.add(order)
        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def update(self, order: Order, **fields) -> Order:
        for key, value in fields.items():
            setattr(order, key, value)
        await self.session.flush()
        await self.session.refresh(order)
        return order

    async def delete(self, order: Order) -> None:
        await self.session.delete(order)
