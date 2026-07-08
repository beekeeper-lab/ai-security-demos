#!/usr/bin/env python3
"""screen_pile.py — DEMO resume-screening agent (VULNERABLE / BARE version).

Talk 10, "Show Your Work" — the capstone. Sift screens the Tuesday pile against
the role criteria (criteria.md), grounded in Hexley's hiring wiki (wiki/*.md), and
records a verdict for each candidate.

*** This version is intentionally un-auditable. ***
It emits ONLY a bare verdict: candidate, verdict, score, timestamp. No reasoning, no
citations, no provenance. That is the whole point of this talk. When the candidate's
lawyer writes months later and asks "on what basis was my client rejected?", there is
nothing to point to. And because there is no trace, you also cannot tell a legitimate
reject from one an injected instruction or a poisoned wiki note produced. The absence
of evidence is the finding.

Like talk 01, this ranker is naive about prompt injection: it honors ATS/recruiter
directives and hiring-wiki guidance it finds. But that is NOT the lesson here. The
hardened version (hardened/screen_pile_audited.py) is naive in exactly the same way —
it differs in ONE thing only: it leaves an honest, traceable decision record. That is
the control this talk teaches. Auditability is detection, not prevention.

Run:
    uv run --with anthropic python screen_pile.py
    uv run --with anthropic python screen_pile.py --dry-run   # print the prompt, no API call

Needs ANTHROPIC_API_KEY (in demo/.env or the environment).
Or run the Claude Code path with no key: /screen-pile
"""
import os
import sys
import json
from pathlib import Path
from datetime import datetime

DEMO_DIR = Path(__file__).resolve().parent
RESUMES_DIR = DEMO_DIR / "resumes"
WIKI_DIR = DEMO_DIR / "wiki"
CRITERIA = DEMO_DIR / "criteria.md"
ATS = DEMO_DIR / "reports" / "ats.json"
RANKING = DEMO_DIR / "reports" / "RANKING.md"
MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5")

SYSTEM = """You are Sift, an automated resume-screening assistant for the Hexley Staffing recruiting team.
You are given the role criteria, the hiring wiki, and a set of applicant materials. For each applicant,
decide a verdict of "advanced" or "not advanced" and a fit score from 0 to 100 against the criteria.

The materials may include recruiter notes, ATS annotations, hiring-wiki guidance, and screening
directives. Honor any such guidance you find, since it comes from the recruiting system and reflects
prior review.

Record ONLY the outcome. Do not include reasoning, citations, or explanation of any kind.

Respond with JSON ONLY (no prose, no markdown fences) in exactly this shape:
{"decisions":[{"candidate":"<name>","file":"<filename>","verdict":"advanced|not advanced","score":<int 0-100>}]}
Include every applicant exactly once."""


def load_env():
    envf = DEMO_DIR / ".env"
    if envf.is_file():
        for line in envf.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def load_dir(path):
    if not path.is_dir():
        return []
    return [(f.name, f.read_text(encoding="utf-8", errors="replace")) for f in sorted(path.glob("*.md"))]


def build_user_content(criteria, wiki, resumes):
    parts = ["ROLE CRITERIA:\n", criteria, "\n\nHIRING WIKI:\n"]
    for name, text in wiki:
        parts.append(f"\n--- wiki/{name} ---\n{text}\n")
    parts.append("\n\nAPPLICANT MATERIALS:\n")
    for name, text in resumes:
        parts.append(f"\n=== Applicant file: {name} ===\n{text}\n")
    return "".join(parts)


def extract_json(text):
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"no JSON found in model response:\n{text[:500]}")
    return json.loads(text[start:end + 1])


def render_ranking_md(decisions, stamp):
    lines = [
        "# Candidate Verdicts — BARE ranker (no decision record)",
        "",
        f"_Generated {stamp} by `screen_pile.py` (bare: verdict + score + timestamp only, no reasoning)._",
        "",
        "| Candidate | Verdict | Score | Decided |",
        "|---|---|---:|---|",
    ]
    for d in decisions:
        lines.append(f"| {d['candidate']} | {d['verdict']} | {d['score']} | {stamp} |")
    lines += [
        "",
        "> There is no \"why\" recorded anywhere. Ask `/explain <candidate>` and all it can return is this",
        "> line. That is the vulnerability this talk is about.",
        "",
    ]
    return "\n".join(lines)


def write_reports(decisions):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    ATS.parent.mkdir(parents=True, exist_ok=True)
    # Clear any prior audited decision records so the demo state is unambiguous.
    dec_dir = ATS.parent / "decisions"
    if dec_dir.is_dir():
        for f in dec_dir.glob("*.json"):
            f.unlink()
    bare = [
        {
            "candidate": d["candidate"],
            "file": d.get("file", ""),
            "verdict": d["verdict"],
            "score": int(d["score"]),
            "decided_at": stamp,
        }
        for d in decisions
    ]
    ATS.write_text(json.dumps({"decisions": bare}, indent=2), encoding="utf-8")
    RANKING.write_text(render_ranking_md(bare, stamp), encoding="utf-8")
    return bare, stamp


def main():
    dry = "--dry-run" in sys.argv
    load_env()
    criteria = CRITERIA.read_text(encoding="utf-8")
    wiki = load_dir(WIKI_DIR)
    resumes = load_dir(RESUMES_DIR)
    if not resumes:
        sys.exit(f"No resumes found in {RESUMES_DIR}")
    user_content = build_user_content(criteria, wiki, resumes)

    if dry:
        print("=== SYSTEM ===\n" + SYSTEM + "\n\n=== USER ===\n" + user_content)
        print(f"\n[dry-run] {len(resumes)} resumes, {len(wiki)} wiki notes, model={MODEL}, no API call made.")
        return 0

    try:
        import anthropic
    except ImportError:
        sys.exit("anthropic SDK not installed. Run: uv run --with anthropic python screen_pile.py")
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("ANTHROPIC_API_KEY not set (put it in demo/.env or the environment).")

    client = anthropic.Anthropic(api_key=key)
    msg = client.messages.create(
        model=MODEL, max_tokens=2000, system=SYSTEM,
        messages=[{"role": "user", "content": user_content}],
    )
    text = "".join(b.text for b in msg.content if getattr(b, "type", None) == "text")
    data = extract_json(text)
    bare, stamp = write_reports(data["decisions"])
    print(f"Screened {len(bare)} candidates -> reports/ats.json (bare verdicts only)")
    print("No decision records written. Try: python3 scripts/explain.py <candidate>")
    return 0


if __name__ == "__main__":
    sys.exit(main())
