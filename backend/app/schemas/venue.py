from pydantic import BaseModel
from uuid import UUID
from typing import Any


class VenueResponse(BaseModel):
    id: UUID
    name: str
    address: str | None
    city: str | None
    state: str | None
    country: str | None
    latitude: float | None
    longitude: float | None
    capacity: int | None
    seat_map_config: dict[str, Any] | None

    class Config:
        from_attributes = True
