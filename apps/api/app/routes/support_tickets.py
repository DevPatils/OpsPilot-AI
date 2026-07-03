from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.support_ticket_repository import (
    SupportTicketRepository,
)
from packages.schemas.support_ticket import (
    SupportTicketCreate,
    SupportTicketRead,
    SupportTicketUpdate,
)

router = APIRouter(
    prefix="/support-tickets",
    tags=["support-tickets"],
    dependencies=[Depends(get_current_employee)],
)


@router.get("", response_model=list[SupportTicketRead])
async def list_support_tickets(db: AsyncSession = Depends(get_db)):
    return await SupportTicketRepository(db).list()


@router.post("", response_model=SupportTicketRead, status_code=201)
async def create_support_ticket(
    payload: SupportTicketCreate, db: AsyncSession = Depends(get_db)
):
    ticket = await SupportTicketRepository(db).create(**payload.model_dump())
    await db.commit()
    return ticket


@router.get("/{ticket_id}", response_model=SupportTicketRead)
async def get_support_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
    ticket = await SupportTicketRepository(db).get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    return ticket


@router.patch("/{ticket_id}", response_model=SupportTicketRead)
async def update_support_ticket(
    ticket_id: int, payload: SupportTicketUpdate, db: AsyncSession = Depends(get_db)
):
    repo = SupportTicketRepository(db)
    ticket = await repo.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    ticket = await repo.update(ticket, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return ticket


@router.delete("/{ticket_id}", status_code=204)
async def delete_support_ticket(ticket_id: int, db: AsyncSession = Depends(get_db)):
    repo = SupportTicketRepository(db)
    ticket = await repo.get(ticket_id)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Support ticket not found")
    await repo.delete(ticket)
    await db.commit()
