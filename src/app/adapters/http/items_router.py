from fastapi import APIRouter, Depends, Query, status

from app.adapters.http.dependencies import get_item_service
from app.adapters.http.schemas import (
    ItemCreateRequest,
    ItemListResponse,
    ItemPatchRequest,
    ItemResponse,
    PageMeta,
)
from app.application.item_service import CreateItemCommand, ItemService, UpdateItemCommand
from app.domain.models import ItemStatus

router = APIRouter(prefix="/api/v1/items", tags=["items"])


@router.post("", response_model=ItemResponse, status_code=status.HTTP_201_CREATED)
async def create_item(
    body: ItemCreateRequest, service: ItemService = Depends(get_item_service)
) -> ItemResponse:
    created = await service.create(
        CreateItemCommand(
            title=body.title,
            content=body.content,
            status=body.status,
            metadata=body.metadata,
        )
    )
    return ItemResponse.from_domain(created)


@router.get("", response_model=ItemListResponse)
async def list_items(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    item_status: ItemStatus | None = Query(default=None, alias="status"),
    service: ItemService = Depends(get_item_service),
) -> ItemListResponse:
    items, total = await service.list_items(limit=limit, offset=offset, status=item_status)
    return ItemListResponse(
        data=[ItemResponse.from_domain(item) for item in items],
        meta=PageMeta(limit=limit, offset=offset, total=total),
    )


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: str, service: ItemService = Depends(get_item_service)
) -> ItemResponse:
    item = await service.get(item_id)
    return ItemResponse.from_domain(item)


@router.patch("/{item_id}", response_model=ItemResponse)
async def patch_item(
    item_id: str,
    body: ItemPatchRequest,
    service: ItemService = Depends(get_item_service),
) -> ItemResponse:
    fields = body.model_dump(exclude_unset=True)
    updated = await service.update(
        item_id,
        UpdateItemCommand(
            title=fields["title"] if "title" in fields else ...,  # type: ignore[arg-type]
            content=fields["content"] if "content" in fields else ...,  # type: ignore[arg-type]
            status=fields["status"] if "status" in fields else ...,  # type: ignore[arg-type]
            metadata=fields["metadata"] if "metadata" in fields else ...,  # type: ignore[arg-type]
        ),
    )
    return ItemResponse.from_domain(updated)


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: str, service: ItemService = Depends(get_item_service)) -> None:
    await service.delete(item_id)