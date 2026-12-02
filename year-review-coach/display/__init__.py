"""Optional in-browser Pokédex display for the voice-RAG demo.

The display server (`display.server`) is a separate process from the voice
agent. The agent fires non-blocking HTTP POSTs to the server after each
successful PokéAPI lookup; the server broadcasts those events over a
WebSocket to the browser so the audience sees the Pokémon on screen while
you talk about it.

Running the display is optional. If the server isn't up, the agent's POSTs
fail silently and the demo still works.
"""
