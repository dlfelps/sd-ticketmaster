from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from decimal import Decimal


class ReserveRequest(BaseModel):
    ticket_id: UUID


class ReserveResponse(BaseModel):
    reservation_id: str
    ticket_id: UUID
    expires_at: datetime
    price: Decimal


class ConfirmRequest(BaseModel):
    ticket_id: UUID


class ConfirmResponse(BaseModel):
    booking_id: UUID
    ticket_id: UUID
    total_amount: Decimal
    status: str
    created_at: datetime
