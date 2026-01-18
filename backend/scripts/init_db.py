import asyncio
import sys
sys.path.insert(0, str(__file__).replace("\\scripts\\init_db.py", "").replace("/scripts/init_db.py", ""))

from app.database import engine, Base
from app.models import User, Venue, Performer, Event, Ticket, Booking


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(init_db())
