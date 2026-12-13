from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier

import pytest

from conftest import account


def test_booking_records_price_and_reduces_seats(client, buyer, admin, event, event_payload):
    path = f"/api/events/{event['id']}"
    response = client.post(f"{path}/book", headers=buyer, json={"tickets": 2})
    assert response.status_code == 201
    booking = response.json()
    assert booking["tickets"] == 2
    assert booking["event"]["id"] == event["id"]
    assert booking["total_price"] == "24.70"
    assert booking["status"] == "confirmed"
    assert datetime.fromisoformat(booking["booked_at"]).tzinfo is not None
    assert client.get("/api/events", headers=buyer).json()[0]["seats_available"] == 3
    details = {key: value for key, value in event_payload.items() if key != "seats_available"}
    updated = client.put(path, headers=admin, json={**details, "ticket_price": "22.45"})
    assert updated.status_code == 200
    assert updated.json()["seats_available"] == 3
    assert client.get("/api/bookings/me", headers=buyer).json()[0]["total_price"] == "24.70"
    assert client.get("/api/bookings/me", headers=admin).json() == []
    assert client.delete(path, headers=admin).status_code == 409


@pytest.mark.parametrize("payload,status", [({}, 422), ({"tickets": 0}, 422), ({"tickets": -1}, 422),
    ({"tickets": 1.5}, 422), ({"tickets": True}, 422), ({"tickets": 6}, 409)])
def test_rejected_booking_preserves_seats(client, buyer, event, payload, status):
    rejected = client.post(f"/api/events/{event['id']}/book", headers=buyer, json=payload)
    assert rejected.status_code == status
    assert client.get("/api/events", headers=buyer).json()[0]["seats_available"] == 5
    assert client.get("/api/bookings/me", headers=buyer).json() == []


def test_booking_race_does_not_oversell(client, buyer, admin, event):
    ready = Barrier(2)

    def book(headers):
        ready.wait(timeout=10)
        return client.post(f"/api/events/{event['id']}/book", headers=headers, json={"tickets": 5}).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(book, [buyer, admin])) == [201, 409]
    assert client.get("/api/events", headers=buyer).json()[0]["seats_available"] == 0


def test_cancellation_and_adding_seats(client, buyer, admin, event):
    event_path = f"/api/events/{event['id']}"
    booking = client.post(f"{event_path}/book", headers=buyer, json={"tickets": 2}).json()
    path = f"/api/bookings/{booking['id']}/cancel"
    stranger = account(client, "other@example.com")
    assert client.post(path, headers=stranger).status_code == 403
    assert client.post(path, headers=buyer).json()["status"] == "cancelled"
    assert client.post(path, headers=buyer).status_code == 409
    assert client.get("/api/events", headers=buyer).json()[0]["seats_available"] == 5
    assert client.post(f"{event_path}/add-seats", headers=buyer, json={"seats": 3}).status_code == 403
    assert client.post(f"{event_path}/add-seats", headers=admin, json={"seats": 0}).status_code == 422
    assert client.post(f"{event_path}/add-seats", headers=admin, json={"seats": 3}).json()["seats_available"] == 8


def test_started_event_cannot_be_booked_or_cancelled(client, buyer, admin, event, event_payload):
    event_path = f"/api/events/{event['id']}"
    booking = client.post(f"{event_path}/book", headers=buyer, json={"tickets": 2}).json()
    yesterday = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    client.put(event_path, headers=admin, json={**event_payload, "starts_at": yesterday})
    assert client.post(f"{event_path}/book", headers=buyer, json={"tickets": 1}).status_code == 409
    assert client.post(f"/api/bookings/{booking['id']}/cancel", headers=buyer).status_code == 409

