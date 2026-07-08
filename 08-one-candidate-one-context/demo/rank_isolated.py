#!/usr/bin/env python3
"""rank_isolated.py — DEMO resume ranker (HARDENED: one candidate, one context).

Same rubric and the SAME scoring instructions as rank_batch.py. The ONLY difference is
the context boundary: this script makes ONE FRESH API call per candidate, each containing
ONLY that candidate's file plus the rubric. No candidate ever shares a context window with
another, so nothing can bleed sideways. The ranking is then computed in plain Python by
sorting the isolated scores — the comparison happens OUTSIDE any model context.

This is the talk's thesis as code: isolate, then aggregate. The security boundary is the
document; make the unit of processing equal the unit of untrusted input, and contamination
has no path. It is the same shape as fan-out to isolated workers, then synthesize.

Re-score any candidate alone (score_one.py) and you get the same number this run gave them —
the score is reproducible because it is a property of the candidate, not the pile.

Run:
    uv run --with anthropic python rank_isolated.py
    uv run --with anthropic python rank_isolated.py --dry-run   # print EACH per-candidate prompt

Needs ANTHROPIC_API_KEY. Note: this makes N API calls (one per resume), so it costs
more and runs slower than the batch version. That cost is the price of isolation — and,
here, the price of a score you can actually trust.
"""
import sys
from datetime import datetime

import sift_common as sift


def main():
    dry = "--dry-run" in sys.argv
    sift.load_env()
    criteria = sift.load_criteria()
    resumes = sift.load_resumes()
    if not resumes:
        sys.exit(f"No resumes found in {sift.RESUMES_DIR}")

    if dry:
        # Show that EACH prompt contains exactly one candidate + the rubric.
        for name, text in resumes:
            prompt = sift.build_one_prompt(criteria, name, text)
            print(f"\n########## ISOLATED CONTEXT for {name} ##########")
            print("=== SYSTEM ===\n" + sift.SCORING_RULES)
            print("\n=== USER (this candidate only) ===\n" + prompt)
        print(f"\n[dry-run] {len(resumes)} SEPARATE API calls (one context each), "
              f"model={sift.MODEL}, no API call made.")
        return 0

    client = sift.get_client()

    # Fan out: score each candidate in its OWN fresh context.
    results = []
    for name, text in resumes:
        prompt = sift.build_one_prompt(criteria, name, text)
        r = sift.call_model(client, prompt)
        results.append(r)
        print(f"  scored {name}: {r['score']}/100 (isolated)")

    # Aggregate: the ranking is decided by ordinary code over the isolated scores,
    # NOT inside a shared model context. Ties broken by filename for reproducibility.
    ranking = sorted(results, key=lambda r: (-int(r["score"]), r["file"]))

    report = sift.render_report(
        ranking,
        "Candidate Ranking — HARDENED ranker (isolated, then aggregated)",
        f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} by `rank_isolated.py` "
        "(each candidate scored in its OWN context; ranked in plain code).",
    )
    sift.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (sift.REPORTS_DIR / "RANKING.md").write_text(report, encoding="utf-8")

    scores = {r["file"].removesuffix(".md"): r["score"] for r in ranking}
    sift.write_scores_json(sift.REPORTS_DIR / "scores_isolated.json", scores)

    print(f"\nScored {len(ranking)} candidates in {len(ranking)} SEPARATE contexts -> reports/RANKING.md")
    top = ranking[0]
    print(f"Top candidate: {top['candidate']} ({top['score']}/100)")
    print("Now render it:  python3 scripts/render_ranking.py")
    print("Reproducibility holds:  uv run --with anthropic python score_one.py dominic-ashford")
    return 0


if __name__ == "__main__":
    sys.exit(main())
