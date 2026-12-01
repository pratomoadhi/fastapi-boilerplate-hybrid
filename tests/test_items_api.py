from httpx import AsyncClient

from tests.factories import create_sample_item


async def test_health_and_full_crud(client: AsyncClient) -> None:
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "database": "sqlite"}

    created = await create_sample_item(client, title="Hybrid Note", metadata={"tier": "hybrid"})
    item_id = created["id"]
    assert created["metadata"] == {"tier": "hybrid"}

    fetched = await client.get(f"/api/v1/items/{item_id}")
    assert fetched.status_code == 200
    assert fetched.json()["title"] == "Hybrid Note"

    patched = await client.patch(
        f"/api/v1/items/{item_id}", json={"status": "archived", "title": "Archived Note"}
    )
    assert patched.status_code == 200
    assert patched.json()["status"] == "archived"
    assert patched.json()["title"] == "Archived Note"

    deleted = await client.delete(f"/api/v1/items/{item_id}")
    assert deleted.status_code == 204

    not_found = await client.get(f"/api/v1/items/{item_id}")
    assert not_found.status_code == 404
    assert not_found.json()["error"]["code"] == "ITEM_NOT_FOUND"


async def test_list_filter_and_pagination(client: AsyncClient) -> None:
    await create_sample_item(client, title="Item 1", status="active")
    await create_sample_item(client, title="Item 2", status="archived")
    await create_sample_item(client, title="Item 3", status="active")

    filtered = await client.get("/api/v1/items?status=active&limit=1&offset=0")
    assert filtered.status_code == 200
    body = filtered.json()
    assert body["meta"] == {"limit": 1, "offset": 0, "total": 2}
    assert len(body["data"]) == 1