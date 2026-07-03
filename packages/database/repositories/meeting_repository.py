from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from packages.database.models import Meeting


class MeetingRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list(self) -> list[Meeting]:
        result = await self.session.execute(select(Meeting).order_by(Meeting.id))
        return list(result.scalars().all())

    async def get(self, meeting_id: int) -> Meeting | None:
        return await self.session.get(Meeting, meeting_id)

    async def create(self, **fields) -> Meeting:
        meeting = Meeting(**fields)
        self.session.add(meeting)
        await self.session.flush()
        await self.session.refresh(meeting)
        return meeting

    async def update(self, meeting: Meeting, **fields) -> Meeting:
        for key, value in fields.items():
            setattr(meeting, key, value)
        await self.session.flush()
        await self.session.refresh(meeting)
        return meeting

    async def delete(self, meeting: Meeting) -> None:
        await self.session.delete(meeting)
