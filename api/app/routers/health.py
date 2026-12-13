"""Liveness and readiness probes."""

import asyncio
import logging

from fastapi import APIRouter, HTTPException

from app.db import PoolDep

log = logging.getLogger(__name__)
router = APIRouter(tags=["health"])


@router.get("/healthz")
async def healthz() -> dict[str, str]:
    """Process is up. Touches no dependencies."""
    return {"status": "ok"}


@router.get("/readyz")
async def readyz(pool: PoolDep) -> dict[str, str]:
    """Database is reachable."""
    try:
        async with asyncio.timeout(1.0):
            await pool.fetchval("SELECT 1")
    except Exception as exc:
        log.warning("readiness check failed: %r", exc)
        raise HTTPException(status_code=503, detail="database unavailable") from exc
    return {"status": "ok"}
