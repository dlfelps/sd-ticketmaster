import uuid
from datetime import datetime
from sqlalchemy import Column, String, Numeric, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_id = Column(UUID(as_uuid=True), ForeignKey("events.id", ondelete="CASCADE"), nullable=False)
    section = Column(String(50))
    row_name = Column(String(10))
    seat_number = Column(String(10))
    price = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="available")  # available, reserved, booked
    reserved_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    reserved_at = Column(DateTime)
    booked_by = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    booked_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)

    event = relationship("Event", lazy="joined")
