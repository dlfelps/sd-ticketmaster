from datetime import datetime
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Event, Venue, Ticket
from ..schemas import EventSearchResult


class SearchService:
    async def search_events(
        self,
        db: AsyncSession,
        term: str | None = None,
        location: str | None = None,
        category: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        limit: int = 20,
        offset: int = 0
    ) -> list[EventSearchResult]:
        # Build subquery for ticket stats
        ticket_stats = (
            select(
                Ticket.event_id,
                func.min(Ticket.price).label("min_price"),
                func.count(Ticket.id).filter(Ticket.status == "available").label("available_count")
            )
            .group_by(Ticket.event_id)
            .subquery()
        )

        # Base query
        query = (
            select(
                Event.id,
                Event.name,
                Event.event_date,
                Event.category,
                Event.image_url,
                Venue.name.label("venue_name"),
                Venue.city.label("venue_city"),
                ticket_stats.c.min_price,
                ticket_stats.c.available_count
            )
            .outerjoin(Venue, Event.venue_id == Venue.id)
            .outerjoin(ticket_stats, Event.id == ticket_stats.c.event_id)
            .where(Event.status == "active")
        )

        # Apply filters
        if term:
            query = query.where(
                Event.name.ilike(f"%{term}%") | Event.description.ilike(f"%{term}%")
            )

        if category:
            query = query.where(Event.category == category)

        if date_from:
            query = query.where(Event.event_date >= date_from)

        if date_to:
            query = query.where(Event.event_date <= date_to)

        # Order by date and apply pagination
        query = query.order_by(Event.event_date).offset(offset).limit(limit)

        result = await db.execute(query)
        rows = result.all()

        return [
            EventSearchResult(
                id=row.id,
                name=row.name,
                event_date=row.event_date,
                category=row.category,
                image_url=row.image_url,
                venue_name=row.venue_name,
                venue_city=row.venue_city,
                min_price=float(row.min_price) if row.min_price else None,
                available_tickets=row.available_count or 0
            )
            for row in rows
        ]
