"""Order state machine.

    new ──fill──▶ partially_filled ──fill──▶ filled
     │                   │
     ├──cancel───────────┴──▶ cancelled
     └──reject──▶ rejected

(new can also go straight to filled.) filled, cancelled and rejected are terminal.
"""

from dataclasses import dataclass
from decimal import Decimal

from app.schemas import OrderStatus


@dataclass(frozen=True, slots=True)
class OrderState:
    status: OrderStatus
    quantity: Decimal
    filled_quantity: Decimal
    version: int


@dataclass(frozen=True, slots=True)
class Fill:
    quantity: Decimal


@dataclass(frozen=True, slots=True)
class Cancel:
    pass


@dataclass(frozen=True, slots=True)
class Reject:
    reason: str


OrderTransition = Fill | Cancel | Reject


class InvalidTransition(Exception):
    """The event is not legal for the order's current state."""


def transition(order: OrderState, event: OrderTransition) -> OrderState:
    """Return the state after applying event, with version incremented.

    Pure: never mutates order. Raises InvalidTransition for illegal events,
    including overfills and non-positive fill quantities.

    TODO: implement. Decide how to treat a fill that arrives after a cancel
    (a real race: the venue filled before it saw the cancel).
    """
    raise NotImplementedError
