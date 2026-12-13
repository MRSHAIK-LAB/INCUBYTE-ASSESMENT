from datetime import datetime, timezone
from sqlalchemy import CheckConstraint, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="user")
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)


class Event(Base):
    __tablename__ = "events"
    __table_args__ = (
        CheckConstraint("available_seats >= 0", name="ck_events_non_negative_seats"),
        CheckConstraint("price >= 0", name="ck_events_non_negative_price"),
    )

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(64), unique=True, index=True, nullable=False)
    name = Column(String(200), index=True, nullable=False)
    venue = Column(String(200), index=True, nullable=False)
    category = Column(String(100), index=True, nullable=False)
    date_time = Column(DateTime, index=True, nullable=False)
    price = Column(Float, nullable=False)
    available_seats = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utc_now_naive, nullable=False)

    bookings = relationship("Booking", back_populates="event", cascade="all, delete-orphan")


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        CheckConstraint("tickets >= 1", name="ck_bookings_min_tickets"),
        CheckConstraint("total_price >= 0", name="ck_bookings_non_negative_total"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    tickets = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)
    booking_time = Column(DateTime, default=utc_now_naive, nullable=False)
    status = Column(String(20), nullable=False, default="confirmed")

    user = relationship("User")
    event = relationship("Event", back_populates="bookings")
