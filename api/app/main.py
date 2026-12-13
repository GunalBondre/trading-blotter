"""Application factory."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import ws
from app.config import get_settings
from app.db import create_pool
from app.routers import fills, health, instruments, orders, positions


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    app.state.pool = await create_pool(get_settings())
    try:
        yield
    finally:
        await app.state.pool.close()


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    app = FastAPI(title="blotter-api", lifespan=lifespan)
    app.include_router(health.router)
    for module in (instruments, orders, fills, positions):
        app.include_router(module.router, prefix="/api")
    app.include_router(ws.router)
    return app


app = create_app()
