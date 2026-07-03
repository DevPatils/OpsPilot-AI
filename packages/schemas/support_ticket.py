from pydantic import BaseModel, ConfigDict


class SupportTicketBase(BaseModel):
    customer_id: int
    priority: str = "normal"
    status: str = "open"


class SupportTicketCreate(SupportTicketBase):
    pass


class SupportTicketUpdate(BaseModel):
    customer_id: int | None = None
    priority: str | None = None
    status: str | None = None


class SupportTicketRead(SupportTicketBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
