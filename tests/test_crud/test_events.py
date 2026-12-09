from app.crud import events as events_crud


async def test_get_event_returns_event(session_mock):
    session, result = session_mock

    result.mappings.return_value.one_or_none.return_value = {
        "id": 1,
        "name": "Python Meetup",
        "capacity": 100,
        "created_at": "2026-01-01",
    }

    event = await events_crud.get_event(
        session=session,
        event_id=1,
    )

    assert event["id"] == 1
    assert event["name"] == "Python Meetup"

    session.execute.assert_awaited_once()


async def test_get_event_returns_none(session_mock):
    session, result = session_mock

    result.mappings.return_value.one_or_none.return_value = None

    event = await events_crud.get_event(
        session=session,
        event_id=1,
    )

    assert event is None

    session.execute.assert_awaited_once()


async def test_get_events_returns_events(session_mock):
    session, result = session_mock

    data = [
        {
            "id": 1,
            "name": "Python Meetup1",
            "capacity": 10,
            "created_at": "2026-01-01",
        },
        {
            "id": 2,
            "name": "Python Meetup2",
            "capacity": 100,
            "created_at": "2026-01-01",
        },
        {
            "id": 3,
            "name": "Python Meetup3",
            "capacity": 1000,
            "created_at": "2026-01-01",
        },
    ]

    result.mappings.return_value.all.return_value = data

    events = await events_crud.get_events(
        session=session,
        offset=0,
        limit=10,
    )

    assert events == data
    assert events[0] == data[0]
    assert events[1] == data[1]
    assert len(events) == 3

    session.execute.assert_awaited_once()


async def test_get_events_returns_none(session_mock):
    session, result = session_mock

    result.mappings.return_value.all.return_value = []

    events = await events_crud.get_events(
        session=session,
        offset=0,
        limit=10,
    )

    assert events == []

    session.execute.assert_awaited_once()


async def test_create_event_returns_created_event(session_mock):
    session, result = session_mock
    data = {
        "id": 1,
        "name": "Python Meetup",
        "capacity": 100,
        "created_at": "2026-01-01",
    }
    result.mappings.return_value.one.return_value = data

    event = await events_crud.create_event(
        session=session,
        name="Python Meetup",
        capacity=100,
    )

    assert event == data
    session.execute.assert_awaited_once()
