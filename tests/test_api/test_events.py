from contextlib import asynccontextmanager
from datetime import UTC, datetime
from unittest.mock import ANY, AsyncMock, MagicMock

from fastapi import HTTPException

from app import schemas
from app.api import events as events_api


@asynccontextmanager
async def fake_transaction():
    yield MagicMock()


async def test_get_event_returns_200(client, monkeypatch):
    expected_event = schemas.EventResponseModel(
        id=1,
        name="Python Meetup",
        capacity=100,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    expected_response = schemas.GetEventResponse(event=expected_event)

    get_event_mock = AsyncMock(return_value=expected_response)

    monkeypatch.setattr(events_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        events_api.events_service,
        "get_event",
        get_event_mock,
    )

    response = await client.get("/events/1")

    assert response.status_code == 200
    assert response.json()["event"]["id"] == 1
    assert response.json()["event"]["name"] == "Python Meetup"

    get_event_mock.assert_awaited_once_with(session=ANY, event_id=1)

async def test_get_event_returns_404(client, monkeypatch):
    get_event_mock = AsyncMock(
        side_effect=HTTPException(
            status_code=404,
            detail="Event not found",
        )
    )

    monkeypatch.setattr(events_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        events_api.events_service,
        "get_event",
        get_event_mock,
    )

    response = await client.get("/events/2")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Event not found",
    }

    get_event_mock.assert_awaited_once_with(session=ANY, event_id=2)

async def test_get_events_returns_200(client, monkeypatch):
    event = schemas.EventResponseModel(
        id=1,
        name="Python Meetup",
        capacity=100,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    get_events_mock = AsyncMock(return_value=schemas.GetEventsResponse(events=[event]))

    monkeypatch.setattr(events_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        events_api.events_service,
        "get_events",
        get_events_mock
    )

    response = await client.get("/events?offset=5&limit=2")

    assert response.status_code == 200
    assert response.json()["events"][0]["id"] == 1
    get_events_mock.assert_awaited_once_with(
        session=ANY,
        offset=5,
        limit=2
    )

async def test_create_event_returns_201(client, monkeypatch):
    event = schemas.EventResponseModel(
        id=1,
        name="Python Meetup",
        capacity=100,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    create_event_mock = AsyncMock(return_value=event)

    monkeypatch.setattr(events_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        events_api.events_service,
        "create_event",
        create_event_mock
    )

    response = await client.post(
        "/events",
        json={"name": "Python Meetup", "capacity": 100},
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["name"] == "Python Meetup"
    create_event_mock.assert_awaited_once_with(
        session=ANY,
        name="Python Meetup",
        capacity=100,
    )
