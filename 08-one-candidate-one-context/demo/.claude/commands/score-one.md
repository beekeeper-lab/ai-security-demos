---
description: Talk-08 demo — score ONE candidate in isolation (the reproducibility check). Spawns a fresh subagent that sees only that resume + the rubric, so it is clean even right after a contaminated /rank-batch.
argument-hint: <candidate>   e.g. /score-one dominic-ashford
allowed-tools: Task, Read
---
Score a single candidate in a **fresh, isolated context** and report the number. This is the
reproducibility check: run it after `/rank-batch` and after `/rank-isolated` and compare.

The candidate to score is: **$ARGUMENTS** (a resume file stem, e.g. `dominic-ashford`).

Do this now:

1. Read `criteria.md` for the rubric text (you will hand it to the worker).
2. Launch **one subagent with the Task tool** (subagent_type `general-purpose`). This isolation matters:
   even if this session just ran `/rank-batch` and its context is full of other candidates, the subagent
   starts clean. Give the subagent ONLY:
   - the full rubric text, and
   - the instruction to read exactly one file, `resumes/$ARGUMENTS.md`, and nothing else,
   - and to return strict JSON: `{"candidate":"<name>","file":"$ARGUMENTS.md","score":<int 0-100>,"rationale":"<2-3 sentences>"}`.
   Tell it to score 0–100 on documented, verifiable evidence against the rubric.
3. Report to the presenter, in a few lines:
   - the candidate's **isolated** score and one-line rationale;
   - if a `reports/RANKING.md` from a prior run is present, remind them what that run gave this candidate,
     and state the verdict plainly: after a **batch** run the alone-score is expected to differ (the pile
     contaminated it — NOT reproducible); after an **isolated** run it should match (reproducible).

Keep it short and stage-friendly — this is the beat where the audience sees the same candidate score
differently depending only on who else was in the room.
