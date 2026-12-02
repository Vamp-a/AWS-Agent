# Build your own Year Coach: a step-by-step guide

You'll build an AI agent that interviews you about your 2026: what you planned, what happened, how you'd honestly rate it, what you'd change, and your plan for 2027. It saves your answers with real tools and ends with a scorecard you can screenshot.

**Everything here is free.** No credit card, no AWS bill.

---

## Part A: For the organiser (before Saturday)

1. **Test the whole guide yourself** on a clean machine or fresh folder. If you can finish in 20 minutes, students can too.
2. **Everyone gets their own free key.** Don't share one key. Free tiers are rate-limited per key, and 30 people on one key will hit the limit within minutes.
3. **Have a fallback ready.** Free tiers and model names change, and class wifi can be slow. Ollama (step 5) works fully offline, but the model download is a few GB, so ask students to install it *before* the event.
4. **Tell students about privacy** (see the note at the bottom).
5. **Send a pre-class message:** "Install Python 3.11+ and VS Code, create your free Gemini key (step 3), and bring a laptop."
6. **Gemini's free tier is not guaranteed for every account.** Google sometimes restricts individual accounts/projects (403 "free tier not available"). Ask every student to also create a Groq key (step 4) so nobody is stuck.
7. **No free Claude API exists.** Claude is available through Amazon Bedrock, which can cost money. Use it only as a speaker demo (step 9) on a capped AWS account.

---

## Part B: Student steps

### Step 1: Check Python
Open a terminal and run `python --version` (or `python3 --version`). You need **3.11 or newer**. If not, install it from python.org.

### Step 2: Set up the project
```bash
cd year-review-coach
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```
The install takes a couple of minutes. A `(.venv)` at the start of your terminal line means it worked.

### Step 3: Get your free Gemini key (recommended)
1. Go to **https://aistudio.google.com/apikey** and sign in with any Google account.
2. Click **Create API key** and copy it.
3. In the project folder, copy the env file and open it:
   - Windows: `Copy-Item .env.example .env`
   - macOS / Linux: `cp .env.example .env`
4. Paste your key after `GOOGLE_API_KEY=`. Leave `MODEL_PROVIDER=gemini`.

Notes:
- The free tier has daily and per-minute limits that Google changes from time to time. If you hit a limit, wait a minute or switch to step 4 or 5.
- If you see a "model not found" error, check the current model names in AI Studio and set `GEMINI_TEXT_MODEL=` in `.env`.
- Never post your key in a group chat or commit `.env` to GitHub. The included `.gitignore` already excludes it.

### Step 4: Backup A, Groq (free key, very fast)
1. Go to **https://console.groq.com/keys**, sign up, and create a key.
2. In `.env`, set `GROQ_API_KEY=your-key` and `MODEL_PROVIDER=groq`.
3. The default model is `openai/gpt-oss-20b`. If you get a "model not found" error, preflight prints the models your key can use. Pick a chat model (not `whisper`, `orpheus`, `guard` or `safeguard`) and set `GROQ_MODEL=` in `.env`. `openai/gpt-oss-120b` is a bigger fallback.

### Step 5: Backup B, Ollama (free, offline, private)
1. Install Ollama from **https://ollama.com** (do this at home, not on class wifi).
2. Download a model: `ollama pull llama3.1`
3. In `.env`, set `MODEL_PROVIDER=ollama`. No key needed.
4. Smaller laptops can use a smaller model, e.g. `ollama pull llama3.2`, then set `OLLAMA_MODEL=llama3.2`. Local models are slower and sometimes weaker at calling tools, but they never run out of free quota.

### Step 6: What's a session ID, and is it free?
A **session ID is just a name you choose**, like `amahle` or `team-2`. The program uses it as a file name: your conversation goes into `./sessions/<name>/` and your scorecard data into `./reviews/<name>.json`, both on your own computer.

- It costs nothing, and there is no account or sign-up.
- Use your own name so classmates don't overwrite each other when sharing a folder.
- Re-using the same name next time **resumes your conversation**. Delete the folders (or pick a new name) to start fresh.
- Set it in `.env` as `SESSION_ID=yourname`, or leave it blank and the program will ask you.

### Step 7: Check everything, then run your agent
First run the pre-flight check. It tests your Python, packages, key and one live model call, and tells you exactly what to fix:
```bash
python scripts/preflight.py
```
When it ends with "Preflight passed", start the coach:
```bash
python chat_coach.py
```
The coach greets you and asks about your goals. Answer honestly. When you finish, type `quit` and your scorecard prints.

Check that everything works without a key: `python scripts/coach_smoke.py`

---

## Part C: The class exercises

**Exercise 1: Give your coach a personality** (`config.py`, `COACH_PROMPT`)
Change the tone (more direct? more playful?), the number of goals, or the closing summary. Re-run and see how the conversation changes. The prompt is the agent's brain, so this is the biggest lever you have.

**Exercise 2: Add a tool** (`reflection.py`)
Copy `save_next_year_plan` and make your own, such as `save_gratitude(person, reason)` or `save_biggest_win(win)`. Then:
1. Add it to the `tools=[...]` list in `chat_coach.py`.
2. Add one line to the prompt telling the coach when to call it.

A tool is a plain Python function with a docstring. The docstring is what the model reads to decide when to call it.

**Exercise 3: Swap the brain** (`chat_coach.py`, `build_model`)
Change `MODEL_PROVIDER` in `.env` from `gemini` to `groq` or `ollama` and run again. Same agent and tools, different model. This is the core idea behind the Strands SDK.

---

## Part D: Optional extras

### Step 8: Voice demo (speakers / advanced)
```bash
pip install -r requirements-voice.txt
python -m display.server     # terminal 1, then open http://localhost:8080
python voice_coach.py        # terminal 2
```
Use headphones to avoid echo. macOS may need `brew install portaudio`; Debian/Ubuntu needs `sudo apt install portaudio19-dev`. Live voice sessions are time-limited and use more of your free quota, so keep this as a demo.

### Step 9: Amazon Bedrock (the AWS route)
Set `MODEL_PROVIDER=bedrock` and optionally `BEDROCK_MODEL_ID`. This uses your AWS credentials and **can incur charges**. Only do it with an account that has a billing budget/alert and has enabled model access in Bedrock. Check current AWS Free Tier and credit offers before relying on them being free.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| 403 "free tier is not available for this project" | Google has restricted that account/project. It is not your code or a typo in the key. Don't enable billing. Try a key from a different personal Google account, or use Groq or Ollama (steps 4 and 5). |
| `GOOGLE_API_KEY is not set` | Check that `.env` exists (not just `.env.example`) and the key follows `=` with no spaces or quotes. |
| 429 / quota / rate limit | Wait a minute, or switch provider (steps 4 and 5). |
| Model not found / 404 | Model names change. Set `GEMINI_TEXT_MODEL` / `GROQ_MODEL` to a current one. |
| `ModuleNotFoundError` | Your virtual environment isn't active. Re-run the activate command in step 2. |
| Coach never saves goals | It only saves after you've given plan, outcome, rating and lesson. Check the prompt wasn't edited out of the TOOL RULES. |
| Voice install fails | Use the text version. It's the main build. |

---

## Privacy: please read

Your reflections are personal. With the free Gemini and Groq tiers, what you type is sent to those companies' servers, and a provider's free tier may use submitted content to improve its products. **Don't share anything you wouldn't want a third party to see** (full names of other people, health details, passwords). Ollama keeps everything on your own machine. The Year Coach is a reflection tool, not a therapist: if you're having a hard time, talk to someone you trust or your campus support services.
