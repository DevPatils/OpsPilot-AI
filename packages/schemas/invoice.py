from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class InvoiceBase(BaseModel):
    customer_id: int
    amount: Decimal
    paid: bool = False


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceUpdate(BaseModel):
    customer_id: int | None = None
    amount: Decimal | None = None
    paid: bool | None = None


class InvoiceRead(InvoiceBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
