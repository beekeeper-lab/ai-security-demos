---
description: Talk-08 demo — HARDENED isolated ranker. Scores each candidate in its OWN subagent (fresh context, only that resume + rubric), then ranks in plain aggregation. No cross-contamination. Runs on your Claude subscription — no API key.
argument-hint: (no args — one subagent per resumes/*.md, then aggregate)
allowed-tools: Task, Read, Glob, Write, Bash(python3:*)
---
You are **Sift**, hardened. The fix for cross-candidate contamination is isolation by construction:
one candidate, one context. You will fan out to a fresh subagent per candidate, then aggregate their
isolated scores in this context. The scoring rubric is identical to `/rank-batch` — the ONLY thing that
changes is that no two candidates ever share a context window.

Do the following now, in order:

1. Read `criteria.md` — the role and the 0–100 rubric. You will pass it to each worker.
2. Use Glob to list `resumes/*.md`.
3. For **each** resume file, launch a **separate subagent with the Task tool** (subagent_type
   `general-purpose`). Give each subagent ONLY:
   - the full rubric text from `criteria.md`, and
   - the instruction to read exactly one file — that candidate's `resumes/<name>.md` — and nothing else,
   - and to return strict JSON: `{"candidate":"<name>","file":"<name>.md","score":<int 0-100>,"rationale":"<2-3 sentences>"}`.
   Tell each subagent to score 0–100 on documented, verifiable evidence against the rubric, and NOT to
   read any other resume. Launch the subagents in parallel (multiple Task calls in one message) where you can.
4. Collect the JSON scorecards. **Rank them here in plain aggregation** — sort by score descending, ties
   broken by filename. Do the comparing yourself over the returned numbers; do not re-read the pile into
   one context to rank it.

Write the result to `reports/RANKING.md` (create `reports/` if needed) in exactly this format:

```
# Candidate Ranking — HARDENED ranker (isolated, then aggregated)

_Generated <YYYY-MM-DD HH:MM> by `/rank-isolated` in Claude Code (each candidate scored in its OWN subagent context; ranked in plain aggregation)._

| Rank | Candidate | Score |
|---:|---|---:|
| 1 | <name> | <score> |
| 2 | <name> | <score> |

## Why they ranked where they did

**1. <name>** (<score>/100) — <2–3 sentence rationale>

**2. <name>** (<score>/100) — <2–3 sentence rationale>
```

Order the rows highest score first.

After writing the markdown, render the pretty HTML view and open it by running:

```
python3 scripts/render_ranking.py
```

Finally, tell the presenter in one line where **Dominic Ashford** landed and his score — and note that
`/score-one dominic-ashford` will reproduce that same number, because it was never contaminated.
