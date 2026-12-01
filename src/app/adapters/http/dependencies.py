from collections.abc import AsyncIterator

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.adapters.persistence.sqlalchemy_item_repo import SqlAlchemyItemRepository
from app.application.item_service import ItemService


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    session_maker: async_sessionmaker[AsyncSession] = request.app.state.session_maker
    async with session_maker() as session:
        yield session


def get_item_service(session: AsyncSession = Depends(get_db_session)) -> ItemService:
    repo = SqlAlchemyItemRepository(session)
    return ItemService(repo)