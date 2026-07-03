from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Invoice


class InvoiceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Invoice]:
        result = await self.session.execute(select(Invoice).order_by(Invoice.id))
        return list(result.scalars().all())

    async def get(self, invoice_id: int) -> Invoice | None:
        return await self.session.get(Invoice, invoice_id)

    async def create(self, **fields) -> Invoice:
        invoice = Invoice(**fields)
        self.session.add(invoice)
        await self.session.flush()
        await self.session.refresh(invoice)
        return invoice

    async def update(self, invoice: Invoice, **fields) -> Invoice:
        for key, value in fields.items():
            setattr(invoice, key, value)
        await self.session.flush()
        await self.session.refresh(invoice)
        return invoice

    async def delete(self, invoice: Invoice) -> None:
        await self.session.delete(invoice)
