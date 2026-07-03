from datetime import date

from pydantic import BaseModel, ConfigDict


class TaskBase(BaseModel):
    employee_id: int
    status: str = "pending"
    deadline: date


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    employee_id: int | None = None
    status: str | None = None
    deadline: date | None = None


class TaskRead(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
