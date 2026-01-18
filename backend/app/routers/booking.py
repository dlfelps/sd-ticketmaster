from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from ..database import get_db
from ..redis_client import get_redis
from ..services.booking_service import BookingService
from ..schemas import ReserveRequest, ReserveResponse, ConfirmRequest, ConfirmResponse
from ..middleware import get_current_user
from ..models import User

router = APIRouter(prefix="/booking", tags=["booking"])
booking_service = BookingService()


@router.post("/reserve", response_model=ReserveResponse)
async def reserve_ticket(
    request: ReserveRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    try:
        return await booking_service.reserve_ticket(
            db, redis, request.ticket_id, current_user
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/confirm", response_model=ConfirmResponse)
async def confirm_booking(
    request: ConfirmRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    try:
        return await booking_service.confirm_booking(
            db, redis, request.ticket_id, current_user
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/cancel/{ticket_id}")
async def cancel_reservation(
    ticket_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis)
):
    from uuid import UUID
    try:
        success = await booking_service.cancel_reservation(
            db, redis, UUID(ticket_id), current_user
        )
        if success:
            return {"message": "Reservation cancelled"}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reservation not found")
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
