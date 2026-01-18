from pydantic import BaseModel
from uuid import UUID
from decimal import Decimal


class TicketResponse(BaseModel):
    id: UUID
    section: str | None
    row_name: str | None
    seat_number: str | None
    price: Decimal
    status: str

    class Config:
        from_attributes = True
