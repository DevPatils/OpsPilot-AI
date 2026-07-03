from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.order_repository import OrderRepository
from packages.schemas.order import OrderCreate, OrderRead, OrderUpdate

router = APIRouter(
    prefix="/orders", tags=["orders"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[OrderRead])
async def list_orders(db: AsyncSession = Depends(get_db)):
    return await OrderRepository(db).list()


@router.post("", response_model=OrderRead, status_code=201)
async def create_order(payload: OrderCreate, db: AsyncSession = Depends(get_db)):
    order = await OrderRepository(db).create(**payload.model_dump())
    await db.commit()
    return order


@router.get("/{order_id}", response_model=OrderRead)
async def get_order(order_id: int, db: AsyncSession = Depends(get_db)):
    order = await OrderRepository(db).get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.patch("/{order_id}", response_model=OrderRead)
async def update_order(
    order_id: int, payload: OrderUpdate, db: AsyncSession = Depends(get_db)
):
    repo = OrderRepository(db)
    order = await repo.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    order = await repo.update(order, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return order


@router.delete("/{order_id}", status_code=204)
async def delete_order(order_id: int, db: AsyncSession = Depends(get_db)):
    repo = OrderRepository(db)
    order = await repo.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    await repo.delete(order)
    await db.commit()
