from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.employee_repository import EmployeeRepository
from packages.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from packages.shared.security import hash_password

router = APIRouter(
    prefix="/employees", tags=["employees"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[EmployeeRead])
async def list_employees(db: AsyncSession = Depends(get_db)):
    return await EmployeeRepository(db).list()


@router.post("", response_model=EmployeeRead, status_code=201)
async def create_employee(payload: EmployeeCreate, db: AsyncSession = Depends(get_db)):
    fields = payload.model_dump(exclude={"password"})
    fields["hashed_password"] = hash_password(payload.password)
    employee = await EmployeeRepository(db).create(**fields)
    await db.commit()
    return employee


@router.get("/{employee_id}", response_model=EmployeeRead)
async def get_employee(employee_id: int, db: AsyncSession = Depends(get_db)):
    employee = await EmployeeRepository(db).get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return employee


@router.patch("/{employee_id}", response_model=EmployeeRead)
async def update_employee(
    employee_id: int, payload: EmployeeUpdate, db: AsyncSession = Depends(get_db)
):
    repo = EmployeeRepository(db)
    employee = await repo.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    fields = payload.model_dump(exclude_unset=True, exclude={"password"})
    if payload.password is not None:
        fields["hashed_password"] = hash_password(payload.password)
    employee = await repo.update(employee, **fields)
    await db.commit()
    return employee


@router.delete("/{employee_id}", status_code=204)
async def delete_employee(employee_id: int, db: AsyncSession = Depends(get_db)):
    repo = EmployeeRepository(db)
    employee = await repo.get(employee_id)
    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    await repo.delete(employee)
    await db.commit()
