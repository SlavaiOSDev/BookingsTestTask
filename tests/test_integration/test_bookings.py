import pytest

from tests.test_integration.test_event import create_event


async def test_create_booking_success_201(client):
    event = await create_event(client, name="Python Meetup", capacity=2)

    response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 10},
    )

    booking = response.json()

    assert response.status_code == 201
    assert booking["id"] == 1
    assert booking["event_name"] == "Python Meetup"
    assert booking["created_at"]


async def test_create_booking_returns_404_for_missing_event(client):
    response = await client.post(
        "/events/999/bookings",
        json={"user_id": 10},
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Event not found"}


async def test_create_booking_returns_409_for_duplicate_user(client):
    event = await create_event(client, capacity=2)

    first_response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 10},
    )
    second_response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 10},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {
        "detail": "User already has a booking for this event",
    }


async def test_create_booking_returns_409_when_event_is_full(client):
    event = await create_event(client, capacity=1)

    first_response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 10},
    )
    second_response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 20},
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json() == {"detail": "No available seats"}


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"user_id": "not-an-integer"},
    ],
)
async def test_create_booking_returns_422_for_invalid_body(client, body):
    event = await create_event(client)

    response = await client.post(
        f"/events/{event['id']}/bookings",
        json=body,
    )

    assert response.status_code == 422


async def test_delete_booking_success_200(client):
    event = await create_event(client)
    create_response = await client.post(
        f"/events/{event['id']}/bookings",
        json={"user_id": 10},
    )

    delete_response = await client.delete(f"/events/{event['id']}/bookings/10")

    assert create_response.status_code == 201
    assert delete_response.status_code == 200
    assert delete_response.json() == {"message": "Booking was deleted"}


async def test_delete_booking_returns_404_when_booking_is_missing(client):
    event = await create_event(client)

    response = await client.delete(f"/events/{event['id']}/bookings/10")

    assert response.status_code == 404
    assert response.json() == {"detail": "Booking not found"}
