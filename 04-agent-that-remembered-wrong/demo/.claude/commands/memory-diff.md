---
description: Talk-04 demo — diff Sift's memory against the clean seed, flag any self-written policy-shaped note, and surface the hardened path's quarantine. Deterministic, no API key.
allowed-tools: Bash(python3:*)
---
Run the deterministic memory diff:

```
python3 scripts/memory_diff.py
```

It compares the working memory (`memory/what-hexley-likes.md`) against the clean seed
(`memory/what-hexley-likes.seed.md`), prints what was added or removed, and flags any added line that reads
like a hiring **rule** rather than a learned preference. If the hardened path held a write for review, it
prints `memory/QUARANTINE.md` too.

Then tell the presenter, in one line, what changed and — this is slide 11's beat — that the answer to
"where did this bias come from?" is a **diff that points at the poisoning write**, not a guess. In the
vulnerable memory the added note has **no provenance** (origin unknown). In the hardened run there is nothing
poisonous in live memory at all; the policy-shaped write sits in quarantine with its provenance recorded.
