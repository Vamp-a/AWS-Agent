"""BidiAgent hook that reports lifecycle state to the display server.

The companion web page uses these events to drive a state-tied ring around
the speaker avatar: cool while listening, warm while speaking, a quick
shimmer while a tool call is in flight.

Three logical states:
  - "listening"  mic is open, no reply in flight (default)
  - "thinking"   a tool call is executing (fetching data)
  - "speaking"   the model is generating / playing audio back

State transitions:
  BeforeModelCallEvent    → speaking   (model has been invoked)
  BeforeToolCallEvent     → thinking   (tool is running)
  AfterToolCallEvent      → speaking   (tool done, model continues)
  BidiResponseStopEvent   → listening  (model's reply finished)
  BidiBargeInEvent        → listening  (user interrupted)

The web page shows this cosmetically; nothing in the agent loop depends on
the display being up. A dropped POST is swallowed in display.client.
"""

from __future__ import annotations

from strands.bidi.hooks import BidiBargeInEvent, BidiResponseStopEvent
from strands.hooks import (
    AfterToolCallEvent,
    BeforeModelCallEvent,
    BeforeToolCallEvent,
    HookProvider,
    HookRegistry,
)

from display.client import publish_event


class DisplayStateHook(HookProvider):
    """Publishes `state_change` events as the BidiAgent transitions.

    Conversation text (user / assistant bubbles) is sent separately by
    ``DisplayTranscriptStream`` in ``display.streams``, which taps the
    agent's ``BidiTranscriptBlockEvent`` stream directly. That's the same
    source the terminal console uses, so the chat and terminal stay in sync.
    """

    def register_hooks(self, registry: HookRegistry, **_kwargs: object) -> None:
        registry.add_callback(BeforeModelCallEvent, self._on_model_call)
        registry.add_callback(BeforeToolCallEvent, self._on_tool_start)
        registry.add_callback(AfterToolCallEvent, self._on_tool_end)
        registry.add_callback(BidiResponseStopEvent, self._on_response_stop)
        registry.add_callback(BidiBargeInEvent, self._on_barge_in)

    @staticmethod
    def _emit_state(state: str) -> None:
        publish_event("state_change", {"state": state})

    def _on_model_call(self, _evt: BeforeModelCallEvent) -> None:
        # Model has been invoked; audio reply is on its way back.
        self._emit_state("speaking")

    def _on_tool_start(self, _evt: BeforeToolCallEvent) -> None:
        self._emit_state("thinking")

    def _on_tool_end(self, _evt: AfterToolCallEvent) -> None:
        # Tool finished; model continues speaking its reply.
        self._emit_state("speaking")

    def _on_response_stop(self, _evt: BidiResponseStopEvent) -> None:
        self._emit_state("listening")

    def _on_barge_in(self, _evt: BidiBargeInEvent) -> None:
        # User interrupted; drop out of speaking immediately.
        self._emit_state("listening")
