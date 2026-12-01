from typing import Any, Protocol

from app.domain.models import Item, ItemStatus


class ItemRepositoryPort(Protocol):
    async def create(
        self,
        *,
        title: str,
        content: str | None,
        status: ItemStatus,
        metadata: dict[str, Any],
    ) -> Item: ...

    async def get_by_id(self, item_id: str) -> Item | None: ...

    async def list_items(
        self, *, limit: int, offset: int, status: ItemStatus | None = None
    ) -> tuple[list[Item], int]: ...

    async def update(
        self,
        item: Item,
        *,
        title: str | None = ...,  # type: ignore[assignment]
        content: str | None = ...,  # type: ignore[assignment]
        status: ItemStatus | None = ...,  # type: ignore[assignment]
        metadata: dict[str, Any] | None = ...,  # type: ignore[assignment]
    ) -> Item: ...

    async def delete(self, item_id: str) -> bool: ...