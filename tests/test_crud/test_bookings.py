from app.crud import bookings as bookings_crud


async def test_count_bookings_for_event_success(session_mock):
    session, result = session_mock

    result.scalar_one.return_value = 3

    count = await bookings_crud.count_bookings_for_event(
        session=session,
        event_id=1,
    )

    assert count == 3

    session.execute.assert_awaited_once()


async def test_create_booking_return(session_mock):
    session, result = session_mock
    data = {
        "id": 1,
        "created_at": "2026-01-01",
    }
    result.mappings.return_value.one.return_value = data

    booking = await bookings_crud.create_booking(
        session=session,
        event_id=1,
        user_id=10,
    )

    assert booking == data
    session.execute.assert_awaited_once()


async def test_delete_booking_returns_deleted_rows_count(session_mock):
    session, result = session_mock
    result.rowcount = 1

    deleted_rows_count = await bookings_crud.delete_booking(
        session=session,
        event_id=1,
        user_id=10,
    )

    assert deleted_rows_count == 1
    session.execute.assert_awaited_once()
