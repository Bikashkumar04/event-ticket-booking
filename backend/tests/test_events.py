from datetime import UTC, datetime, timedelta

import pytest


def test_create_update_and_delete_event(client, buyer, admin, event_payload):
    path = "/api/events"
    assert client.get(path).status_code == 401
    assert client.post(path, json=event_payload, headers=buyer).status_code == 403
    first = client.post(path, json=event_payload, headers=admin)
    assert first.status_code == 201
    assert client.post(path, json=event_payload, headers=admin).status_code == 409
    second = client.post(path, json={**event_payload, "code": "JAZZ-2"}, headers=admin).json()
    assert client.put(f"{path}/{second['id']}", json=event_payload, headers=admin).status_code == 409
    event_path = f"{path}/{first.json()['id']}"
    assert client.put(event_path, json={**event_payload, "name": "Updated"}, headers=admin).status_code == 200
    assert client.delete(event_path, headers=buyer).status_code == 403
    assert client.delete(event_path, headers=admin).status_code == 204


@pytest.mark.parametrize("filters", [
    {"name": "night"}, {"venue": "blue"}, {"category": "CONCERT"},
    {"min_price": "12.34", "max_price": "12.35"},
    {"date_from": "START", "date_to": "START"},
])
def test_search_filters(client, buyer, admin, event, event_payload, filters):
    unrelated = {**event_payload, "code": "OTHER", "name": "Track Meet",
                 "venue": "Stadium", "category": "sports", "ticket_price": "50",
                 "starts_at": (datetime.now(UTC) + timedelta(days=3)).isoformat()}
    assert client.post("/api/events", json=unrelated, headers=admin).status_code == 201
    query = {key: event_payload["starts_at"] if value == "START" else value for key, value in filters.items()}
    response = client.get("/api/events/search", params=query, headers=buyer)
    assert [item["id"] for item in response.json()] == [event["id"]]


def test_upcoming_events_and_invalid_input(client, buyer, admin, event, event_payload):
    yesterday = (datetime.now(UTC) - timedelta(days=1)).isoformat()
    assert client.post("/api/events", json={**event_payload, "code": "PAST", "starts_at": yesterday}, headers=admin).status_code == 201
    events = client.get("/api/events", headers=buyer).json()
    assert [item["id"] for item in events] == [event["id"]]
    for override in ({"ticket_price": "-1"}, {"ticket_price": "1.001"}, {"seats_available": -1}, {"seats_available": 1.5}):
        assert client.post("/api/events", json={**event_payload, **override}, headers=admin).status_code == 422
    for query in ({"min_price": 10, "max_price": 1}, {"date_from": event_payload["starts_at"], "date_to": yesterday}):
        assert client.get("/api/events/search", params=query, headers=buyer).status_code == 422

