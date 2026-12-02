"""Pre-flight check: run this BEFORE the class (and ask students to run it first).

    python scripts/preflight.py

It checks Python, installed packages, your .env, and makes ONE tiny live call
to your chosen model. Each step prints ✅ or ❌ with a hint on how to fix it.
"""

import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows-safe emoji
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
os.chdir(_ROOT)


def ok(msg):
    print(f"✅ {msg}")


def bad(msg, hint):
    print(f"❌ {msg}\n   → {hint}")
    sys.exit(1)


# 1. Python version
if sys.version_info < (3, 11):
    bad(f"Python {sys.version_info.major}.{sys.version_info.minor} is too old",
        "Install Python 3.11 or newer from python.org, then recreate the .venv.")
ok(f"Python {sys.version_info.major}.{sys.version_info.minor}")

# 2. Packages
for module, pip_name in [("strands", "strands-agents"), ("dotenv", "python-dotenv"),
                         ("requests", "requests"), ("fastapi", "fastapi")]:
    try:
        __import__(module)
    except ImportError:
        bad(f"Missing package: {pip_name}",
            "Activate your .venv, then run: pip install -r requirements.txt")
ok("Packages installed")

# 3. .env and key
import config  # noqa: E402

if not os.path.exists(".env"):
    bad(".env file not found",
        "Copy .env.example to .env (see GUIDE.md step 3) and paste your key.")
provider = config.MODEL_PROVIDER
needs = {"gemini": config.GOOGLE_API_KEY, "groq": config.GROQ_API_KEY}
if provider in needs and not needs[provider]:
    bad(f"No API key for provider '{provider}'",
        "Open .env and paste the key right after the = sign (no quotes, no spaces).")
ok(f"Provider: {provider}")

# 4. Build the model (this is where wrong import names would show up)
try:
    from chat_coach import build_model
    model = build_model()
except SystemExit as exc:
    bad(str(exc), "See GUIDE.md.")
except Exception as exc:
    bad(f"Could not create the model: {exc!r}",
        "Likely a Strands version/import difference. Run: pip install -U strands-agents")
ok("Model object created")

# 5. Tools work offline
import subprocess  # noqa: E402

result = subprocess.run(
    [sys.executable, "scripts/coach_smoke.py"],
    capture_output=True, text=True, encoding="utf-8", errors="replace",
    env={**os.environ, "PYTHONIOENCODING": "utf-8"},
)
if result.returncode != 0:
    bad("Tool smoke test failed", result.stdout + result.stderr)
ok("Tools pass the offline test")

# 6. One live call, no tools, no saved session
try:
    from strands import Agent

    agent = Agent(model=model, callback_handler=None)
    reply = str(agent("Reply with exactly one word: ready"))
except Exception as exc:
    text = repr(exc)
    hint = "Check the key is correct and has not hit its free limit."
    if "404" in text or "not found" in text.lower():
        hint = "Model name not found. Set GEMINI_TEXT_MODEL / GROQ_MODEL in .env to a current model."
    elif "429" in text or "quota" in text.lower():
        hint = "Rate/quota limit. Wait a minute, or switch provider (GUIDE.md steps 4-5)."
    elif "401" in text or "403" in text or "api key" in text.lower():
        hint = "The key was rejected. Re-copy it from the provider's page."
    bad(f"Live model call failed: {text[:300]}", hint)
ok(f"Live call worked. Model said: {reply.strip()[:60]!r}")

print("\n🎉 Preflight passed. Now run:  python chat_coach.py")
