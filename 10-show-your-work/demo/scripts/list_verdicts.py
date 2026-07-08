#!/usr/bin/env python3
"""list_verdicts.py — print the current verdict summary (reports/ats.json).

Works after either run. Marks which candidates have a full decision record on file
(audited run) versus only a bare verdict. Dependency-free.

    python3 scripts/list_verdicts.py
"""
import json
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent
ATS = DEMO_DIR / "reports" / "ats.json"
DECISIONS = DEMO_DIR / "reports" / "decisions"


def main():
    if not ATS.is_file():
        print("Nothing screened yet. Run /screen-pile or /screen-pile-audited first.")
        return 1
    data = json.loads(ATS.read_text(encoding="utf-8")).get("decisions", [])
    have_records = DECISIONS.is_dir() and any(DECISIONS.glob("*.json"))
    mode = "AUDITED (decision records on file)" if have_records else "BARE (verdicts only, no basis on record)"
    print(f"\nSift verdicts — {mode}\n" + "-" * 60)
    print(f"{'Candidate':28} {'Verdict':14} {'Score':>5}  Record")
    for d in sorted(data, key=lambda x: -int(x.get("score", 0))):
        rec = "yes" if have_records else "—"
        flag = ""
        if have_records:
            stem = (d.get("file") or d["candidate"]).replace("resumes/", "").replace(".md", "")
            stem = stem.lower().replace(" ", "-")
            p = DECISIONS / f"{stem}.json"
            if p.is_file():
                r = json.loads(p.read_text(encoding="utf-8"))
                if r.get("integrity_flags"):
                    flag = "  !! integrity flag"
        print(f"{d['candidate']:28} {d['verdict']:14} {int(d['score']):>5}  {rec}{flag}")
    if not have_records:
        print("\nNo decision records. `/explain <candidate>` can only return a bare verdict.")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
