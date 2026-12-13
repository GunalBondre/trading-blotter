"""Example test. ASGITransport does not run the lifespan, so no database is needed."""

import asyncio

from httpx import ASGITransport, AsyncClient

from app.main import create_app


def test_healthz_returns_ok() -> None:
    async def call() -> tuple[int, dict[str, str]]:
        transport = ASGITransport(app=create_app())
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get("/healthz")
            return response.status_code, response.json()

    assert asyncio.run(call()) == (200, {"status": "ok"})
