from datetime import datetime
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ..database import get_db
from ..services.search_service import SearchService
from ..schemas import EventSearchResult

router = APIRouter(tags=["search"])
search_service = SearchService()


@router.get("/search", response_model=list[EventSearchResult])
async def search_events(
    term: str | None = Query(None, description="Search term for event name/description"),
    location: str | None = Query(None, description="Location filter (lat,lng format)"),
    type: str | None = Query(None, description="Category filter (music, sports, theater)"),
    date_from: datetime | None = Query(None, description="Start date filter"),
    date_to: datetime | None = Query(None, description="End date filter"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    return await search_service.search_events(
        db,
        term=term,
        location=location,
        category=type,
        date_from=date_from,
        date_to=date_to,
        limit=limit,
        offset=offset
    )
