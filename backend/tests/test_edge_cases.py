from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.auth import create_access_token, hash_password
from app.database import Base, get_db
from app.main import app
from app.models import Event, User


def future_iso(days=5):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def test_cannot_delete_event_with_active_confirmed_bookings(client, admin_headers, user_headers):
    ev_res = client.post(
        "/api/events",
        json={
            "event_code": "SAFE-DEL-001",
            "name": "Protected Event",
            "venue": "Main Hall",
            "category": "Conference",
            "date_time": future_iso(5),
            "price": 100.0,
            "available_seats": 10,
        },
        headers=admin_headers,
    )
    event_id = ev_res.json()["id"]

    book_res = client.post(f"/api/events/{event_id}/book", json={"tickets": 2}, headers=user_headers)
    assert book_res.status_code == 201
    booking_id = book_res.json()["id"]

    # Deleting while confirmed booking exists must be rejected
    del_res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert del_res.status_code == 409

    # After cancelling booking, deletion succeeds
    assert client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers).status_code == 200
    del_ok = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert del_ok.status_code == 200


def test_concurrent_bookings_never_oversell(tmp_path):
    db_file = tmp_path / "concurrent_test.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    user = User(name="Concurrent User", email="conc@example.com", hashed_password=hash_password("Pass1234!"), role="user")
    event = Event(
        event_code="CONC-001",
        name="Limited Seat Event",
        venue="Small Room",
        category="Workshop",
        date_time=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(days=3),
        price=50.0,
        available_seats=5,
    )
    db.add_all([user, event])
    db.commit()
    db.refresh(user)
    db.refresh(event)
    event_id = event.id
    token = create_access_token({"sub": str(user.id), "role": user.role})
    db.close()

    def override_db():
        session = SessionLocal()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_db
    try:
        def attempt_book(_):
            with TestClient(app) as c:
                return c.post(
                    f"/api/events/{event_id}/book",
                    json={"tickets": 2},
                    headers={"Authorization": f"Bearer {token}"},
                ).status_code

        with ThreadPoolExecutor(max_workers=5) as pool:
            results = list(pool.map(attempt_book, range(5)))

        # 5 seats total, 2 tickets per request -> at most 2 requests can succeed (4 seats), 3 must fail (400)
        assert results.count(201) == 2
        assert results.count(400) == 3

        verify_db = SessionLocal()
        updated_event = verify_db.query(Event).filter(Event.id == event_id).first()
        assert updated_event.available_seats == 1
        verify_db.close()
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
