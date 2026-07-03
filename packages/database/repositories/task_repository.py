from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Task


class TaskRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Task]:
        result = await self.session.execute(select(Task).order_by(Task.id))
        return list(result.scalars().all())

    async def get(self, task_id: int) -> Task | None:
        return await self.session.get(Task, task_id)

    async def create(self, **fields) -> Task:
        task = Task(**fields)
        self.session.add(task)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def update(self, task: Task, **fields) -> Task:
        for key, value in fields.items():
            setattr(task, key, value)
        await self.session.flush()
        await self.session.refresh(task)
        return task

    async def delete(self, task: Task) -> None:
        await self.session.delete(task)
