from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.invoice_repository import InvoiceRepository
from packages.schemas.invoice import InvoiceCreate, InvoiceRead, InvoiceUpdate

router = APIRouter(
    prefix="/invoices", tags=["invoices"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[InvoiceRead])
async def list_invoices(db: AsyncSession = Depends(get_db)):
    return await InvoiceRepository(db).list()


@router.post("", response_model=InvoiceRead, status_code=201)
async def create_invoice(payload: InvoiceCreate, db: AsyncSession = Depends(get_db)):
    invoice = await InvoiceRepository(db).create(**payload.model_dump())
    await db.commit()
    return invoice


@router.get("/{invoice_id}", response_model=InvoiceRead)
async def get_invoice(invoice_id: int, db: AsyncSession = Depends(get_db)):
    invoice = await InvoiceRepository(db).get(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@router.patch("/{invoice_id}", response_model=InvoiceRead)
async def update_invoice(
    invoice_id: int, payload: InvoiceUpdate, db: AsyncSession = Depends(get_db)
):
    repo = InvoiceRepository(db)
    invoice = await repo.get(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    invoice = await repo.update(invoice, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return invoice


@router.delete("/{invoice_id}", status_code=204)
async def delete_invoice(invoice_id: int, db: AsyncSession = Depends(get_db)):
    repo = InvoiceRepository(db)
    invoice = await repo.get(invoice_id)
    if invoice is None:
        raise HTTPException(status_code=404, detail="Invoice not found")
    await repo.delete(invoice)
    await db.commit()
