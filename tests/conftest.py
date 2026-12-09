import os
from unittest.mock import AsyncMock, MagicMock

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

os.environ["DB_NAME"] = "fastapi_test"


from app.app import app
from app.db.engine import engine
from app.settings import settings

assert settings.db_name == "fastapi_test"


@pytest.fixture
def session_mock():
    session = AsyncMock(spec=AsyncSession)
    result = MagicMock()

    session.execute.return_value = result

    return session, result


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)

    async with AsyncClient(
        transport=transport,
        base_url="http://test",
    ) as client:
        yield client


@pytest_asyncio.fixture(autouse=True)
async def clean_test_database():
    async with engine.begin() as connection:
        await connection.execute(
            text("TRUNCATE TABLE bookings, events RESTART IDENTITY CASCADE")
        )

    yield
