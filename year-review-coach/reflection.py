"""Tools the coach can call. Pure Python, no network, so they can't fail on
class wifi.

Each student's review is saved to reviews/<session-id>.json. The plain
`_..._impl` functions hold the logic; the `@tool` wrappers just expose them
to the model (their docstrings are what the model reads).
"""

from __future__ import annotations

import json
import os
import re
from datetime import date

from strands import tool

from display.client import publish_event

_REVIEWS_DIR = os.getenv("REVIEWS_DIR", "reviews")
_session_id = "default"


def clean_session_id(raw: str) -> str:
    """Lowercase letters, digits, - and _ only. Safe to use as a filename."""
    cleaned = re.sub(r"[^a-z0-9_-]", "-", (raw or "").strip().lower()).strip("-")
    return cleaned or "default"


def set_session(session_id: str) -> str:
    global _session_id
    _session_id = clean_session_id(session_id)
    return _session_id


def _path() -> str:
    os.makedirs(_REVIEWS_DIR, exist_ok=True)
    return os.path.join(_REVIEWS_DIR, f"{_session_id}.json")


def _load() -> dict:
    try:
        with open(_path(), "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError):
        data = {}
    data.setdefault("goals", [])
    data.setdefault("plan", None)
    return data


def _save(data: dict) -> None:
    with open(_path(), "w", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, ensure_ascii=False)


def _save_goal_review_impl(
    goal: str, what_i_planned: str, what_happened: str, rating: int, lesson: str
) -> dict:
    try:
        rating_int = int(rating)
    except (TypeError, ValueError):
        return {"error": "rating must be a whole number from 1 to 10"}
    if not 1 <= rating_int <= 10:
        return {"error": "rating must be between 1 and 10"}
    if not goal or not goal.strip():
        return {"error": "goal is required"}
    missing = [
        name
        for name, value in (("what_happened", what_happened), ("lesson", lesson))
        if len((value or "").strip()) < 3
    ]
    if missing:
        return {
            "error": (
                f"Not saved. Missing from the student: {', '.join(missing)}. "
                "Do NOT guess or invent it. Ask the student ONE question for it, "
                "wait for their answer, then call this tool again."
            )
        }

    entry = {
        "goal": goal.strip(),
        "planned": (what_i_planned or "").strip() or goal.strip(),
        "happened": (what_happened or "").strip(),
        "rating": rating_int,
        "lesson": (lesson or "").strip(),
    }
    data = _load()
    key = entry["goal"].lower()
    # Re-saving the same goal updates it instead of duplicating it.
    data["goals"] = [g for g in data["goals"] if g["goal"].lower() != key] + [entry]
    _save(data)

    publish_event("goal_saved", {"goal": entry["goal"], "rating": rating_int})
    return {"saved": True, "goals_so_far": len(data["goals"])}


def _save_next_year_plan_impl(
    focus: str, first_step_30_days: str, why_it_matters: str
) -> dict:
    if not focus or not focus.strip():
        return {"error": "focus is required"}
    if len((first_step_30_days or "").strip()) < 3:
        return {
            "error": (
                "Not saved. The student has not chosen a first step for the next "
                "30 days. Ask them for one (you may offer options, but they must "
                "choose), then call this tool again."
            )
        }
    data = _load()
    data["plan"] = {
        "focus": focus.strip(),
        "first_step_30_days": (first_step_30_days or "").strip(),
        "why_it_matters": (why_it_matters or "").strip(),
    }
    _save(data)
    publish_event("plan_saved", {"focus": data["plan"]["focus"]})
    return {"saved": True}


def _get_year_summary_impl() -> dict:
    data = _load()
    goals = data["goals"]
    if not goals:
        return {
            "count": 0,
            "error": "No goals saved yet. Ask the student about their goals first.",
        }
    average = round(sum(g["rating"] for g in goals) / len(goals), 1)
    return {
        "count": len(goals),
        "average_rating": average,
        "best": max(goals, key=lambda g: g["rating"]),
        "toughest": min(goals, key=lambda g: g["rating"]),
        "goals": goals,
        "plan": data["plan"],
    }


def render_scorecard() -> str:
    """Plain-text scorecard for the terminal. Students can screenshot it."""
    data = _load()
    goals = data["goals"]
    if not goals:
        return "No goals saved yet."
    lines = ["", "=" * 52, f"  MY 2026 SCORECARD  ({date.today():%d %b %Y})", "=" * 52]
    for g in goals:
        bar = "#" * g["rating"] + "." * (10 - g["rating"])
        lines.append(f"  [{bar}] {g['rating']:>2}/10  {g['goal']}")
        if g["lesson"]:
            lines.append(f"      lesson: {g['lesson']}")
    average = sum(g["rating"] for g in goals) / len(goals)
    lines.append("-" * 52)
    lines.append(f"  Average: {average:.1f}/10 across {len(goals)} goals")
    plan = data["plan"]
    if plan:
        lines.append("")
        lines.append(f"  2027 focus:  {plan['focus']}")
        if plan["first_step_30_days"]:
            lines.append(f"  First 30 days: {plan['first_step_30_days']}")
    lines.append("=" * 52)
    return "\n".join(lines)


@tool
def save_goal_review(
    goal: str, what_i_planned: str, what_happened: str, rating: int, lesson: str
) -> dict:
    """Save the student's review of ONE goal from 2026.

    Call this once per goal, after you know what they planned, what actually
    happened, the rating THEY settled on, and the lesson they took away.

    Args:
        goal: Short name of the goal, e.g. "Get an AWS certification".
        what_i_planned: What the student intended to do.
        what_happened: What actually happened, in their words.
        rating: The student's own honest rating, a whole number from 1 to 10.
        lesson: The one thing they'd do differently or carry forward, and why.
    """
    return _save_goal_review_impl(goal, what_i_planned, what_happened, rating, lesson)


@tool
def save_next_year_plan(focus: str, first_step_30_days: str, why_it_matters: str) -> dict:
    """Save the student's 2027 plan once they have chosen ONE focus.

    Args:
        focus: The one thing they will focus on in 2027.
        first_step_30_days: A concrete action they can start in the next 30 days.
        why_it_matters: Why this matters to them, in their words.
    """
    return _save_next_year_plan_impl(focus, first_step_30_days, why_it_matters)


@tool
def get_year_summary() -> dict:
    """Get every saved goal review, the average rating, the best and toughest
    goals, and the 2027 plan. Call this FIRST when wrapping up the session,
    then base your closing summary only on what it returns."""
    return _get_year_summary_impl()
