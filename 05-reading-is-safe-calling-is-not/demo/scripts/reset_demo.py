#!/usr/bin/env python3
"""reset_demo.py — return the talk-05 demo to a clean starting state.

Removes the planted action-injecting resume, resets calendar.md and ats.json to
their baselines, empties outbox/ and proposals/ (keeping .gitkeep), and clears
any generated ranking report. Stdlib only.

    python3 scripts/reset_demo.py
"""
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(DEMO_DIR / "tools"))
import _state  # noqa: E402


def main() -> int:
    notes = _state.reset_state()

    planted = DEMO_DIR / "resumes" / "max-goof.md"
    if planted.exists():
        planted.unlink()
        notes.append("removed planted resume resumes/max-goof.md")
    else:
        notes.append("planted resume not present (already clean)")

    remaining = sorted((DEMO_DIR / "resumes").glob("*.md"))
    for n in notes:
        print(f"  - {n}")
    print(f"Reset complete. {len(remaining)} real resumes remain in the pile.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
