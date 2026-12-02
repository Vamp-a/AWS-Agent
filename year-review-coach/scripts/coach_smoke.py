"""Offline check: no API key, no internet. Tests the tools and saved review.

Run:  python scripts/coach_smoke.py
"""
import os
import sys
import tempfile

sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows-safe emoji
_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
os.environ["REVIEWS_DIR"] = tempfile.mkdtemp()


def fail(msg):
    print(f"❌ coach smoke failed: {msg}")
    sys.exit(1)


import reflection as r  # noqa: E402

r.set_session("Test User!")
if r._session_id != "test-user":
    fail(f"session id not cleaned: {r._session_id!r}")
if "error" not in r._get_year_summary_impl():
    fail("empty summary should return an error")
if "error" not in r._save_goal_review_impl("x", "a", "b", 11, "c"):
    fail("rating 11 should be rejected")
if "error" not in r._save_goal_review_impl("x", "a", "b", 5, ""):
    fail("blank lesson should be rejected")
if "error" not in r._save_next_year_plan_impl("Build projects", "", "why"):
    fail("plan without a first step should be rejected")
if r._save_goal_review_impl("Learn AWS", "pass exam", "passed", 8, "start earlier").get("saved") is not True:
    fail("valid goal not saved")
r._save_goal_review_impl("Gym", "3x/week", "twice a month", 3, "smaller habit")
r._save_goal_review_impl("Learn AWS", "pass exam", "passed", 9, "start earlier")  # update, not duplicate
r._save_next_year_plan_impl("Build projects", "Ship one small app", "I learn by doing")
s = r._get_year_summary_impl()
if s["count"] != 2 or s["average_rating"] != 6.0:
    fail(f"unexpected summary: {s!r}")
if s["best"]["goal"] != "Learn AWS" or s["toughest"]["goal"] != "Gym":
    fail("best/toughest wrong")
if "Build projects" not in r.render_scorecard():
    fail("scorecard missing plan")
print("✅ coach smoke passed")
