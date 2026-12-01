from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.domain.models import Item, ItemStatus


class ItemCreateRequest(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    content: str | None = Field(default=None, max_length=10_000)
    status: ItemStatus = ItemStatus.ACTIVE
    metadata: dict[str, Any] = Field(default_factory=dict)


class ItemPatchRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=160)
    content: str | None = Field(default=None, max_length=10_000)
    status: ItemStatus | None = None
    metadata: dict[str, Any] | None = None


class ItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    content: str | None
    status: ItemStatus
    metadata: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_domain(cls, item: Item) -> "ItemResponse":
        return cls(
            id=item.id,
            title=item.title,
            content=item.content,
            status=item.status,
            metadata=item.metadata,
            created_at=item.created_at,
            updated_at=item.updated_at,
        )


class PageMeta(BaseModel):
    limit: int
    offset: int
    total: int


class ItemListResponse(BaseModel):
    data: list[ItemResponse]
    meta: PageMeta