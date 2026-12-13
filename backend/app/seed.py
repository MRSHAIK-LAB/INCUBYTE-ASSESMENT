import os
from datetime import datetime, timedelta, timezone

from app.auth import hash_password
from app.database import Base, SessionLocal, engine
from app.models import Event, User


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin_email = os.getenv("ADMIN_EMAIL", "admin@example.com").strip().lower()
        admin_password = os.getenv("ADMIN_PASSWORD", "AdminPassword123!")
        admin_name = os.getenv("ADMIN_NAME", "Event Admin")

        if not db.query(User).filter(User.email == admin_email).first():
            db.add(
                User(
                    name=admin_name,
                    email=admin_email,
                    hashed_password=hash_password(admin_password),
                    role="admin",
                )
            )

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        sample_events = [
            {
                "event_code": "EVT-TECH-2026",
                "name": "Software Craftsmanship & TDD Summit",
                "venue": "Bengaluru Convention Center",
                "category": "Technology",
                "date_time": now + timedelta(days=7),
                "price": 799.0,
                "available_seats": 120,
                "description": "Hands-on conference on clean architecture, TDD, and modern software engineering.",
            },
            {
                "event_code": "EVT-MUS-2026",
                "name": "Midnight Jazz & Blues Live",
                "venue": "Blue Note Amphitheater, Mumbai",
                "category": "Music",
                "date_time": now + timedelta(days=12),
                "price": 1499.0,
                "available_seats": 65,
                "description": "An evening of live jazz quartets and acoustic performances under the stars.",
            },
            {
                "event_code": "EVT-WRK-2026",
                "name": "Full-Stack FastAPI & React Bootcamp",
                "venue": "Hyderabad Tech Park",
                "category": "Workshop",
                "date_time": now + timedelta(days=18),
                "price": 499.0,
                "available_seats": 40,
                "description": "Build production-ready APIs and responsive SPAs with FastAPI, SQLAlchemy, and React.",
            },
            {
                "event_code": "EVT-COM-2026",
                "name": "Stand-up Comedy Gala Night",
                "venue": "Canvas Laugh Club, Delhi",
                "category": "Comedy",
                "date_time": now + timedelta(days=5),
                "price": 599.0,
                "available_seats": 0,
                "description": "Sold-out weekend comedy special featuring top touring comedians.",
            },
        ]

        for ev in sample_events:
            if not db.query(Event).filter(Event.event_code == ev["event_code"]).first():
                db.add(Event(**ev))

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
    print("Database seeded successfully.")
