from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ..models import Event, Ticket
from ..schemas import EventDetail, VenueResponse, PerformerResponse, TicketResponse


class EventService:
    async def get_event_detail(self, db: AsyncSession, event_id: UUID) -> EventDetail | None:
        # Get event with venue and performer
        result = await db.execute(
            select(Event)
            .options(selectinload(Event.venue), selectinload(Event.performer))
            .where(Event.id == event_id)
        )
        event = result.scalar_one_or_none()

        if not event:
            return None

        # Get tickets for this event
        tickets_result = await db.execute(
            select(Ticket)
            .where(Ticket.event_id == event_id)
            .order_by(Ticket.section, Ticket.row_name, Ticket.seat_number)
        )
        tickets = tickets_result.scalars().all()

        return EventDetail(
            id=event.id,
            name=event.name,
            description=event.description,
            event_date=event.event_date,
            category=event.category,
            status=event.status,
            image_url=event.image_url,
            venue=VenueResponse.model_validate(event.venue) if event.venue else None,
            performer=PerformerResponse.model_validate(event.performer) if event.performer else None,
            tickets=[TicketResponse.model_validate(t) for t in tickets]
        )
