from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Employee


class EmployeeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Employee]:
        result = await self.session.execute(select(Employee).order_by(Employee.id))
        return list(result.scalars().all())

    async def get(self, employee_id: int) -> Employee | None:
        return await self.session.get(Employee, employee_id)

    async def create(self, **fields) -> Employee:
        employee = Employee(**fields)
        self.session.add(employee)
        await self.session.flush()
        await self.session.refresh(employee)
        return employee

    async def update(self, employee: Employee, **fields) -> Employee:
        for key, value in fields.items():
            setattr(employee, key, value)
        await self.session.flush()
        await self.session.refresh(employee)
        return employee

    async def delete(self, employee: Employee) -> None:
        await self.session.delete(employee)
