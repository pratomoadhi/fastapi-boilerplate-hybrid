from typing import Any

from httpx import AsyncClient


async def create_sample_item(
    client: AsyncClient,
    *,
    title: str = "Sample Item",
    content: str | None = "Sample content",
    status: str = "active",
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    payload: dict[str, Any] = {
        "title": title,
        "content": content,
        "status": status,
        "metadata": metadata if metadata is not None else {"source": "factory"},
    }
    resp = await client.post("/api/v1/items", json=payload)
    assert resp.status_code == 201
    return resp.json()