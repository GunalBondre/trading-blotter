"""WebSocket endpoint stub.

Greets the client, then holds the connection open until it disconnects.

There is no authentication or Origin check yet. Ports are published on
127.0.0.1 only; add both before exposing this to anyone else.

TODO: register the socket with FanoutHub (app/services/fanout.py), send a
snapshot, then stream upserts. All sends must go through the hub's per-client
queue so there is exactly one writer per socket.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.schemas import HelloMessage

router = APIRouter()


@router.websocket("/ws/blotter")
async def blotter_socket(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        await websocket.send_text(HelloMessage().model_dump_json())
        while True:
            # Client messages are ignored for now; reading detects disconnects.
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
