from unittest.mock import AsyncMock, MagicMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from app.app import app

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