from datetime import datetime, timezone
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class OrderBase(BaseModel):
    customer_id: int
    product_id: int
    amount: Decimal
    order_date: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "pending"


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    customer_id: int | None = None
    product_id: int | None = None
    amount: Decimal | None = None
    order_date: datetime | None = None
    status: str | None = None


class OrderRead(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
