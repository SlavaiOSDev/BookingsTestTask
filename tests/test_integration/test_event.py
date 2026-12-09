from typing import Any

import pytest


async def create_event(client, name="Python Meetup", capacity=10) -> dict[str, Any]:
    create_response = await client.post(
        "/events",
        json={
            "name": name,
            "capacity": capacity,
        },
    )

    return create_response.json()


async def test_create_event_success_201(client):
    create_response = await client.post(
        "/events",
        json={
            "name": "Python Meetup",
            "capacity": 10,
        },
    )

    created_event = create_response.json()

    assert create_response.status_code == 201
    assert created_event["name"] == "Python Meetup"
    assert created_event["capacity"] == 10


@pytest.mark.parametrize(
    "name, capacity",
    [
        ("Python Meetup", -10),
        ("Python Meetup", 0),
        ("", 100),
        ("Python Meetup " + "a" * 256, 10000),
    ],
)
async def test_create_event_validation_error(client, name, capacity):
    create_response = await client.post(
        "/events",
        json={
            "name": name,
            "capacity": capacity,
        },
    )

    assert create_response.status_code == 422


async def test_get_event_success(client):
    created_event = await create_event(client)

    get_response = await client.get(f"/events/{created_event['id']}")

    assert get_response.status_code == 200
    assert get_response.json()["event"]["name"] == "Python Meetup"
    assert get_response.json()["event"]["capacity"] == 10


async def test_create_event_similar_events(client):
    create_response = await client.post(
        "/events",
        json={
            "name": "name",
            "capacity": 2,
        },
    )

    create_response2 = await client.post(
        "/events",
        json={
            "name": "name",
            "capacity": 2,
        },
    )

    assert create_response.status_code == 201
    assert create_response2.status_code == 201


@pytest.mark.parametrize(
    "offset, limit, expected_indexes",
    [
        (0, 1, [0]),
        (0, 2, [0, 1]),
        (1, 1, [1]),
        (2, 1, [2]),
        (4, 1, []),
        (0, 4, [0, 1, 2]),
    ],
)
async def test_get_events_success_200(client, offset, limit, expected_indexes):
    created_event1 = await create_event(client, "name1", 10)
    created_event2 = await create_event(client, "name2", 20)
    created_event3 = await create_event(client, "name3", 30)

    get_response = await client.get(
        "/events",
        params={
            "offset": offset,
            "limit": limit,
        },
    )

    created_events = [created_event1, created_event2, created_event3]
    expected_events = [created_events[index] for index in expected_indexes]

    assert get_response.status_code == 200
    assert get_response.json()["events"] == expected_events
    assert len(get_response.json()["events"]) == len(expected_events)


@pytest.mark.parametrize(
    "offset, limit",
    [
        (-1, 1),
        (0, 101),
        (0, -1),
        (0, 0),
    ],
)
async def test_get_events_validation_error_422(client, offset, limit):
    get_response = await client.get(
        "/events",
        params={
            "offset": offset,
            "limit": limit,
        },
    )

    assert get_response.status_code == 422
