from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.models import Employee
from packages.schemas.auth import Token
from packages.schemas.employee import EmployeeRead
from packages.shared.security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Employee).where(Employee.email == form_data.username))
    employee = result.scalar_one_or_none()
    if employee is None or not verify_password(form_data.password, employee.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_access_token(subject=str(employee.id))
    return Token(access_token=access_token)


@router.get("/me", response_model=EmployeeRead)
async def me(current_employee: Employee = Depends(get_current_employee)):
    return current_employee
