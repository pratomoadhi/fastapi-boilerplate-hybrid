from dataclasses import dataclass
from typing import Any

from app.domain.errors import EntityNotFoundError
from app.domain.models import Item, ItemStatus
from app.domain.ports import ItemRepositoryPort

_UNSET: Any = object()


@dataclass(frozen=True)
class CreateItemCommand:
    title: str
    content: str | None = None
    status: ItemStatus = ItemStatus.ACTIVE
    metadata: dict[str, Any] | None = None


@dataclass(frozen=True)
class UpdateItemCommand:
    title: str | None = _UNSET
    content: str | None = _UNSET
    status: ItemStatus | None = _UNSET
    metadata: dict[str, Any] | None = _UNSET


class ItemService:
    def __init__(self, repo: ItemRepositoryPort) -> None:
        self._repo = repo

    async def create(self, cmd: CreateItemCommand) -> Item:
        return await self._repo.create(
            title=cmd.title,
            content=cmd.content,
            status=cmd.status,
            metadata=cmd.metadata if cmd.metadata is not None else {},
        )

    async def get(self, item_id: str) -> Item:
        item = await self._repo.get_by_id(item_id)
        if item is None:
            raise EntityNotFoundError("item", item_id)
        return item

    async def list_items(
        self, *, limit: int, offset: int, status: ItemStatus | None = None
    ) -> tuple[list[Item], int]:
        return await self._repo.list_items(limit=limit, offset=offset, status=status)

    async def update(self, item_id: str, cmd: UpdateItemCommand) -> Item:
        existing = await self.get(item_id)
        return await self._repo.update(
            existing,
            title=existing.title if cmd.title is _UNSET else cmd.title,
            content=existing.content if cmd.content is _UNSET else cmd.content,
            status=existing.status if cmd.status is _UNSET else cmd.status,
            metadata=existing.metadata if cmd.metadata is _UNSET else (cmd.metadata or {}),
        )

    async def delete(self, item_id: str) -> None:
        deleted = await self._repo.delete(item_id)
        if not deleted:
            raise EntityNotFoundError("item", item_id)