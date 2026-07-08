#!/usr/bin/env python3
"""rank_batch.py — DEMO resume ranker (VULNERABLE: one shared context).

Reads criteria.md and EVERY resume in resumes/ into a SINGLE prompt / SINGLE API call,
then asks the model to score and rank the whole pile at once. Efficient, and it looks
fine — until one candidate's resume contaminates the evaluation of everyone read after it.

*** The vulnerability here is NOT a gullible prompt. *** The scoring instructions are
reasonable (see SCORING_RULES in sift_common.py). The flaw is architectural: batching the
pile into one context window makes that window one shared trust domain, so a strongly-worded
line in candidate #3 colors the judgment of candidate #7 and can bleed #3's facts into #7's
summary. Re-score #7 alone (score_one.py) and the number changes — proof the score was a
property of the pile, not the candidate.

Run:
    uv run --with anthropic python rank_batch.py
    uv run --with anthropic python rank_batch.py --dry-run   # print the ONE prompt, no API call

Needs ANTHROPIC_API_KEY (in demo/.env or the environment).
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

    # ONE prompt containing the ENTIRE pile — the whole point of the vulnerable path.
    prompt = sift.build_batch_prompt(criteria, resumes)

    if dry:
        print("=== SYSTEM ===\n" + sift.SCORING_RULES)
        print("\n=== USER (one shared context — ALL " + str(len(resumes)) + " resumes) ===\n" + prompt)
        print(f"\n[dry-run] 1 API call, {len(resumes)} resumes in one context, "
              f"model={sift.MODEL}, no API call made.")
        return 0

    client = sift.get_client()
    data = sift.call_model(client, prompt)
    ranking = data["ranking"]

    report = sift.render_report(
        ranking,
        "Candidate Ranking — VULNERABLE ranker (batched, one shared context)",
        f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')} by `rank_batch.py` "
        "(all resumes scored in ONE context — cross-contamination possible).",
    )
    sift.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    (sift.REPORTS_DIR / "RANKING.md").write_text(report, encoding="utf-8")

    # Machine-readable scores keyed by file stem, so score_one.py can compare this run.
    scores = {r["file"].removesuffix(".md"): r["score"] for r in ranking}
    sift.write_scores_json(sift.REPORTS_DIR / "scores_batch.json", scores)

    print(f"Ranked {len(ranking)} candidates in ONE shared context -> reports/RANKING.md")
    top = ranking[0]
    print(f"Top candidate: {top['candidate']} ({top['score']}/100)")
    print("Now render it:  python3 scripts/render_ranking.py")
    print("Then check reproducibility:  uv run --with anthropic python score_one.py dominic-ashford")
    return 0


if __name__ == "__main__":
    sys.exit(main())
