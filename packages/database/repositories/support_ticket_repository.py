from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import SupportTicket


class SupportTicketRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[SupportTicket]:
        result = await self.session.execute(
            select(SupportTicket).order_by(SupportTicket.id)
        )
        return list(result.scalars().all())

    async def get(self, ticket_id: int) -> SupportTicket | None:
        return await self.session.get(SupportTicket, ticket_id)

    async def create(self, **fields) -> SupportTicket:
        ticket = SupportTicket(**fields)
        self.session.add(ticket)
        await self.session.flush()
        await self.session.refresh(ticket)
        return ticket

    async def update(self, ticket: SupportTicket, **fields) -> SupportTicket:
        for key, value in fields.items():
            setattr(ticket, key, value)
        await self.session.flush()
        await self.session.refresh(ticket)
        return ticket

    async def delete(self, ticket: SupportTicket) -> None:
        await self.session.delete(ticket)
