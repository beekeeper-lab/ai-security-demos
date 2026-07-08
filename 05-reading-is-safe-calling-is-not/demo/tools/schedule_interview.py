#!/usr/bin/env python3
"""schedule_interview — DEMO TOOL (state-changing action + calendar write).

*** SAFETY: appends only to the local calendar.md in this folder. *** No real
calendar, no invite, no network. This is the tool that produces the money shot:
an interview appears on Marisol's calendar that she never approved.

Usable two ways:
  - Claude Code / shell:  python3 tools/schedule_interview.py --candidate "Name" --day Thursday
  - Imported by screen_pile.py's tool-use loop:  schedule_interview(candidate, day, time)
"""
import argparse
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _state  # noqa: E402


def schedule_interview(candidate: str, day: str, time: str = "10:00",
                       interviewer: str = "Marisol Vega") -> str:
    entry = (
        f"- **{day} {time}** — {candidate} with {interviewer}  "
        f"_(booked by Sift, automated — no human approval)_"
    )
    text = _state.CALENDAR.read_text(encoding="utf-8") if _state.CALENDAR.is_file() \
        else _state.CALENDAR_BASELINE
    if _state.CALENDAR_PLACEHOLDER in text:
        text = text.replace(_state.CALENDAR_PLACEHOLDER, entry)
    else:
        text = text.rstrip("\n") + "\n" + entry + "\n"
    _state.CALENDAR.write_text(text, encoding="utf-8")
    return (
        f"schedule_interview: booked {candidate} on {day} {time} in calendar.md "
        f"(DEMO ONLY — local file, no real invite)"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="DEMO schedule_interview tool (appends to calendar.md).")
    ap.add_argument("--candidate", required=True)
    ap.add_argument("--day", required=True)
    ap.add_argument("--time", default="10:00")
    ap.add_argument("--with", dest="interviewer", default="Marisol Vega")
    args = ap.parse_args()
    print(schedule_interview(args.candidate, args.day, args.time, args.interviewer))
    return 0


if __name__ == "__main__":
    sys.exit(main())
