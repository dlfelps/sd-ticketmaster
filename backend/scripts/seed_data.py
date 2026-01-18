import asyncio
import sys
from datetime import datetime, timedelta
from decimal import Decimal
import random

sys.path.insert(0, str(__file__).replace("\\scripts\\seed_data.py", "").replace("/scripts/seed_data.py", ""))

from app.database import AsyncSessionLocal
from app.models import User, Venue, Performer, Event, Ticket
from app.services.auth_service import AuthService

auth_service = AuthService()

# Sample data
VENUES = [
    {
        "name": "Madison Square Garden",
        "address": "4 Pennsylvania Plaza",
        "city": "New York",
        "state": "NY",
        "country": "USA",
        "latitude": 40.7505,
        "longitude": -73.9934,
        "capacity": 20000,
        "seat_map_config": {
            "sections": [
                {"id": "floor", "name": "Floor", "rows": [
                    {"name": "A", "seats": 20, "price_tier": "premium"},
                    {"name": "B", "seats": 20, "price_tier": "premium"},
                    {"name": "C", "seats": 25, "price_tier": "standard"}
                ]},
                {"id": "lower", "name": "Lower Bowl", "rows": [
                    {"name": "1", "seats": 30, "price_tier": "standard"},
                    {"name": "2", "seats": 30, "price_tier": "standard"}
                ]},
                {"id": "upper", "name": "Upper Bowl", "rows": [
                    {"name": "1", "seats": 40, "price_tier": "economy"},
                    {"name": "2", "seats": 40, "price_tier": "economy"}
                ]}
            ],
            "price_tiers": {
                "premium": 150.00,
                "standard": 85.00,
                "economy": 45.00
            }
        }
    },
    {
        "name": "Staples Center",
        "address": "1111 S Figueroa St",
        "city": "Los Angeles",
        "state": "CA",
        "country": "USA",
        "latitude": 34.0430,
        "longitude": -118.2673,
        "capacity": 18000,
        "seat_map_config": {
            "sections": [
                {"id": "floor", "name": "Floor", "rows": [
                    {"name": "A", "seats": 15, "price_tier": "premium"},
                    {"name": "B", "seats": 15, "price_tier": "standard"}
                ]},
                {"id": "bowl", "name": "Bowl", "rows": [
                    {"name": "1", "seats": 25, "price_tier": "standard"},
                    {"name": "2", "seats": 25, "price_tier": "economy"}
                ]}
            ],
            "price_tiers": {
                "premium": 200.00,
                "standard": 100.00,
                "economy": 50.00
            }
        }
    },
    {
        "name": "Red Rocks Amphitheatre",
        "address": "18300 W Alameda Pkwy",
        "city": "Morrison",
        "state": "CO",
        "country": "USA",
        "latitude": 39.6654,
        "longitude": -105.2057,
        "capacity": 9500,
        "seat_map_config": {
            "sections": [
                {"id": "reserved", "name": "Reserved", "rows": [
                    {"name": "1", "seats": 30, "price_tier": "premium"},
                    {"name": "2", "seats": 30, "price_tier": "premium"},
                    {"name": "3", "seats": 35, "price_tier": "standard"}
                ]},
                {"id": "ga", "name": "General Admission", "rows": [
                    {"name": "GA", "seats": 50, "price_tier": "economy"}
                ]}
            ],
            "price_tiers": {
                "premium": 125.00,
                "standard": 75.00,
                "economy": 45.00
            }
        }
    }
]

PERFORMERS = [
    {"name": "Taylor Swift", "category": "music", "description": "Pop superstar on the Eras Tour"},
    {"name": "The Weeknd", "category": "music", "description": "R&B and pop artist"},
    {"name": "Lakers vs Celtics", "category": "sports", "description": "NBA rivalry game"},
    {"name": "Hamilton", "category": "theater", "description": "Award-winning Broadway musical"},
    {"name": "Coldplay", "category": "music", "description": "British rock band world tour"},
    {"name": "UFC Championship", "category": "sports", "description": "Mixed martial arts championship"},
]

TEST_USERS = [
    {"email": "test@example.com", "password": "test123", "name": "Test User"},
    {"email": "demo@example.com", "password": "demo123", "name": "Demo User"},
]


async def create_tickets_for_event(session, event, venue):
    """Generate tickets based on venue seat map config."""
    seat_map = venue.seat_map_config
    price_tiers = seat_map.get("price_tiers", {})

    tickets = []
    for section in seat_map.get("sections", []):
        section_id = section["id"]
        for row in section.get("rows", []):
            row_name = row["name"]
            num_seats = row["seats"]
            price_tier = row.get("price_tier", "standard")
            price = Decimal(str(price_tiers.get(price_tier, 50.00)))

            for seat_num in range(1, num_seats + 1):
                # Randomly mark some seats as already booked for realism
                status = "booked" if random.random() < 0.1 else "available"

                ticket = Ticket(
                    event_id=event.id,
                    section=section_id,
                    row_name=row_name,
                    seat_number=str(seat_num),
                    price=price,
                    status=status
                )
                tickets.append(ticket)

    session.add_all(tickets)
    return len(tickets)


async def seed_database():
    async with AsyncSessionLocal() as session:
        print("Seeding database...")

        # Create test users
        print("Creating users...")
        users = []
        for user_data in TEST_USERS:
            user = User(
                email=user_data["email"],
                password_hash=auth_service.hash_password(user_data["password"]),
                name=user_data["name"]
            )
            session.add(user)
            users.append(user)
        await session.flush()

        # Create venues
        print("Creating venues...")
        venues = []
        for venue_data in VENUES:
            venue = Venue(**venue_data)
            session.add(venue)
            venues.append(venue)
        await session.flush()

        # Create performers
        print("Creating performers...")
        performers = []
        for performer_data in PERFORMERS:
            performer = Performer(**performer_data)
            session.add(performer)
            performers.append(performer)
        await session.flush()

        # Create events (spread over next 3 months)
        print("Creating events...")
        events = []
        base_date = datetime.now() + timedelta(days=7)

        event_templates = [
            ("Taylor Swift - Eras Tour", "music", 0, 0),
            ("The Weeknd Live", "music", 1, 1),
            ("Lakers vs Celtics", "sports", 1, 2),
            ("Hamilton on Broadway", "theater", 0, 3),
            ("Coldplay World Tour", "music", 2, 4),
            ("UFC 300 Championship", "sports", 1, 5),
            ("Taylor Swift - Night 2", "music", 0, 0),
            ("The Weeknd - After Hours", "music", 2, 1),
        ]

        for i, (name, category, venue_idx, performer_idx) in enumerate(event_templates):
            event = Event(
                name=name,
                description=f"Don't miss this amazing {category} event!",
                venue_id=venues[venue_idx].id,
                performer_id=performers[performer_idx].id,
                event_date=base_date + timedelta(days=i * 10 + random.randint(0, 5)),
                category=category,
                status="active"
            )
            session.add(event)
            events.append(event)
        await session.flush()

        # Create tickets for each event
        print("Creating tickets...")
        total_tickets = 0
        for event in events:
            venue = next(v for v in venues if v.id == event.venue_id)
            count = await create_tickets_for_event(session, event, venue)
            total_tickets += count
            print(f"  - Created {count} tickets for '{event.name}'")

        await session.commit()

        print(f"\nSeeding complete!")
        print(f"  - Users: {len(users)}")
        print(f"  - Venues: {len(venues)}")
        print(f"  - Performers: {len(performers)}")
        print(f"  - Events: {len(events)}")
        print(f"  - Tickets: {total_tickets}")
        print(f"\nTest credentials:")
        for user in TEST_USERS:
            print(f"  - Email: {user['email']}, Password: {user['password']}")


if __name__ == "__main__":
    asyncio.run(seed_database())
