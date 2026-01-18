from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from .venue import VenueResponse
from .performer import PerformerResponse
from .ticket import TicketResponse


class EventResponse(BaseModel):
    id: UUID
    name: str
    description: str | None
    event_date: datetime
    category: str | None
    status: str
    image_url: str | None

    class Config:
        from_attributes = True


class EventSearchResult(BaseModel):
    id: UUID
    name: str
    event_date: datetime
    category: str | None
    image_url: str | None
    venue_name: str | None
    venue_city: str | None
    min_price: float | None
    available_tickets: int

    class Config:
        from_attributes = True


class EventDetail(BaseModel):
    id: UUID
    name: str
    description: str | None
    event_date: datetime
    category: str | None
    status: str
    image_url: str | None
    venue: VenueResponse | None
    performer: PerformerResponse | None
    tickets: list[TicketResponse]

    class Config:
        from_attributes = True
