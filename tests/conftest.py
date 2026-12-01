from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine

from app.adapters.persistence.database import create_session_maker
from app.main import create_app


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    test_engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    test_session_maker = create_session_maker(test_engine)
    app = create_app(db_engine=test_engine, session_maker=test_session_maker)

    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac

    await test_engine.dispose()