# ADR-001: SQLite-First Default Behind Protocol Ports

## Context
Local development and fast test runs benefit from zero-infrastructure SQLite, while multi-user or production environments may require PostgreSQL or MySQL.

## Decision
- Define domain models (`Item`, `ItemStatus`) and repository contracts (`ItemRepositoryPort`) using `typing.Protocol` in `app.domain`, free of ORM or web-framework imports.
- Default `APP_DATABASE_URL` to `sqlite+aiosqlite:///./data/app.db` with `PRAGMA journal_mode=WAL;`, `PRAGMA foreign_keys=ON;`, and `PRAGMA busy_timeout=5000;`.
- Swap to PostgreSQL or MySQL via `APP_DATABASE_URL` and Alembic migrations without changing `ItemService` or HTTP routers.

## Consequences
- Domain and application logic can be unit-tested with lightweight in-memory fakes or SQLite.
- Dialect-specific features stay isolated inside `adapters/persistence/` and Alembic migrations.