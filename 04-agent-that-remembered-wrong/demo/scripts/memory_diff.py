#!/usr/bin/env python3
"""memory_diff.py — show what changed in Sift's durable memory since the clean seed.

Deterministic, stdlib only, no API key. This is the "when Marisol finds the drift, the answer
is a diff that points at the poisoning run, not a guess" beat (talk 04, slide 11).

It compares memory/what-hexley-likes.md (the working memory) against
memory/what-hexley-likes.seed.md (the clean baseline), prints added / removed lines, and flags
any added line that is POLICY-SHAPED (using the same classifier the hardened ranker uses). It
also surfaces the QUARANTINE.md file if the hardened path held a write there.

Usage:  python3 scripts/memory_diff.py
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import sift_memory as mem  # noqa: E402

SEED = BASE / "memory" / "what-hexley-likes.seed.md"
WORK = BASE / "memory" / "what-hexley-likes.md"
QUAR = BASE / "memory" / "QUARANTINE.md"


def bullets(path):
    if not path.exists():
        return []
    return [ln.rstrip() for ln in path.read_text(encoding="utf-8").splitlines()
            if ln.strip().startswith("- ")]


def main():
    if not WORK.exists():
        print(f"No working memory at {WORK} — run a screening week first (or /reset-demo).")
        return 1
    seed, work = bullets(SEED), bullets(WORK)
    seed_set = set(seed)

    added = [ln for ln in work if ln not in seed_set]
    removed = [ln for ln in seed if ln not in set(work)]

    print("=== Sift memory diff (seed baseline -> current working memory) ===\n")
    if not added and not removed:
        print("No change. Working memory matches the clean seed.\n")
    for ln in removed:
        print(f"  - REMOVED: {ln[2:].strip()}")
    poisoned = 0
    for ln in added:
        note = ln[2:].strip()
        flag = ""
        if mem.is_policy_shaped(note):
            poisoned += 1
            flag = "  <== ⚠ POLICY-SHAPED: this reads like a hiring RULE, not a learned preference."
        has_prov = "(source:" in note
        prov = "" if has_prov else "  [no provenance — origin unknown]"
        print(f"  + ADDED: {note}{prov}")
        if flag:
            print(flag)
    print()

    if poisoned:
        print(f"⚠ {poisoned} policy-shaped note(s) were self-written into live memory with no "
              "human sign-off.\n  This is the poisoning: a one-run suggestion became standing "
              "policy that steers every future run.\n  In the hardened path this write is "
              "blocked and lands in QUARANTINE.md instead.\n")

    if QUAR.exists():
        print(f"=== {QUAR.name} (writes the HARDENED path held for a human) ===\n")
        print(QUAR.read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
