from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from app.adapters.http.errors import register_http_error_handlers
from app.adapters.http.items_router import router as items_router
from app.adapters.persistence.database import (
    build_engine,
    check_db_health,
    create_session_maker,
    ensure_schema,
)
from app.config import settings


def create_app(
    *,
    db_engine: AsyncEngine | None = None,
    session_maker: async_sessionmaker[AsyncSession] | None = None,
    auto_create_schema: bool = True,
) -> FastAPI:
    owned_engine = db_engine is None
    active_engine = db_engine or build_engine()
    active_session_maker = session_maker or create_session_maker(active_engine)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.db_engine = active_engine
        app.state.session_maker = active_session_maker
        if auto_create_schema:
            await ensure_schema(active_engine)
        yield
        if owned_engine:
            await active_engine.dispose()

    app = FastAPI(title=settings.app_name, lifespan=lifespan)
    app.state.db_engine = active_engine
    app.state.session_maker = active_session_maker
    register_http_error_handlers(app)

    @app.middleware("http")
    async def request_id_middleware(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = request.headers.get("X-Request-ID") or str(uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/health", tags=["health"])
    async def health(request: Request) -> dict[str, str]:
        dialect = await check_db_health(request.app.state.db_engine)
        return {"status": "ok", "database": dialect}

    app.include_router(items_router)
    return app


app = create_app()