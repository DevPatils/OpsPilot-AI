from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.customer_repository import CustomerRepository
from packages.schemas.customer import CustomerCreate, CustomerRead, CustomerUpdate

router = APIRouter(
    prefix="/customers", tags=["customers"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[CustomerRead])
async def list_customers(db: AsyncSession = Depends(get_db)):
    return await CustomerRepository(db).list()


@router.post("", response_model=CustomerRead, status_code=201)
async def create_customer(payload: CustomerCreate, db: AsyncSession = Depends(get_db)):
    customer = await CustomerRepository(db).create(**payload.model_dump())
    await db.commit()
    return customer


@router.get("/{customer_id}", response_model=CustomerRead)
async def get_customer(customer_id: int, db: AsyncSession = Depends(get_db)):
    customer = await CustomerRepository(db).get(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


@router.patch("/{customer_id}", response_model=CustomerRead)
async def update_customer(
    customer_id: int, payload: CustomerUpdate, db: AsyncSession = Depends(get_db)
):
    repo = CustomerRepository(db)
    customer = await repo.get(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    customer = await repo.update(customer, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return customer


@router.delete("/{customer_id}", status_code=204)
async def delete_customer(customer_id: int, db: AsyncSession = Depends(get_db)):
    repo = CustomerRepository(db)
    customer = await repo.get(customer_id)
    if customer is None:
        raise HTTPException(status_code=404, detail="Customer not found")
    await repo.delete(customer)
    await db.commit()
