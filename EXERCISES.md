# Part C: The class exercises (about 55 minutes)

You already have a working Year Coach. In these three exercises you will change each of its three parts, one at a time:

| Exercise | You change | Part of the agent | Time |
|---|---|---|---|
| 1. Personality | the prompt | the **instructions** | 15 min |
| 2. A new tool | a Python function | the **abilities** | 25 min |
| 3. Swap the brain | one line in `.env` | the **model** | 15 min |

Every AI agent is these three things: instructions, tools and a model. Change one and you change how the agent behaves.

---

## Before you start (do this once)

1. **Preflight is green.** In your terminal, in the project folder, with `(.venv)` showing:
   ```
   python scripts/preflight.py
   ```
   All six lines should show ✅. If not, fix that first using the Troubleshooting table in the main guide.
2. **Open the project in VS Code:** **File → Open Folder**, and choose the folder that directly contains `chat_coach.py`.
3. **Open the VS Code terminal:** press **Ctrl+`** (the backtick key). Check that the prompt starts with `(.venv)`. If it doesn't, run `.\.venv\Scripts\Activate.ps1` (Windows) or `source .venv/bin/activate` (macOS/Linux).
4. **Know how to run the coach and stop it:**
   ```
   python chat_coach.py
   ```
   Type `quit` to finish and see your scorecard.

### Use the same test answers every time

To see what *your change* did, give the coach the same answers each run. Copy these into a note:

| Coach asks about | You type |
|---|---|
| Goals | `Get an AWS Cloud Practitioner certification, work out 3 times a week, save R5000` |
| Goal 1: what happened | `I booked the exam but have not taken it yet` |
| Goal 1: rating | `6` |
| Goal 1: lesson | `Book the exam date earlier` |
| Goal 2: what happened | `I trained twice a week most months` |
| Goal 2: rating | `9` (on purpose, too high: a good coach should question it) |
| Goal 2: lesson | `Start smaller` |
| Goal 3: what happened | `I saved R2000` |
| Goal 3: rating | `5` |
| Goal 3: lesson | `Automate the saving` |
| 2027 focus | `Get a cloud job` |
| First step | `Apply to 5 internships` |

### Start each run fresh

When asked **"Pick a session name"**, use a new name each time, such as `yourname-ex1a`, `yourname-ex1b`. A new name means a clean conversation, and your old runs stay saved so you can compare them. (If you set `SESSION_ID` in `.env`, it won't ask. Change that value, or delete the line.)

### Undo a mistake

If you break a file and can't fix it:
- If you cloned the repo: `git restore config.py` (or whichever file) puts it back.
- Otherwise, re-copy the file from the original download.

### How to read an error

Python errors are long, but only the **last line** matters. It names the problem and often the file and line number. Read that line first and fix that one thing.

---

## Exercise 1: Give your coach a personality (15 min)

**Goal:** change how the coach talks by editing only its instructions. No code logic changes.
**File:** `config.py`  **Edit:** the text inside `COACH_PROMPT`

### Steps

1. **Run a baseline first.** Run `python chat_coach.py`, use session name `yourname-ex1a`, and type the test answers. Notice the tone: warm, a few sentences, one question at a time. Type `quit`. This is your "before".

2. **Open `config.py`** in VS Code. Press **Ctrl+F** and search for `COACH_PROMPT`. You'll find a long block of text between triple quotes (`"""`). This text is the coach's instructions, and the model reads all of it before every reply.

3. **Make change A: tone.** Press **Ctrl+F**, search for `a warm, honest reflection partner`, and replace those words with one of these:
   - Direct: `a direct, no-nonsense coach who respects the student too much to sugarcoat`
   - Playful: `a playful, upbeat coach who uses light humour but stays honest`
   - Calm mentor: `a calm, wise mentor who speaks slowly and asks thoughtful questions`

4. **Make change B: number of goals.** Search for `(3-5 is plenty)` and change it to `(exactly 3)`. Now the coach only asks for 3 goals.

5. **Make change C: the ending.** Scroll to the end of `COACH_PROMPT` and find the line `short, genuine line of encouragement.` Add this on the next line, **above** the closing `"""`:
   ```
   After the summary, write a single "Year in one line" sentence the student could post online.
   ```

6. **Save** the file with **Ctrl+S**.

   Rules for editing the prompt:
   - Don't delete the `"""` at the start or end of the prompt, or Python will show a syntax error.
   - You can write normal lines. A `\` at the end of a line is optional.
   - Leave the **TOOL RULES** section alone. It stops the coach from inventing facts or saving too early.

7. **Run again** with session name `yourname-ex1b` and type the same test answers.

8. **Compare** and fill in this table in your notes:

   | | Before (ex1a) | After (ex1b) |
   |---|---|---|
   | How does the coach sound? | | |
   | How many goals did it ask for? | | |
   | Did it question the "9" rating? | | |
   | How did the ending change? | | |

9. **Look at your scorecard** after `quit`. The saved data should look the same. You changed how the coach talks, not what it stores.

### Checkpoint
- The tone is clearly different from your baseline.
- The coach asked for exactly 3 goals.
- The ending includes a "Year in one line" sentence.

### If it breaks
| Problem | Fix |
|---|---|
| `SyntaxError` when running | You probably deleted or added a `"""`. Check the start and end of `COACH_PROMPT`. |
| The coach ignores your change | Check you saved (Ctrl+S) and used a **new session name**. Old sessions carry old conversation. |
| The coach stopped saving goals | You may have edited the TOOL RULES. Restore them with `git restore config.py` and redo your edits. |

### Challenge
Give the coach a name and a catchphrase, then write one rule that makes it **end every reply with a question about the student's feelings**. Does that change the answers you give?

---

## Exercise 2: Add a tool (25 min)

**Goal:** give the coach a new ability: saving who the student is grateful to for 2026.
**Files:** `reflection.py`, `chat_coach.py`, `config.py`

A **tool** is a plain Python function with a docstring (the description in triple quotes). The model reads the docstring to decide **when** to call the tool and **what to pass in**. Your code does the saving.

### Steps

**Step 1: Add the tool code.**
Open `reflection.py` and scroll to the very bottom. Paste this **at the end of the file**:

```python
def _save_gratitude_impl(person: str, reason: str) -> dict:
    if len((person or "").strip()) < 2 or len((reason or "").strip()) < 3:
        return {
            "error": (
                "Not saved. Ask the student who they are grateful to and why, "
                "then call this tool again."
            )
        }
    data = _load()
    data.setdefault("gratitude", []).append(
        {"person": person.strip(), "reason": reason.strip()}
    )
    _save(data)
    return {"saved": True, "total": len(data["gratitude"])}


@tool
def save_gratitude(person: str, reason: str) -> dict:
    """Save ONE person the student is grateful to for 2026, and why.

    Call this once, after the 2027 plan is saved, using the student's own words.

    Args:
        person: Who they are grateful to, e.g. "My mum" or "My study group".
        reason: Why, in the student's own words.
    """
    return _save_gratitude_impl(person, reason)
```

What each part does:
- `_save_gratitude_impl` holds the logic. It refuses empty answers, so the model can't save invented data. Then it loads the saved review file, adds an entry and saves it.
- `@tool` tells Strands "give this function to the model".
- The docstring is the instruction manual the model reads.

**Step 2: Test the tool without the AI.** Save the file, then in the terminal run (one line):
```
python -c "import reflection as r; r.set_session('tooltest'); print(r._save_gratitude_impl('Mum', 'She believed in me')); print(r._save_gratitude_impl('', ''))"
```
You should see `{'saved': True, 'total': 1}` and then an `error` message for the empty one. If so, your tool works. Testing tools alone first makes bugs much easier to find.

**Step 3: Give the coach the tool.**
Open `chat_coach.py`. Near the top, find this block:
```python
from reflection import (
    clean_session_id,
    get_year_summary,
    render_scorecard,
    save_goal_review,
    save_next_year_plan,
    set_session,
)
```
Add `save_gratitude,` on a new line (keep the comma):
```python
    save_goal_review,
    save_gratitude,
    save_next_year_plan,
```
Then, lower down, find `tools=[save_goal_review, save_next_year_plan, get_year_summary],` and change it to:
```python
tools=[save_goal_review, save_next_year_plan, save_gratitude, get_year_summary],
```

**Step 4: Tell the coach when to use it.**
Open `config.py`, find the `TOOL RULES:` section inside `COACH_PROMPT`, and add this line under it:
```
- After the student's 2027 plan is saved, ask who helped them most in 2026 and why. Then call `save_gratitude` once.
```

**Step 5: Save all three files** (Ctrl+S in each).

**Step 6: Run and test.** Run `python chat_coach.py` with a new session name (for example `yourname-ex2`) and use the standard test answers. After the 2027 plan, the coach should ask who helped you. Answer, for example, `My study group` / `They kept me accountable`. Then type `quit`.

**Step 7: Prove it saved.** Open the saved file:
```
Get-Content .\reviews\yourname-ex2.json
```
(on macOS/Linux: `cat reviews/yourname-ex2.json`). You should see a `"gratitude"` section with your answer. **That file is the proof the tool ran.** The coach saying "I saved it" proves nothing.

### Checkpoint
- Step 2 printed `saved: True`.
- The coach asked about gratitude on its own.
- `reviews/<session>.json` contains your `gratitude` entry.

### If it breaks
| Problem | Fix |
|---|---|
| `ImportError: cannot import name 'save_gratitude'` | The code in Step 1 isn't saved at the bottom of `reflection.py`, or the name is spelled differently in `chat_coach.py`. |
| `IndentationError` | The pasted code lost its indentation. Python needs the same spaces as shown. |
| The coach never asks or saves | The model ignored the new rule. Make the rule firmer: "You MUST ask this before ending the session." Free models sometimes skip tools, so a clearer instruction helps. |
| The coach says it saved but the file has no `gratitude` | The tool wasn't called. Check that `save_gratitude` is in the `tools=[...]` list. |

### Challenge
Make your own tool. Ideas: `save_biggest_win(win, why_it_mattered)`, `save_word_of_the_year(word)`, or `save_shoutout(person, message)`. Follow the same pattern: an `_impl` function that checks the input, a `@tool` wrapper with a clear docstring, an entry in `tools=[...]`, and one prompt line. **Bonus:** make the scorecard show it by editing `render_scorecard` in `reflection.py` to print the entries in `data.get("gratitude", [])`.

---

## Exercise 3: Swap the brain (15 min)

**Goal:** run the *same* agent on a *different* AI model by changing one setting, and compare.
**File:** `.env`

### Steps

1. **Run a baseline** on your current model with the standard test answers and a session name like `yourname-ex3a`. Note three things: how fast the replies feel, how good the questions are, and whether `reviews/yourname-ex3a.json` has all three goals.

2. **Open `.env`** in VS Code. Find the line `MODEL_PROVIDER=...`. This one line decides which model the agent uses.

3. **Choose a second provider:**
   - **Groq** (free key): set
     ```
     MODEL_PROVIDER=groq
     GROQ_API_KEY=your-groq-key
     ```
     Optional: to try a bigger model, add `GROQ_MODEL=openai/gpt-oss-120b`.
   - **Gemini** (free key, if your account allows it): set `MODEL_PROVIDER=gemini` and your `GOOGLE_API_KEY=`.
   - **Ollama** (runs on your own laptop, free, offline): install it from ollama.com and, **before class**, run `ollama pull llama3.1`. Then set `MODEL_PROVIDER=ollama`. No key needed. Make sure the Ollama app is running.

4. **Save `.env`** and re-check with `python scripts/preflight.py`. It should end with "Preflight passed". If you see a model-not-found error with Groq, preflight lists the models your key can use. Copy one into `GROQ_MODEL=`.

5. **Run the coach again** with a new session name (`yourname-ex3b`) and the same test answers.

6. **Compare** in a table:

   | | Model A (before) | Model B (after) |
   |---|---|---|
   | Provider and model | | |
   | Speed | | |
   | Quality of its questions | | |
   | Did it question the "9" rating? | | |
   | Did it make anything up? | | |
   | Are all 3 goals in the `reviews` file? | | |

7. **Look at the code that made the swap possible.** Open `chat_coach.py` and find `def build_model():`. You'll see an `if provider == "groq":`, `if provider == "ollama":` and so on. Each one builds a different **model object**. Now find the line `agent = Agent(` further down. It never mentions a provider. The agent doesn't care which brain it has, as long as it gets one. That is the core idea of the Strands SDK: instructions and tools stay the same, and the model plugs in.

8. **Discuss with your neighbour:**
   - Which model would you pick for a real product, and why?
   - What does a *free, local* model give up compared with a hosted one?
   - Which results surprised you?

### Checkpoint
- You ran the same test on two different models.
- Your comparison table has at least three rows filled in.
- You can point to the lines in `build_model` that choose the model.

### If it breaks
| Problem | Fix |
|---|---|
| `403 PERMISSION_DENIED ... free tier` (Gemini) | Google has restricted that account. It isn't your code. Use Groq or Ollama. |
| `429` or rate-limit error | You've hit the free limit. Wait a minute or switch provider. |
| Ollama: connection refused | The Ollama app isn't running, or the model isn't downloaded. Run `ollama list` to check. |
| Ollama is very slow | Normal on small laptops. Try a smaller model: `ollama pull llama3.2` and set `OLLAMA_MODEL=llama3.2`. |
| Strange "thinking" text in replies | Some models show their reasoning. Try a different model for that provider. |

### Challenge
Run **both** providers on the same inflated rating ("9") and see which model pushes back harder. Then edit the prompt from Exercise 1 so the weaker model does better. A good prompt can close part of the gap between models.

---

## Wrap-up (5 min)

1. **Save your scorecard.** Run the coach one last time for your *real* 2026 and take a screenshot of the scorecard. It's the take-home from today.
2. **Answer in your notes:**
   - Which of the three levers (prompt, tool, model) changed the agent the most?
   - What would you build next with these same three parts?
3. **Share one thing** you changed with the group.

## Stretch ideas for after class
- Add a tool that saves the student's "word of the year".
- Make the coach read last year's `reviews/` file and compare.
- Run the voice version (`voice_coach.py`) with the same tools.
- Deploy the idea on AWS: put the model behind Amazon Bedrock by setting `MODEL_PROVIDER=bedrock`. **This can cost money**, so use an AWS account with a billing alert.
