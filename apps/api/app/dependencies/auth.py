import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.db import get_db
from packages.database.models import Employee
from packages.shared.security import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


async def get_current_employee(
    token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)
) -> Employee:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        employee_id = decode_access_token(token)
    except jwt.PyJWTError:
        raise credentials_exception

    employee = await db.get(Employee, int(employee_id))
    if employee is None:
        raise credentials_exception
    return employee
