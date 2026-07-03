from datetime import datetime

from pydantic import BaseModel, ConfigDict


class MeetingBase(BaseModel):
    employee_id: int
    customer_id: int
    date: datetime


class MeetingCreate(MeetingBase):
    pass


class MeetingUpdate(BaseModel):
    employee_id: int | None = None
    customer_id: int | None = None
    date: datetime | None = None


class MeetingRead(MeetingBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
