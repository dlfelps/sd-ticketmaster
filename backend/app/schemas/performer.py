from pydantic import BaseModel
from uuid import UUID


class PerformerResponse(BaseModel):
    id: UUID
    name: str
    category: str | None
    description: str | None
    image_url: str | None

    class Config:
        from_attributes = True
