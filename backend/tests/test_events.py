from datetime import datetime, timedelta, timezone


def future_iso(days=5):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def past_iso(days=2):
    return (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()


def test_admin_can_create_event(client, admin_headers):
    payload = {
        "event_code": "EVT-2026-001",
        "name": "Tech Innovators Summit",
        "venue": "Bengaluru Convention Center",
        "category": "Technology",
        "date_time": future_iso(10),
        "price": 499.99,
        "available_seats": 100,
        "description": "Annual engineering and AI conference.",
    }
    res = client.post("/api/events", json=payload, headers=admin_headers)
    assert res.status_code == 201
    data = res.json()
    assert data["id"] is not None
    assert data["event_code"] == "EVT-2026-001"
    assert data["name"] == "Tech Innovators Summit"
    assert data["venue"] == "Bengaluru Convention Center"
    assert data["category"] == "Technology"
    assert data["price"] == 499.99
    assert data["available_seats"] == 100


def test_regular_user_cannot_create_update_delete_or_add_seats(client, admin_headers, user_headers):
    create_res = client.post(
        "/api/events",
        json={
            "event_code": "EVT-SEC-001",
            "name": "Security Conf",
            "venue": "Hyderabad",
            "category": "Security",
            "date_time": future_iso(5),
            "price": 200.0,
            "available_seats": 50,
        },
        headers=admin_headers,
    )
    event_id = create_res.json()["id"]

    # Regular user forbidden on all admin endpoints
    assert client.post("/api/events", json={
        "event_code": "EVT-SEC-002",
        "name": "Unauthorized Event",
        "venue": "Pune",
        "category": "Music",
        "date_time": future_iso(5),
        "price": 100.0,
        "available_seats": 20,
    }, headers=user_headers).status_code == 403

    assert client.put(f"/api/events/{event_id}", json={"name": "Hacked"}, headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event_id}", headers=user_headers).status_code == 403
    assert client.post(f"/api/events/{event_id}/add-seats", json={"seats": 10}, headers=user_headers).status_code == 403


def test_duplicate_event_code_rejected(client, admin_headers):
    payload = {
        "event_code": "DUP-001",
        "name": "First Event",
        "venue": "Mumbai",
        "category": "Music",
        "date_time": future_iso(3),
        "price": 150.0,
        "available_seats": 40,
    }
    assert client.post("/api/events", json=payload, headers=admin_headers).status_code == 201

    payload["name"] = "Second Event"
    res = client.post("/api/events", json=payload, headers=admin_headers)
    assert res.status_code == 409
    assert "event_code" in res.json()["detail"].lower() or "code" in res.json()["detail"].lower()


def test_list_upcoming_events_excludes_past_events(client, admin_headers):
    client.post(
        "/api/events",
        json={
            "event_code": "PAST-001",
            "name": "Past Concert",
            "venue": "Delhi",
            "category": "Music",
            "date_time": past_iso(3),
            "price": 100.0,
            "available_seats": 25,
        },
        headers=admin_headers,
    )
    client.post(
        "/api/events",
        json={
            "event_code": "FUT-001",
            "name": "Future Concert",
            "venue": "Delhi",
            "category": "Music",
            "date_time": future_iso(4),
            "price": 120.0,
            "available_seats": 30,
        },
        headers=admin_headers,
    )

    res = client.get("/api/events")
    assert res.status_code == 200
    events = res.json()
    codes = [e["event_code"] for e in events]
    assert "FUT-001" in codes
    assert "PAST-001" not in codes


def test_search_and_filter_events(client, admin_headers):
    events_data = [
        {
            "event_code": "SRCH-1",
            "name": "Jazz Night Live",
            "venue": "Blue Note Club",
            "category": "Music",
            "date_time": future_iso(2),
            "price": 50.0,
            "available_seats": 80,
        },
        {
            "event_code": "SRCH-2",
            "name": "Python Craftsmanship Workshop",
            "venue": "Tech Hub Bengaluru",
            "category": "Technology",
            "date_time": future_iso(7),
            "price": 250.0,
            "available_seats": 40,
        },
        {
            "event_code": "SRCH-3",
            "name": "Indie Rock Festival",
            "venue": "Open Grounds Mumbai",
            "category": "Music",
            "date_time": future_iso(15),
            "price": 500.0,
            "available_seats": 300,
        },
    ]
    for ev in events_data:
        assert client.post("/api/events", json=ev, headers=admin_headers).status_code == 201

    # Filter by name
    res_name = client.get("/api/events/search?name=Jazz")
    assert res_name.status_code == 200
    assert [e["event_code"] for e in res_name.json()] == ["SRCH-1"]

    # Filter by venue
    res_venue = client.get("/api/events/search?venue=Bengaluru")
    assert res_venue.status_code == 200
    assert [e["event_code"] for e in res_venue.json()] == ["SRCH-2"]

    # Filter by category
    res_cat = client.get("/api/events/search?category=Music")
    assert res_cat.status_code == 200
    assert {e["event_code"] for e in res_cat.json()} == {"SRCH-1", "SRCH-3"}

    # Filter by price range
    res_price = client.get("/api/events/search?min_price=100&max_price=300")
    assert res_price.status_code == 200
    assert [e["event_code"] for e in res_price.json()] == ["SRCH-2"]

    # Filter by date range
    start = future_iso(5)
    end = future_iso(10)
    res_date = client.get("/api/events/search", params={"start_date": start, "end_date": end})
    assert res_date.status_code == 200
    assert [e["event_code"] for e in res_date.json()] == ["SRCH-2"]


def test_admin_can_update_add_seats_and_delete_event(client, admin_headers):
    res = client.post(
        "/api/events",
        json={
            "event_code": "UPD-001",
            "name": "Original Name",
            "venue": "Original Venue",
            "category": "Workshop",
            "date_time": future_iso(6),
            "price": 75.0,
            "available_seats": 10,
        },
        headers=admin_headers,
    )
    event_id = res.json()["id"]

    # Update
    upd_res = client.put(
        f"/api/events/{event_id}",
        json={"name": "Updated Name", "price": 90.0},
        headers=admin_headers,
    )
    assert upd_res.status_code == 200
    assert upd_res.json()["name"] == "Updated Name"
    assert upd_res.json()["price"] == 90.0

    # Add seats
    seats_res = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 15},
        headers=admin_headers,
    )
    assert seats_res.status_code == 200
    assert seats_res.json()["available_seats"] == 25

    # Invalid add seats
    bad_seats = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 0},
        headers=admin_headers,
    )
    assert bad_seats.status_code == 422

    # Delete
    del_res = client.delete(f"/api/events/{event_id}", headers=admin_headers)
    assert del_res.status_code == 200
    assert client.get(f"/api/events/{event_id}").status_code == 404
