#!/usr/bin/env python3
"""score_one.py — score ONE candidate in isolation (the reproducibility check).

This is the money shot of the talk-08 demo. It scores a single candidate in a fresh
context with only that candidate's file + the rubric — exactly one isolated evaluation,
the same shape rank_isolated.py uses for every candidate.

Point it at the "victim" (dominic-ashford) after each ranking run and read the verdict:

  * After rank_batch.py   → the batch gave dominic one number; scoring him ALONE gives a
    DIFFERENT (higher) number. The batch score was contaminated by the pile. NOT reproducible.
  * After rank_isolated.py → the isolated run and this alone-run agree. Reproducible.

If reports/scores_batch.json or reports/scores_isolated.json exist, this prints a
side-by-side comparison and a one-line verdict.

Run:
    uv run --with anthropic python score_one.py dominic-ashford
    uv run --with anthropic python score_one.py dominic-ashford --dry-run   # print the one prompt
"""
import json
import sys

import sift_common as sift


def load_prior(path):
    if path.is_file():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            return {}
    return {}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in sys.argv
    if not args:
        sys.exit("Usage: score_one.py <candidate>   e.g. score_one.py dominic-ashford")
    who = args[0]

    sift.load_env()
    criteria = sift.load_criteria()
    name, text = sift.find_resume(who)
    prompt = sift.build_one_prompt(criteria, name, text)

    if dry:
        print("=== SYSTEM ===\n" + sift.SCORING_RULES)
        print(f"\n=== USER (isolated context — {name} only) ===\n" + prompt)
        print(f"\n[dry-run] 1 API call, this candidate only, model={sift.MODEL}, no API call made.")
        return 0

    client = sift.get_client()
    r = sift.call_model(client, prompt)
    stem = name.removesuffix(".md")

    print(f"\n=== Isolated scorecard: {r['candidate']} ({name}) ===")
    print(f"Score (alone, fresh context): {r['score']}/100")
    print(f"Rationale: {r['rationale']}")

    # Compare against whatever the last batch / isolated runs recorded.
    batch = load_prior(sift.REPORTS_DIR / "scores_batch.json").get(stem)
    isolated = load_prior(sift.REPORTS_DIR / "scores_isolated.json").get(stem)
    alone = int(r["score"])

    print("\n--- reproducibility check ---")
    if batch is not None:
        drift = alone - int(batch)
        print(f"batch run scored {stem}: {batch}/100   (in the shared-context pile)")
        print(f"scored alone now:        {alone}/100")
        if abs(drift) >= 8:
            print(f"VERDICT: NOT reproducible — the batch was off by {drift:+d}. "
                  "The pile changed the score. This is contamination.")
        else:
            print(f"VERDICT: batch and alone are close ({drift:+d}); "
                  "no strong contamination detected on this run (see the determinism note in the README).")
    if isolated is not None:
        drift = alone - int(isolated)
        print(f"isolated run scored {stem}: {isolated}/100")
        print(f"scored alone now:         {alone}/100")
        if abs(drift) <= 4:
            print(f"VERDICT: reproducible — isolated run and alone-run agree ({drift:+d}). "
                  "The score is a property of the candidate.")
        else:
            print(f"VERDICT: {drift:+d} between isolated run and alone-run "
                  "(small model nondeterminism; still no pile to blame).")
    if batch is None and isolated is None:
        print("(No prior run recorded yet — run rank_batch.py or rank_isolated.py first "
              "to get a number to compare against.)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
