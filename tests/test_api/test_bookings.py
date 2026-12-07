from contextlib import asynccontextmanager
from datetime import UTC, datetime
from unittest.mock import ANY, AsyncMock, MagicMock

from app import schemas
from app.api import bookings as bookings_api

@asynccontextmanager
async def fake_transaction():
    yield MagicMock()

async def test_create_booking_returns_201(client, monkeypatch):
    booking = schemas.CreateBookingResponseModel(
        id=1,
        event_name="Python Meetup",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    create_booking_mock = AsyncMock(return_value=booking)

    monkeypatch.setattr(bookings_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        bookings_api.bookings_service,
        "create_booking",
        create_booking_mock,
    )

    response = await client.post("/events/3/bookings", json={"user_id": 10})

    assert response.status_code == 201
    assert response.json()["id"] == 1
    assert response.json()["event_name"] == "Python Meetup"
    create_booking_mock.assert_awaited_once_with(
        session=ANY,
        event_id=3,
        user_id=10,
    )

async def test_delete_booking_returns_200(client, monkeypatch):
    delete_booking_mock = AsyncMock(
        return_value=schemas.DeleteBookingResponseModel(message="Booking was deleted")
    )

    monkeypatch.setattr(bookings_api, "transaction", fake_transaction)
    monkeypatch.setattr(
        bookings_api.bookings_service,
        "delete_booking",
        delete_booking_mock,
    )

    response = await client.delete("/events/3/bookings/10")

    assert response.status_code == 200
    assert response.json() == {"message": "Booking was deleted"}
    delete_booking_mock.assert_awaited_once_with(
        session=ANY,
        event_id=3,
        user_id=10,
    )
