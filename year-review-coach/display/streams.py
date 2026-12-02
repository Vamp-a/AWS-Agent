"""OutputStream implementations that forward BidiAgent output events to the
companion display server for rendering as chat messages.

An OutputStream is called with every event the agent emits. Plug one in
alongside `AudioIO.output()` when calling `agent.run(outputs=[...])` and the
display will receive the same dialogue the terminal console renders.
"""

from __future__ import annotations

from strands.bidi import BidiAgent
from strands.bidi.types.events import (
    BidiOutputEvent,
    BidiTranscriptDeltaEvent,
    BidiTranscriptStopEvent,
)

from display.client import publish_event


class DisplayTranscriptStream:
    """OutputStream that forwards streaming speech transcripts to the display.

    Reacts to two event types from the agent's transcript stream:

    * ``BidiTranscriptDeltaEvent`` — incremental text while the user or
      assistant is still speaking. Published as ``message_delta`` so the
      browser can grow the bubble word-by-word in sync with the audio.
    * ``BidiTranscriptStopEvent`` — the utterance is complete. Published as
      ``message_end`` so the browser can finalize the bubble (housekeeping
      for the active-bubble map).

    All other events (audio, tool use, lifecycle) are dropped — the hook in
    ``display.hooks`` already covers state transitions and tool calls.
    """

    async def start(self, _agent: BidiAgent) -> None:  # noqa: D401 - protocol method
        """Required by the OutputStream protocol; no setup needed."""
        return

    async def stop(self) -> None:  # noqa: D401 - protocol method
        """Required by the OutputStream protocol; no teardown needed."""
        return

    async def __call__(self, event: BidiOutputEvent) -> None:
        if isinstance(event, BidiTranscriptDeltaEvent):
            delta = event.delta or ""
            if not delta:
                return
            publish_event(
                "message_delta",
                {
                    "role": event.role,
                    "content_id": event.content_id,
                    "delta": delta,
                },
            )
        elif isinstance(event, BidiTranscriptStopEvent):
            publish_event("message_end", {"content_id": event.content_id})
