from typing import Any

from sqlalchemy import Select, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.persistence.orm_models import ItemRow
from app.domain.models import Item, ItemStatus, new_id, utc_now


def _to_domain(row: ItemRow) -> Item:
    return Item(
        id=row.id,
        title=row.title,
        content=row.content,
        status=ItemStatus(row.status),
        metadata=dict(row.metadata_json),
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class SqlAlchemyItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(
        self,
        *,
        title: str,
        content: str | None,
        status: ItemStatus,
        metadata: dict[str, Any],
    ) -> Item:
        now = utc_now()
        row = ItemRow(
            id=new_id(),
            title=title,
            content=content,
            status=status.value,
            metadata_json=dict(metadata),
            created_at=now,
            updated_at=now,
        )
        self._session.add(row)
        await self._session.commit()
        await self._session.refresh(row)
        return _to_domain(row)

    async def get_by_id(self, item_id: str) -> Item | None:
        stmt = select(ItemRow).where(ItemRow.id == item_id)
        result = await self._session.execute(stmt)
        row = result.scalar_one_or_none()
        return _to_domain(row) if row is not None else None

    async def list_items(
        self, *, limit: int, offset: int, status: ItemStatus | None = None
    ) -> tuple[list[Item], int]:
        filtered: Select[tuple[ItemRow]] = select(ItemRow)
        count_stmt = select(func.count()).select_from(ItemRow)

        if status is not None:
            filtered = filtered.where(ItemRow.status == status.value)
            count_stmt = count_stmt.where(ItemRow.status == status.value)

        total = int((await self._session.execute(count_stmt)).scalar_one())
        rows = (
            await self._session.execute(
                filtered.order_by(ItemRow.created_at.desc(), ItemRow.id.asc())
                .limit(limit)
                .offset(offset)
            )
        ).scalars()
        return [_to_domain(r) for r in rows.all()], total

    async def update(
        self,
        item: Item,
        *,
        title: str | None = None,
        content: str | None = None,
        status: ItemStatus | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> Item:
        stmt = select(ItemRow).where(ItemRow.id == item.id)
        row = (await self._session.execute(stmt)).scalar_one()

        if title is not None:
            row.title = title
        row.content = content
        if status is not None:
            row.status = status.value
        if metadata is not None:
            row.metadata_json = dict(metadata)
        row.updated_at = utc_now()

        await self._session.commit()
        await self._session.refresh(row)
        return _to_domain(row)

    async def delete(self, item_id: str) -> bool:
        stmt = delete(ItemRow).where(ItemRow.id == item_id)
        result = await self._session.execute(stmt)
        await self._session.commit()
        return bool(result.rowcount and result.rowcount > 0)