from datetime import datetime, timedelta, timezone
from uuid import UUID
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from redis.asyncio import Redis

from ..config import get_settings
from ..models import Ticket, Booking, User
from ..schemas import ReserveResponse, ConfirmResponse

settings = get_settings()


class BookingService:
    RESERVATION_PREFIX = "reservation:"

    def _get_reservation_key(self, ticket_id: UUID) -> str:
        return f"{self.RESERVATION_PREFIX}{ticket_id}"

    async def reserve_ticket(
        self,
        db: AsyncSession,
        redis: Redis,
        ticket_id: UUID,
        user: User
    ) -> ReserveResponse:
        reservation_key = self._get_reservation_key(ticket_id)

        # Check if ticket exists and is available
        result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
        ticket = result.scalar_one_or_none()

        if not ticket:
            raise ValueError("Ticket not found")

        if ticket.status != "available":
            raise ValueError("Ticket is not available")

        # Try to acquire lock using Redis SETNX
        lock_acquired = await redis.set(
            reservation_key,
            str(user.id),
            nx=True,  # Only set if not exists
            ex=settings.reservation_ttl_seconds  # 10 minute expiry
        )

        if not lock_acquired:
            raise ValueError("Ticket is being reserved by another user")

        # Update ticket status in database
        ticket.status = "reserved"
        ticket.reserved_by = user.id
        ticket.reserved_at = datetime.utcnow()
        await db.commit()
        await db.refresh(ticket)

        expires_at = datetime.now(timezone.utc) + timedelta(seconds=settings.reservation_ttl_seconds)

        return ReserveResponse(
            reservation_id=reservation_key,
            ticket_id=ticket_id,
            expires_at=expires_at,
            price=ticket.price
        )

    async def confirm_booking(
        self,
        db: AsyncSession,
        redis: Redis,
        ticket_id: UUID,
        user: User
    ) -> ConfirmResponse:
        reservation_key = self._get_reservation_key(ticket_id)

        # Check Redis reservation
        reserved_user_id = await redis.get(reservation_key)

        if not reserved_user_id:
            raise ValueError("Reservation expired or not found")

        if reserved_user_id.decode() != str(user.id):
            raise ValueError("Reservation belongs to another user")

        # Get ticket
        result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
        ticket = result.scalar_one_or_none()

        if not ticket:
            raise ValueError("Ticket not found")

        if ticket.status != "reserved":
            raise ValueError("Ticket is not in reserved state")

        # Update ticket to booked
        ticket.status = "booked"
        ticket.booked_by = user.id
        ticket.booked_at = datetime.utcnow()

        # Create booking record
        booking = Booking(
            user_id=user.id,
            ticket_id=ticket_id,
            total_amount=ticket.price,
            status="confirmed"
        )
        db.add(booking)
        await db.commit()
        await db.refresh(booking)

        # Remove Redis reservation
        await redis.delete(reservation_key)

        return ConfirmResponse(
            booking_id=booking.id,
            ticket_id=ticket_id,
            total_amount=booking.total_amount,
            status=booking.status,
            created_at=booking.created_at
        )

    async def cancel_reservation(
        self,
        db: AsyncSession,
        redis: Redis,
        ticket_id: UUID,
        user: User
    ) -> bool:
        reservation_key = self._get_reservation_key(ticket_id)

        # Check Redis reservation
        reserved_user_id = await redis.get(reservation_key)

        if not reserved_user_id:
            return False

        if reserved_user_id.decode() != str(user.id):
            raise ValueError("Reservation belongs to another user")

        # Get ticket and reset status
        result = await db.execute(select(Ticket).where(Ticket.id == ticket_id))
        ticket = result.scalar_one_or_none()

        if ticket and ticket.status == "reserved":
            ticket.status = "available"
            ticket.reserved_by = None
            ticket.reserved_at = None
            await db.commit()

        # Remove Redis reservation
        await redis.delete(reservation_key)

        return True

    async def cleanup_expired_reservations(self, db: AsyncSession) -> int:
        """Clean up tickets where reservation has expired in the database."""
        expiry_time = datetime.utcnow() - timedelta(seconds=settings.reservation_ttl_seconds)

        result = await db.execute(
            select(Ticket).where(
                Ticket.status == "reserved",
                Ticket.reserved_at < expiry_time
            )
        )
        expired_tickets = result.scalars().all()

        count = 0
        for ticket in expired_tickets:
            ticket.status = "available"
            ticket.reserved_by = None
            ticket.reserved_at = None
            count += 1

        if count > 0:
            await db.commit()

        return count
