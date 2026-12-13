from datetime import datetime, timedelta, timezone


def future_iso(days=5):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def past_iso(days=2):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def create_sample_event(client, admin_headers, code="BOOK-001", seats=10, price=150.0, dt=None):
    res = client.post(
        "/api/events",
        json={
            "event_code": code,
            "name": "Sample Concert",
            "venue": "Main Arena",
            "category": "Music",
            "date_time": dt or future_iso(5),
            "price": price,
            "available_seats": seats,
        },
        headers=admin_headers,
    )
    assert res.status_code == 201
    return res.json()


def test_unauthenticated_user_cannot_book(client, admin_headers):
    event = create_sample_event(client, admin_headers)
    res = client.post(f"/api/events/{event['id']}/book", json={"tickets": 1})
    assert res.status_code == 401


def test_successful_booking_reduces_seats_and_computes_total(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, seats=10, price=125.5)

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 3},
        headers=user_headers,
    )
    assert res.status_code == 201
    booking = res.json()
    assert booking["event_id"] == event["id"]
    assert booking["tickets"] == 3
    assert booking["total_price"] == 376.5
    assert booking["status"] == "confirmed"
    assert "booking_time" in booking

    # Verify seats reduced
    ev_res = client.get(f"/api/events/{event['id']}")
    assert ev_res.json()["available_seats"] == 7


def test_invalid_ticket_quantities_rejected_without_changing_seats(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-INV", seats=10, price=100.0)

    for bad_qty in [0, -2, 1.5, "two"]:
        res = client.post(
            f"/api/events/{event['id']}/book",
            json={"tickets": bad_qty},
            headers=user_headers,
        )
        assert res.status_code == 422

    ev_res = client.get(f"/api/events/{event['id']}")
    assert ev_res.json()["available_seats"] == 10


def test_booking_more_than_available_seats_rejected_without_changing_seats(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-OVER", seats=4, price=100.0)

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 5},
        headers=user_headers,
    )
    assert res.status_code == 400
    assert "available" in res.json()["detail"].lower() or "seats" in res.json()["detail"].lower()

    ev_res = client.get(f"/api/events/{event['id']}")
    assert ev_res.json()["available_seats"] == 4


def test_past_event_cannot_be_booked(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-PAST", seats=10, dt=past_iso(1))

    res = client.post(
        f"/api/events/{event['id']}/book",
        json={"tickets": 1},
        headers=user_headers,
    )
    assert res.status_code == 400
    assert "past" in res.json()["detail"].lower() or "started" in res.json()["detail"].lower()


def test_get_my_bookings_returns_only_own_bookings(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-ME", seats=20, price=50.0)

    # Regular user books
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers).status_code == 201
    # Admin also books
    assert client.post(f"/api/events/{event['id']}/book", json={"tickets": 1}, headers=admin_headers).status_code == 201

    my_res = client.get("/api/bookings/me", headers=user_headers)
    assert my_res.status_code == 200
    bookings = my_res.json()
    assert len(bookings) == 1
    assert bookings[0]["tickets"] == 2
    assert bookings[0]["total_price"] == 100.0


def test_cancel_booking_restores_seats_and_preserves_record(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-CANC", seats=10, price=80.0)
    book_res = client.post(f"/api/events/{event['id']}/book", json={"tickets": 4}, headers=user_headers)
    booking_id = book_res.json()["id"]

    # Seats reduced to 6
    assert client.get(f"/api/events/{event['id']}").json()["available_seats"] == 6

    # Cancel booking
    canc_res = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    assert canc_res.status_code == 200
    assert canc_res.json()["status"] == "cancelled"

    # Seats restored to 10
    assert client.get(f"/api/events/{event['id']}").json()["available_seats"] == 10

    # Record preserved in /api/bookings/me
    my_bookings = client.get("/api/bookings/me", headers=user_headers).json()
    assert len(my_bookings) == 1
    assert my_bookings[0]["id"] == booking_id
    assert my_bookings[0]["status"] == "cancelled"

    # Cannot cancel twice
    canc_again = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    assert canc_again.status_code == 400


def test_user_cannot_cancel_another_users_booking(client, admin_headers, user_headers):
    event = create_sample_event(client, admin_headers, code="BOOK-OWN", seats=10)
    book_res = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers)
    booking_id = book_res.json()["id"]

    # Admin (a different user) tries to cancel regular_user's booking
    res = client.post(f"/api/bookings/{booking_id}/cancel", headers=admin_headers)
    assert res.status_code == 403


def test_cannot_cancel_booking_after_event_starts(client, admin_headers, user_headers, db_session):
    from app.models import Event

    event = create_sample_event(client, admin_headers, code="BOOK-STARTED", seats=10)
    book_res = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers)
    booking_id = book_res.json()["id"]

    # Simulate time passing so event has started
    db_event = db_session.query(Event).filter(Event.id == event["id"]).first()
    db_event.date_time = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=1)
    db_session.commit()

    res = client.post(f"/api/bookings/{booking_id}/cancel", headers=user_headers)
    assert res.status_code == 400
    assert "started" in res.json()["detail"].lower() or "past" in res.json()["detail"].lower()
