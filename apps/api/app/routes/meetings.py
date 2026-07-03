from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies.auth import get_current_employee
from app.dependencies.db import get_db
from packages.database.repositories.meeting_repository import MeetingRepository
from packages.schemas.meeting import MeetingCreate, MeetingRead, MeetingUpdate

router = APIRouter(
    prefix="/meetings", tags=["meetings"], dependencies=[Depends(get_current_employee)]
)


@router.get("", response_model=list[MeetingRead])
async def list_meetings(db: AsyncSession = Depends(get_db)):
    return await MeetingRepository(db).list()


@router.post("", response_model=MeetingRead, status_code=201)
async def create_meeting(payload: MeetingCreate, db: AsyncSession = Depends(get_db)):
    meeting = await MeetingRepository(db).create(**payload.model_dump())
    await db.commit()
    return meeting


@router.get("/{meeting_id}", response_model=MeetingRead)
async def get_meeting(meeting_id: int, db: AsyncSession = Depends(get_db)):
    meeting = await MeetingRepository(db).get(meeting_id)
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    return meeting


@router.patch("/{meeting_id}", response_model=MeetingRead)
async def update_meeting(
    meeting_id: int, payload: MeetingUpdate, db: AsyncSession = Depends(get_db)
):
    repo = MeetingRepository(db)
    meeting = await repo.get(meeting_id)
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    meeting = await repo.update(meeting, **payload.model_dump(exclude_unset=True))
    await db.commit()
    return meeting


@router.delete("/{meeting_id}", status_code=204)
async def delete_meeting(meeting_id: int, db: AsyncSession = Depends(get_db)):
    repo = MeetingRepository(db)
    meeting = await repo.get(meeting_id)
    if meeting is None:
        raise HTTPException(status_code=404, detail="Meeting not found")
    await repo.delete(meeting)
    await db.commit()
