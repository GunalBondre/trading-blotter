"""Pydantic models for the two wire contracts.

Inbound  : events from the order gateway / venues (also what fake_feed emits).
Outbound : messages from this server to blotter clients over the WebSocket.
           web/src/types.ts mirrors these; change both together.

Decimals serialise to JSON strings, so no precision is lost in transit.
"""

from decimal import Decimal
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, TypeAdapter, model_validator


class Side(StrEnum):
    BUY = "buy"
    SELL = "sell"


class OrderType(StrEnum):
    LIMIT = "limit"
    MARKET = "market"


class OrderStatus(StrEnum):
    NEW = "new"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


# Bounds match the NUMERIC(20,8) columns.
Quantity = Annotated[Decimal, Field(gt=0, max_digits=20, decimal_places=8)]
Price = Annotated[Decimal, Field(max_digits=20, decimal_places=8)]
Identifier = Annotated[str, Field(min_length=1, max_length=64)]


class _Message(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


# --- Inbound events ---------------------------------------------------------


class NewOrderEvent(_Message):
    type: Literal["order_new"] = "order_new"
    client_order_id: Identifier
    symbol: Identifier
    trader_id: Identifier
    side: Side
    order_type: OrderType
    quantity: Quantity
    limit_price: Price | None = None
    ts: AwareDatetime

    @model_validator(mode="after")
    def _limit_price_matches_type(self) -> "NewOrderEvent":
        if (self.order_type is OrderType.LIMIT) != (self.limit_price is not None):
            raise ValueError("limit_price is required for limit orders and forbidden otherwise")
        return self


class FillEvent(_Message):
    type: Literal["fill"] = "fill"
    venue: Identifier
    exec_id: Identifier
    client_order_id: Identifier
    symbol: Identifier
    side: Side
    quantity: Quantity
    price: Price
    executed_at: AwareDatetime


class CancelEvent(_Message):
    type: Literal["order_cancel"] = "order_cancel"
    client_order_id: Identifier
    ts: AwareDatetime


class RejectEvent(_Message):
    type: Literal["order_reject"] = "order_reject"
    client_order_id: Identifier
    reason: str
    ts: AwareDatetime


InboundEvent = Annotated[
    NewOrderEvent | FillEvent | CancelEvent | RejectEvent, Field(discriminator="type")
]
inbound_event_adapter: TypeAdapter[InboundEvent] = TypeAdapter(InboundEvent)


# --- Outbound WebSocket messages --------------------------------------------


class OrderRow(_Message):
    """One blotter row: the current state of an order."""

    id: int
    client_order_id: str
    symbol: str
    trader_id: str
    side: Side
    order_type: OrderType
    quantity: Decimal
    filled_quantity: Decimal
    limit_price: Decimal | None
    avg_fill_price: Decimal | None
    status: OrderStatus
    version: int
    updated_at: AwareDatetime


class HelloMessage(_Message):
    type: Literal["hello"] = "hello"
    protocol: Literal[1] = 1


class SnapshotMessage(_Message):
    """Full state; replaces whatever the client holds."""

    type: Literal["snapshot"] = "snapshot"
    seq: int
    orders: list[OrderRow]


class UpsertMessage(_Message):
    """Changed rows only. A gap in seq means the client must resync."""

    type: Literal["upsert"] = "upsert"
    seq: int
    orders: list[OrderRow]


ServerMessage = HelloMessage | SnapshotMessage | UpsertMessage
