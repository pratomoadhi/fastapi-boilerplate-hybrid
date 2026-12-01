# Hybrid AI Helper: New Domain Entity Scaffolder

Use this prompt with your coding assistant after you have designed the domain fields and invariants:

> Given the existing `Item` implementation across `domain/`, `application/item_service.py`, `adapters/persistence/`, `adapters/http/`, `alembic/versions/`, and `tests/`:
> 1. Implement a new `<Entity>` (`<entity>` table) matching the same `Protocol` port style and `AppError` conventions.
> 2. Keep domain models free of SQLAlchemy and FastAPI imports.
> 3. Include an Alembic migration and API tests using `tests/factories.py`.
> 4. Summarize any schema or validation assumptions for human review.