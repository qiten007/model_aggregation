import pytest
from httpx import AsyncClient, ASGITransport
from app.api import create_app


@pytest.fixture
def app():
    return create_app()


@pytest.mark.asyncio
async def test_health_endpoint(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"


@pytest.mark.asyncio
async def test_models_endpoint(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/v1/models")
        assert resp.status_code == 200
        data = resp.json()
        assert "data" in data
        assert len(data["data"]) > 0


@pytest.mark.asyncio
async def test_chat_completion_missing_model(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/v1/chat/completions", json={"messages": []})
        assert resp.status_code == 400
        data = resp.json()
        assert data["error"]["code"] == "missing_field"


@pytest.mark.asyncio
async def test_chat_completion_missing_messages(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post("/v1/chat/completions", json={"model": "gpt-4o"})
        assert resp.status_code == 400
        data = resp.json()
        assert data["error"]["code"] == "missing_field"


@pytest.mark.asyncio
async def test_chat_completion_model_not_found(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(
            "/v1/chat/completions",
            json={"model": "nonexistent", "messages": [{"role": "user", "content": "hi"}]},
        )
        assert resp.status_code == 404
        data = resp.json()
        assert data["error"]["code"] == "model_not_found"


@pytest.mark.asyncio
async def test_method_not_allowed(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.put("/v1/chat/completions")
        assert resp.status_code == 405
