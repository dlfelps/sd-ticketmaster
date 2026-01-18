from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..services.event_service import EventService
from ..schemas import EventDetail

router = APIRouter(tags=["events"])
event_service = EventService()


@router.get("/event/{event_id}", response_model=EventDetail)
async def get_event(event_id: UUID, db: AsyncSession = Depends(get_db)):
    event = await event_service.get_event_detail(db, event_id)

    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )

    return event
