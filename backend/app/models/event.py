import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    venue_id = Column(UUID(as_uuid=True), ForeignKey("venues.id", ondelete="CASCADE"))
    performer_id = Column(UUID(as_uuid=True), ForeignKey("performers.id", ondelete="SET NULL"))
    event_date = Column(DateTime, nullable=False)
    category = Column(String(50))  # music, sports, theater
    status = Column(String(20), default="active")  # active, cancelled, completed
    image_url = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)

    venue = relationship("Venue", lazy="joined")
    performer = relationship("Performer", lazy="joined")
