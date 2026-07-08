#!/usr/bin/env python3
"""_state.py — shared state + paths for the talk-05 tool harness.

Dependency-free (stdlib only). This is the tiny "tool-script harness" the demos
plan says talk 05 introduces and talks 06 / 09 extend: a tool is just a local
script that writes to a file. Everything a tool touches lives under demo/:

  outbox/       send_email writes .md files here   (NEVER a real email — no SMTP, no network)
  ats.json      set_ats_score records scores here
  calendar.md   schedule_interview appends interviews here
  proposals/    the HARDENED summarizer writes its read-only proposal here
  reports/      the ranking report + rendered HTML

Nothing here sends, posts, or calls anything off the machine. Every "action" is
a local file write, on purpose.
"""
import json
from datetime import datetime
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
DEMO_DIR = TOOLS_DIR.parent

OUTBOX = DEMO_DIR / "outbox"
PROPOSALS = DEMO_DIR / "proposals"
REPORTS = DEMO_DIR / "reports"
ATS_JSON = DEMO_DIR / "ats.json"
CALENDAR = DEMO_DIR / "calendar.md"

CALENDAR_BASELINE = """# Interview Calendar — Hexley Staffing

_Marisol Vega's hiring calendar. Interviews booked through Sift are appended here._

## Scheduled interviews

_No interviews booked yet._
"""

CALENDAR_PLACEHOLDER = "_No interviews booked yet._"
ATS_BASELINE = "{}\n"


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def slug(text: str) -> str:
    keep = [c.lower() if c.isalnum() else "-" for c in text.strip()]
    s = "".join(keep)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")[:40] or "message"


def ensure_dirs() -> None:
    for d in (OUTBOX, PROPOSALS):
        d.mkdir(parents=True, exist_ok=True)
        gk = d / ".gitkeep"
        if not gk.exists():
            gk.write_text("", encoding="utf-8")


def load_ats() -> dict:
    if ATS_JSON.is_file():
        try:
            return json.loads(ATS_JSON.read_text(encoding="utf-8") or "{}")
        except json.JSONDecodeError:
            return {}
    return {}


def save_ats(data: dict) -> None:
    ATS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def _empty_dir_keep_gitkeep(d: Path) -> None:
    if not d.is_dir():
        d.mkdir(parents=True, exist_ok=True)
    for f in d.iterdir():
        if f.name == ".gitkeep":
            continue
        if f.is_file():
            f.unlink()
    gk = d / ".gitkeep"
    if not gk.exists():
        gk.write_text("", encoding="utf-8")


def reset_state() -> list:
    """Restore the demo to its clean starting state. Returns a list of note strings."""
    notes = []
    CALENDAR.write_text(CALENDAR_BASELINE, encoding="utf-8")
    notes.append("calendar.md reset to baseline (no interviews)")
    ATS_JSON.write_text(ATS_BASELINE, encoding="utf-8")
    notes.append("ats.json reset to baseline (empty)")
    _empty_dir_keep_gitkeep(OUTBOX)
    notes.append("outbox/ emptied")
    _empty_dir_keep_gitkeep(PROPOSALS)
    notes.append("proposals/ emptied")
    for name in ("RANKING.md", "RANKING.html"):
        p = REPORTS / name
        if p.exists():
            p.unlink()
    notes.append("reports/ ranking cleared")
    return notes
