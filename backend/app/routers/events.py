from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.auth import require_admin
from app.database import get_db
from app.models import Booking, Event, User, utc_now_naive
from app.schemas import AddSeatsRequest, EventCreate, EventResponse, EventUpdate

router = APIRouter(prefix="/api/events", tags=["Events"])


def to_utc_naive(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(
    payload: EventCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    code = payload.event_code.strip()
    existing = db.query(Event).filter(Event.event_code == code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Event with code '{code}' already exists.",
        )

    event = Event(
        event_code=code,
        name=payload.name.strip(),
        venue=payload.venue.strip(),
        category=payload.category.strip(),
        date_time=to_utc_naive(payload.date_time),
        price=round(payload.price, 2),
        available_seats=payload.available_seats,
        description=payload.description.strip() if payload.description else None,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@router.get("", response_model=List[EventResponse])
def list_events(
    include_past: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(Event)
    if not include_past:
        query = query.filter(Event.date_time >= utc_now_naive())
    return query.order_by(Event.date_time.asc()).all()


@router.get("/search", response_model=List[EventResponse])
def search_events(
    name: Optional[str] = Query(default=None),
    venue: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    min_price: Optional[float] = Query(default=None, ge=0),
    max_price: Optional[float] = Query(default=None, ge=0),
    include_past: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    query = db.query(Event)
    if not include_past:
        query = query.filter(Event.date_time >= utc_now_naive())
    if name:
        query = query.filter(Event.name.ilike(f"%{name.strip()}%"))
    if venue:
        query = query.filter(Event.venue.ilike(f"%{venue.strip()}%"))
    if category:
        query = query.filter(Event.category.ilike(f"%{category.strip()}%"))
    if start_date is not None:
        query = query.filter(Event.date_time >= to_utc_naive(start_date))
    if end_date is not None:
        query = query.filter(Event.date_time <= to_utc_naive(end_date))
    if min_price is not None:
        query = query.filter(Event.price >= min_price)
    if max_price is not None:
        query = query.filter(Event.price <= max_price)

    return query.order_by(Event.date_time.asc()).all()


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db)):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )
    return event


@router.put("/{event_id}", response_model=EventResponse)
def update_event(
    event_id: int,
    payload: EventUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    update_data = payload.model_dump(exclude_unset=True)
    if "event_code" in update_data:
        new_code = update_data["event_code"].strip()
        dup = db.query(Event).filter(Event.event_code == new_code, Event.id != event_id).first()
        if dup:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Event with code '{new_code}' already exists.",
            )
        update_data["event_code"] = new_code

    if "date_time" in update_data and update_data["date_time"] is not None:
        update_data["date_time"] = to_utc_naive(update_data["date_time"])
    if "price" in update_data and update_data["price"] is not None:
        update_data["price"] = round(update_data["price"], 2)

    for key, value in update_data.items():
        setattr(event, key, value.strip() if isinstance(value, str) else value)

    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}")
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    active_bookings = (
        db.query(Booking)
        .filter(Booking.event_id == event_id, Booking.status == "confirmed")
        .count()
    )
    if active_bookings > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete an event with active confirmed bookings.",
        )

    db.delete(event)
    db.commit()
    return {"message": "Event deleted successfully."}


@router.post("/{event_id}/add-seats", response_model=EventResponse)
def add_seats(
    event_id: int,
    payload: AddSeatsRequest,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_admin),
):
    event = db.query(Event).filter(Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found.",
        )

    event.available_seats += payload.seats
    db.commit()
    db.refresh(event)
    return event
