"""Idempotent ingestion of execution reports."""

from enum import StrEnum

import asyncpg

from app.schemas import CancelEvent, FillEvent, NewOrderEvent, OrderRow, RejectEvent


class IngestOutcome(StrEnum):
    APPLIED = "applied"
    DUPLICATE = "duplicate"  # identical retry; nothing changed


class UnknownOrder(Exception):
    """No order has this client_order_id (yet)."""


class ConflictingDuplicate(Exception):
    """(venue, exec_id) already exists with different economic fields."""


async def ingest_fill(pool: asyncpg.Pool, fill: FillEvent) -> tuple[IngestOutcome, OrderRow | None]:
    """Apply a fill exactly once.

    In ONE transaction: lock the order row, insert the fill using the unique
    (venue, exec_id) key, and only if a row was actually inserted, advance the
    order with app.domain.order_state.transition. Publish to the fan-out hub
    after commit, never before.

    Returns the updated order for APPLIED, None for DUPLICATE. Raises
    UnknownOrder, ConflictingDuplicate or InvalidTransition.

    TODO: implement.
    """
    raise NotImplementedError


async def ingest_order_event(
    pool: asyncpg.Pool, event: NewOrderEvent | CancelEvent | RejectEvent
) -> tuple[IngestOutcome, OrderRow | None]:
    """Apply a new, cancel or reject event exactly once.

    New orders are keyed on client_order_id. Cancels and rejects go through
    app.domain.order_state.transition under the same row lock as fills, and a
    repeat against an order already in that state is DUPLICATE, not an error.

    TODO: implement.
    """
    raise NotImplementedError
