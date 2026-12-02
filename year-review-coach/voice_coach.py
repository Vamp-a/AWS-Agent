"""Year Coach, voice version (Strands BidiAgent + Gemini Live).

Optional demo for the speakers. Needs a mic, speakers (headphones help) and
`pip install -r requirements-voice.txt`.

Run the display in another terminal if you want the live chat page:
    python -m display.server      # then open http://localhost:8080
    python voice_coach.py
"""

from __future__ import annotations

import asyncio
import logging
import sys
import threading

from strands import ToolContext, tool
from strands.bidi import BidiAgent
from strands.bidi.io import AudioIO
from strands.bidi.models import GoogleGeminiLiveModel
from strands.session import SnapshotSessionManager
from strands.storage import LocalFileStorage

import config
from display.hooks import DisplayStateHook
from display.streams import DisplayTranscriptStream
from reflection import (
    clean_session_id,
    get_year_summary,
    render_scorecard,
    save_goal_review,
    save_next_year_plan,
    set_session,
)


@tool(context=True)
def end_conversation(tool_context: ToolContext[BidiAgent]) -> str:
    """End the conversation when the user says goodbye or asks to stop."""
    # Delay the cancel so the model can speak its farewell first.
    threading.Timer(4.0, tool_context.agent.cancel).start()
    return "Say a warm, brief goodbye (one short sentence), then the conversation will end."


async def main() -> None:
    if not config.GOOGLE_API_KEY:
        sys.exit("GOOGLE_API_KEY is not set. See GUIDE.md step 3.")

    session_id = set_session(clean_session_id(config.SESSION_ID or "voice-demo"))

    model = GoogleGeminiLiveModel(
        model_id=config.GEMINI_MODEL,
        voice=config.GEMINI_VOICE,
        connection={"restart_after_s": 540, "auto_restart": True},
    )
    agent = BidiAgent(
        model=model,
        tools=[save_goal_review, save_next_year_plan, get_year_summary, end_conversation],
        system_prompt=config.VOICE_SYSTEM_PROMPT,
        session_manager=SnapshotSessionManager(
            session_id=session_id, storage=LocalFileStorage("./sessions")
        ),
        hooks=[DisplayStateHook()],
    )
    audio_io = AudioIO(audio_processor=True)  # echo cancellation

    print(f"🎙️  Year Coach is listening (session: {session_id}). Say 'goodbye' to finish.")
    await agent.run(
        inputs=[audio_io.input()],
        outputs=[audio_io.output(), DisplayTranscriptStream()],
    )
    print(render_scorecard())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Conversation ended.")
        print(render_scorecard())
