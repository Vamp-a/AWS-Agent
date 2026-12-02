"""Year Coach, text version. This is the main build for the class.

Run:  python chat_coach.py
Type 'quit' (or 'goodbye') to finish and see your scorecard.
"""

from __future__ import annotations

import sys

from strands import Agent
from strands.session.file_session_manager import FileSessionManager

import config
from reflection import (
    clean_session_id,
    get_year_summary,
    render_scorecard,
    save_goal_review,
    save_next_year_plan,
    set_session,
)


def _groq_params() -> dict:
    params: dict = {"temperature": 0.7}
    if "gpt-oss" in config.GROQ_MODEL:
        # Reasoning models: keep their private "thinking" out of the chat.
        params["reasoning_effort"] = "low"
        params["extra_body"] = {"include_reasoning": False}
    return params


def ask(agent, text: str) -> None:
    """Call the agent, but don't let one bad model reply end the session."""
    try:
        agent(text)
    except Exception as exc:  # noqa: BLE001
        print(f"\n[The model had a hiccup ({type(exc).__name__}). Please answer again or rephrase.]")
        print(f"[Details: {str(exc)[:200]}]")


def build_model():
    """Pick the brain. Swapping providers is the only part that changes.

    >>> CLASS EXERCISE 3: set MODEL_PROVIDER in .env and re-run.
    """
    provider = config.MODEL_PROVIDER

    if provider == "gemini":
        if not config.GOOGLE_API_KEY:
            sys.exit("GOOGLE_API_KEY is not set. See GUIDE.md step 3.")
        from strands.models.gemini import GeminiModel

        return GeminiModel(
            client_args={"api_key": config.GOOGLE_API_KEY},
            model_id=config.GEMINI_TEXT_MODEL,
            params={"temperature": 0.7},
        )

    if provider == "groq":
        if not config.GROQ_API_KEY:
            sys.exit("GROQ_API_KEY is not set. See GUIDE.md step 4.")
        # Groq speaks the OpenAI protocol, so we reuse Strands' OpenAI model.
        from strands.models.openai import OpenAIModel

        return OpenAIModel(
            client_args={
                "api_key": config.GROQ_API_KEY,
                "base_url": "https://api.groq.com/openai/v1",
            },
            model_id=config.GROQ_MODEL,
            params=_groq_params(),
        )

    if provider == "ollama":
        # Runs on your own laptop: free, offline, private.
        from strands.models.ollama import OllamaModel

        return OllamaModel(host=config.OLLAMA_HOST, model_id=config.OLLAMA_MODEL)

    if provider == "bedrock":
        # Uses your AWS credentials. May cost money; see GUIDE.md step 9.
        from strands.models import BedrockModel

        if config.BEDROCK_MODEL_ID:
            return BedrockModel(model_id=config.BEDROCK_MODEL_ID)
        return BedrockModel()

    sys.exit(f"Unknown MODEL_PROVIDER '{provider}'. Use gemini, groq, ollama or bedrock.")


def pick_session() -> str:
    raw = config.SESSION_ID
    if not raw:
        raw = input("Pick a session name (your first name is fine): ")
    session_id = set_session(clean_session_id(raw))
    print(f"Session: {session_id}  (saved in ./sessions and ./reviews, nothing is uploaded)\n")
    return session_id


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows-safe emoji
    session_id = pick_session()
    agent = Agent(
        model=build_model(),
        system_prompt=config.SYSTEM_PROMPT,
        tools=[save_goal_review, save_next_year_plan, get_year_summary],
        session_manager=FileSessionManager(session_id=session_id, storage_dir="./sessions"),
    )

    print("Year Coach is ready. Type 'quit' when you're done.\n")
    ask(agent, "Hi! I'm ready to review my 2026.")
    print()

    while True:
        try:
            user = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user:
            continue
        if user.lower() in {"quit", "exit", "bye", "goodbye"}:
            break
        print("\nCoach: ", end="")
        ask(agent, user)
        print()

    print(render_scorecard())
    print("\nGood luck in 2027!")


if __name__ == "__main__":
    main()
