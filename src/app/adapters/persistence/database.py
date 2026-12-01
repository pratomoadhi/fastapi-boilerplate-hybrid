from typing import Any

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import Settings, settings
from app.adapters.persistence.orm_models import Base


def build_engine(cfg: Settings = settings) -> AsyncEngine:
    cfg.ensure_sqlite_dir()
    kwargs: dict[str, Any] = {"pool_pre_ping": True}
    if not cfg.is_sqlite:
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20

    engine = create_async_engine(cfg.database_url, **kwargs)

    if cfg.is_sqlite:

        @event.listens_for(engine.sync_engine, "connect")
        def _set_sqlite_pragmas(dbapi_connection: Any, _connection_record: Any) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.execute(f"PRAGMA busy_timeout={cfg.sqlite_busy_timeout_ms};")
            cursor.close()

    return engine


def create_session_maker(target_engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(target_engine, expire_on_commit=False)


async def ensure_schema(target_engine: AsyncEngine) -> None:
    async with target_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def check_db_health(target_engine: AsyncEngine) -> str:
    async with target_engine.connect() as conn:
        await conn.execute(text("SELECT 1"))
    return target_engine.dialect.name