"""Fake order gateway and exchange: streams random events as JSON lines on stdout.

    python -m app.devtools.fake_feed --rate 50 --seed 1 --duplicate-rate 0.05

Events are the inbound models in app/schemas.py. --duplicate-rate re-sends some
fills verbatim, as a retrying venue would, to exercise idempotent ingestion.
--seed fixes everything except timestamps.

The only state kept is what is needed to emit a plausible stream (leaves
quantity per working order, so there are no overfills). This is test tooling,
not the order state machine.
"""

import argparse
import os
import random
import sys
import time
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from itertools import count, islice

from app.schemas import (
    CancelEvent,
    FillEvent,
    InboundEvent,
    NewOrderEvent,
    OrderType,
    RejectEvent,
    Side,
)

# (symbol, starting mid, tick size). Symbols match db/seeds/instruments.sql.
INSTRUMENTS: tuple[tuple[str, Decimal, Decimal], ...] = (
    ("AAPL", Decimal("230.00"), Decimal("0.01")),
    ("MSFT", Decimal("430.00"), Decimal("0.01")),
    ("NVDA", Decimal("140.00"), Decimal("0.01")),
    ("SPY", Decimal("600.00"), Decimal("0.01")),
    ("QQQ", Decimal("520.00"), Decimal("0.01")),
    ("ESH7", Decimal("6100.00"), Decimal("0.25")),
)
TRADERS = ("alice", "bob", "carol", "dan")
VENUES = ("XNAS", "ARCX", "BATS")
MAX_WORKING_ORDERS = 500


@dataclass(slots=True)
class _Working:
    order: NewOrderEvent
    leaves: int


class FakeExchange:
    def __init__(self, seed: int | None = None, duplicate_rate: float = 0.0) -> None:
        self._rng = random.Random(seed)
        self._duplicate_rate = duplicate_rate
        self._run_id = f"{self._rng.getrandbits(32):08x}"
        self._order_seq = count(1)
        self._exec_seq = count(1)
        self._mids = {symbol: mid for symbol, mid, _ in INSTRUMENTS}
        self._ticks = {symbol: tick for symbol, _, tick in INSTRUMENTS}
        self._working: list[_Working] = []

    def events(self) -> Iterator[InboundEvent]:
        """Endless event stream."""
        while True:
            event = self._next_event()
            yield event
            if isinstance(event, FillEvent) and self._rng.random() < self._duplicate_rate:
                yield event

    def _next_event(self) -> InboundEvent:
        roll = self._rng.random()
        if not self._working or (roll < 0.35 and len(self._working) < MAX_WORKING_ORDERS):
            return self._new_order()

        index = self._rng.randrange(len(self._working))
        working = self._working[index]
        if roll < 0.90:
            return self._fill(index, working)

        del self._working[index]
        order_id = working.order.client_order_id
        now = datetime.now(UTC)
        # Only an order with no fills can be rejected.
        if roll > 0.98 and working.leaves == working.order.quantity:
            return RejectEvent(client_order_id=order_id, reason="risk limit exceeded", ts=now)
        return CancelEvent(client_order_id=order_id, ts=now)

    def _walk(self, symbol: str) -> Decimal:
        tick = self._ticks[symbol]
        self._mids[symbol] = max(tick, self._mids[symbol] + tick * self._rng.randint(-3, 3))
        return self._mids[symbol]

    def _new_order(self) -> NewOrderEvent:
        symbol = self._rng.choice(INSTRUMENTS)[0]
        order_type = OrderType.LIMIT if self._rng.random() < 0.8 else OrderType.MARKET
        limit_price = None
        if order_type is OrderType.LIMIT:
            limit_price = self._walk(symbol) + self._ticks[symbol] * self._rng.randint(-5, 5)
        quantity = self._rng.choice((1, 5, 10, 25, 100, 200, 500, 1000))

        order = NewOrderEvent(
            client_order_id=f"{self._run_id}-O{next(self._order_seq)}",
            symbol=symbol,
            trader_id=self._rng.choice(TRADERS),
            side=self._rng.choice((Side.BUY, Side.SELL)),
            order_type=order_type,
            quantity=Decimal(quantity),
            limit_price=limit_price,
            ts=datetime.now(UTC),
        )
        self._working.append(_Working(order, quantity))
        return order

    def _fill(self, index: int, working: _Working) -> FillEvent:
        order = working.order
        quantity = working.leaves
        if self._rng.random() < 0.6:
            quantity = self._rng.randint(1, working.leaves)
        working.leaves -= quantity
        if working.leaves == 0:
            del self._working[index]

        price = self._walk(order.symbol)
        # Never fill through the limit.
        if order.limit_price is not None:
            clamp = min if order.side is Side.BUY else max
            price = clamp(price, order.limit_price)

        return FillEvent(
            venue=self._rng.choice(VENUES),
            exec_id=f"{self._run_id}-E{next(self._exec_seq)}",
            client_order_id=order.client_order_id,
            symbol=order.symbol,
            side=order.side,
            quantity=Decimal(quantity),
            price=price,
            executed_at=datetime.now(UTC),
        )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rate", type=float, default=20.0, help="events/sec, 0 = unthrottled")
    parser.add_argument("--count", type=int, default=None, help="stop after N events")
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--duplicate-rate", type=float, default=0.0, help="0..1")
    args = parser.parse_args(argv)
    if args.rate < 0 or not 0 <= args.duplicate_rate <= 1:
        parser.error("--rate must be >= 0 and --duplicate-rate within 0..1")
    if args.count is not None and args.count < 0:
        parser.error("--count must be >= 0")

    feed = FakeExchange(seed=args.seed, duplicate_rate=args.duplicate_rate)
    interval = 1.0 / args.rate if args.rate else 0.0
    deadline = time.monotonic()
    try:
        for event in islice(feed.events(), args.count):
            print(event.model_dump_json(), flush=True)
            if interval:
                # Absolute deadlines, so the average rate does not drift.
                deadline += interval
                time.sleep(max(0.0, deadline - time.monotonic()))
    except KeyboardInterrupt:
        pass
    except BrokenPipeError:
        # Reader went away (e.g. `| head`). Stop the exit-time flush failing too.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


if __name__ == "__main__":
    main()
