"""FastAPI display server for the voice-RAG demo (optional, projector-friendly).

Run it alongside the voice agent so the browser shows each looked-up Pokémon
in real time:

    python -m display.server
    # then open http://localhost:8080

The server exposes:
  * GET  /          — serves the single-page frontend
  * POST /event     — tools post {"type": ..., "data": ...} here; broadcast to all WS clients
  * WS   /ws        — frontend connects here for live updates

Keep this file deliberately small. One module-level set of connected
sockets, guarded by an asyncio lock. No external pub/sub.
"""

from __future__ import annotations

import asyncio
import os
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

_HERE = os.path.dirname(os.path.abspath(__file__))
_STATIC_DIR = os.path.join(_HERE, "static")
_INDEX_HTML = os.path.join(_STATIC_DIR, "index.html")

_ALLOWED_EVENT_TYPES = {
    "pokemon_lookup",
    "type_lookup",
    "clear",
    "state_change",
    "message_delta",
    "message_end",
    "goal_saved",
    "plan_saved",
}

app = FastAPI(title="Year Coach display")
app.mount("/static", StaticFiles(directory=_STATIC_DIR), name="static")

_clients: set[WebSocket] = set()
_clients_lock = asyncio.Lock()


class Event(BaseModel):
    type: str = Field(..., description="Event name; see _ALLOWED_EVENT_TYPES")
    data: dict[str, Any] = Field(default_factory=dict)


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(_INDEX_HTML)


@app.post("/event")
async def post_event(event: Event) -> dict[str, bool]:
    if event.type not in _ALLOWED_EVENT_TYPES:
        return {"ok": False}
    payload = event.model_dump()
    async with _clients_lock:
        targets = list(_clients)
    dead: list[WebSocket] = []
    for ws in targets:
        try:
            await ws.send_json(payload)
        except Exception:
            dead.append(ws)
    if dead:
        async with _clients_lock:
            for ws in dead:
                _clients.discard(ws)
    return {"ok": True}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket) -> None:
    await ws.accept()
    async with _clients_lock:
        _clients.add(ws)
    try:
        while True:
            # We don't expect inbound messages; just keep the socket alive.
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        async with _clients_lock:
            _clients.discard(ws)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8080)
