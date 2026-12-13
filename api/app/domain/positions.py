"""Position and P&L from fills."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal

from app.schemas import FillEvent


@dataclass(frozen=True, slots=True)
class Position:
    symbol: str
    net_quantity: Decimal = Decimal(0)  # negative = short
    avg_cost: Decimal = Decimal(0)  # per unit of the open quantity
    realized_pnl: Decimal = Decimal(0)  # in instrument currency


def apply_fill(position: Position, fill: FillEvent, multiplier: Decimal) -> Position:
    """Return the position after fill (average-cost method).

    Must handle opening, adding, reducing, closing, and flipping through zero in
    a single fill. The caller guarantees fill is not a duplicate.

    TODO: implement.
    """
    raise NotImplementedError


def unrealized_pnl(position: Position, mark_price: Decimal, multiplier: Decimal) -> Decimal:
    """Mark-to-market P&L of the open quantity.

    TODO: implement.
    """
    raise NotImplementedError


def positions_from_fills(
    fills: Iterable[FillEvent], multipliers: Mapping[str, Decimal]
) -> dict[str, Position]:
    """Rebuild positions by symbol from fills given in execution order.

    TODO: implement as a fold over apply_fill.
    """
    raise NotImplementedError
