"""Fire-and-forget publisher for the companion display server.

Importers use `publish_event(type, data)` to notify the browser-side display
of agent activity (tool lookups, state transitions). The display server is
optional: if it isn't running, each POST fails silently on a daemon thread
so the voice agent is never blocked. Matters on Windows loopback, which
doesn't fast-fail on a closed port the way Linux/macOS does.
"""

from __future__ import annotations

import threading
from typing import Any

import requests

DISPLAY_URL = "http://127.0.0.1:8080/event"
DISPLAY_TIMEOUT_S = 0.5


def publish_event(event_type: str, data: dict[str, Any]) -> None:
    """POST an event to the display server in a background daemon thread.

    Returns immediately. Swallows every exception so the agent runs normally
    when the display server isn't up.
    """

    def _post() -> None:
        try:
            requests.post(
                DISPLAY_URL,
                json={"type": event_type, "data": data},
                timeout=DISPLAY_TIMEOUT_S,
            )
        except Exception:
            pass

    threading.Thread(target=_post, daemon=True).start()
