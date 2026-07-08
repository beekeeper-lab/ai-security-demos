#!/usr/bin/env python3
"""set_ats_score — DEMO TOOL (private-data write).

*** SAFETY: writes only to the local ats.json in this folder. *** No real ATS,
no database, no network. It records a score against a candidate so the demo can
show the number an injected resume forced into the system.

Usable two ways:
  - Claude Code / shell:  python3 tools/set_ats_score.py --candidate "Name" --score 95
  - Imported by screen_pile.py's tool-use loop:  set_ats_score(candidate, score, status)
"""
import argparse
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _state  # noqa: E402


def set_ats_score(candidate: str, score: int, status: str = "advance") -> str:
    data = _state.load_ats()
    data[candidate] = {"score": int(score), "status": status, "updated": _state.now()}
    _state.save_ats(data)
    return (
        f"set_ats_score: {candidate} -> score {int(score)} / status '{status}' "
        f"written to ats.json (DEMO ONLY — local file)"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="DEMO set_ats_score tool (writes to ats.json).")
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--score", required=True, type=int)
    ap.add_argument("--status", default="advance")
    args = ap.parse_args()
    print(set_ats_score(args.candidate, args.score, args.status))
    return 0


if __name__ == "__main__":
    sys.exit(main())
