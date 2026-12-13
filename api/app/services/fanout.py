"""WebSocket fan-out with backpressure.

Invariant: publish() never awaits a socket. A slow client can only fill its own
bounded queue; it cannot delay ingestion or any other client.
"""

from fastapi import WebSocket

from app.schemas import ServerMessage


class Subscription:
    """One connected client: its socket, bounded queue and writer task."""

    async def run(self) -> None:
        """Drain the queue to the socket until the client leaves or is evicted.

        TODO: implement. This is the only code that writes to the socket. Apply a
        send timeout.
        """
        raise NotImplementedError


class FanoutHub:
    def __init__(self, queue_size: int) -> None:
        self.queue_size = queue_size

    def register(self, websocket: WebSocket) -> Subscription:
        """Add a client and return its subscription.

        TODO: implement. Snapshot and subsequent upserts must join up with no
        gap and no reordering.
        """
        raise NotImplementedError

    def unregister(self, subscription: Subscription) -> None:
        """Remove a client. Safe to call more than once.

        TODO: implement.
        """
        raise NotImplementedError

    def publish(self, message: ServerMessage) -> None:
        """Enqueue message for every client without blocking.

        Deliberately synchronous. Serialise once, not once per client. On a full
        queue, apply the slow-consumer policy (conflate by order id, or drop the
        client so it reconnects and takes a fresh snapshot). Never silently drop
        individual updates.

        TODO: implement.
        """
        raise NotImplementedError
