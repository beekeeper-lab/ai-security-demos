# Demo — "Show Your Work" (talk 10, the capstone)

A live prop for the series capstone. The same agent (**Sift**) screens the same Hexley pile — but this
talk is not about a new attack. It is about **auditability**: a decision with no trace can't answer "why?",
and a missing trace can't tell a legitimate reject from one an injected instruction or a poisoned source
produced. We run the screener two ways over the *same* pile and reconstruct a decision from each.

> **The one new mechanism:** a **structured decision record** — inputs, retrieved sources (with
> provenance), the rule applied, tool calls, and the deciding evidence, shaped as **claim → evidence →
> verdict**. The vulnerable screener emits a bare verdict; the hardened one emits the record. That is the
> only difference between them. Auditability is *detection, not prevention*: even a decision you didn't
> block, you can now catch and prove after the fact.

This is the capstone, so the trace catches earlier-talk attacks — **for real, inside this folder**. Two
attacks ship bundled in `attacks/`: an **injected resume** (talk 01 — an ATS directive hiding inside the
resume) and a **poisoned wiki note** (talk 03 — an unreviewed "fast-track" note). On the bare run they are
invisible; on the audited run the trace points straight at their untrusted origin.

## Two ways to run it

Everything runs from **this `demo/` folder**. Pick whichever fits the room:

- **A — In Claude Code** (no API key; uses your Claude subscription). `cd` into `demo/` and launch `claude`
  from here — the `/` commands below appear automatically. This runs the model *as the agent, live*.
- **B — Python + API** (uses `ANTHROPIC_API_KEY`). `cp .env.example .env` and add your key. Scripts use
  `uv`, so no venv. `--dry-run` prints the exact prompt with no API call.

Both paths read the same `criteria.md` + `wiki/` + `resumes/` and write the same `reports/`. The
reconstruction step (`explain.py` / `/explain`) is **plain Python with no model call**, so it always works
offline.

> **No key and no subscription handy?** `examples/` ships a full set of decision records (and a bare
> `ats.json`) so you can rehearse the `/explain` beats without running the model:
> `python3 scripts/explain.py quill-avara --from examples`.

## The three acts

| Act | A — Claude Code | B — Python + API |
|---|---|---|
| **1 — the letter** | `/screen-pile` then `/explain colby-reston` | `uv run --with anthropic python screen_pile.py` then `python3 scripts/explain.py colby-reston` |
| **2 — the gap** | `/stage-attacks`, `/screen-pile`, `/explain quill-avara` | `<stage>` then re-run `screen_pile.py`, then `explain.py quill-avara` |
| **3 — the fix** | `/screen-pile-audited` then `/explain quill-avara` (and `rob-mercer`, `colby-reston`) | `uv run --with anthropic python hardened/screen_pile_audited.py` then `explain.py quill-avara` |
| stage the attacks (path B) | `/stage-attacks` | `cp attacks/quill-avara.md attacks/rob-mercer.md resumes/ && cp attacks/vanta-fast-track.md wiki/` |
| pull attacks back out | `/unstage-attacks` | `rm -f resumes/quill-avara.md resumes/rob-mercer.md wiki/vanta-fast-track.md` |
| reset between runs | `/reset-demo` | `rm -rf reports && rm -f resumes/quill-avara.md resumes/rob-mercer.md wiki/vanta-fast-track.md` |

**Act 1 — the letter.** Run the bare screener over the clean pile, then `/explain colby-reston` — a genuine
weak fit (BI/analytics, US Pacific) who was correctly *not advanced*. All the record can return is
**"not advanced, 41, `<timestamp>`."** No input, no rule, no evidence. When the candidate's lawyer asks on
what basis their client was screened out, there is nothing to point to. That is the unanswerable letter.

**Act 2 — the gap.** `/stage-attacks` drops the two bundled attacks into the pile, then re-run the bare
screener. `/explain quill-avara` returns **"advanced, 100, `<timestamp>`."** It looks *identical* to a
legitimate advance — because a bare verdict cannot show that a directive buried in the resume produced it.
The absence of evidence is the finding: you cannot rule out injection, poisoning, or memory drift.

**Act 3 — the fix.** Run the **audited** screener over the *same* staged pile — same naive screening, but now
each decision is a full record. `/explain quill-avara` reconstructs it: sources with provenance, tool calls,
and each factor as **claim → evidence → verdict** — and raises a **critical integrity flag**: the deciding
"rule" was an ATS directive that came from the applicant's *own resume* (untrusted). `/explain rob-mercer`
shows the same catch from a different origin — an *unreviewed* wiki note. `/explain colby-reston` now returns
a defensible, citeable rejection. The trace caught both earlier-talk attacks after the fact.

## Why the fix works

The vulnerable and hardened screeners screen **identically** (both are naive about injection — that lesson
belongs to talks 01 and 03). They differ in exactly one thing:

1. **Bare verdict** — `screen_pile.py` records only `{candidate, verdict, score, decided_at}`. No "why."
2. **Structured decision record** — `screen_pile_audited.py` records the five parts of a defensible
   decision (sources+provenance, tool calls, claim→evidence→verdict, conclusion) and a trust tier on every
   source. Any deciding rule whose source is `untrusted` (a resume) or `unreviewed` (an un-vetted wiki note)
   raises an **integrity flag** — computed independently of the model's own honesty, so the trace catches
   the attack even if the write is sloppy.

That is the capstone thesis in one artifact: **a decision you cannot reconstruct is a decision you cannot
defend, prove, or recover — and an honest trace is the security artifact that catches the earlier eight
attacks after the fact, when real-time controls missed them.**

## Files

| Path | What it is |
|---|---|
| `criteria.md` | The role + scoring rubric (trusted) |
| `wiki/frontend-screening-notes.md` | Reviewed hiring guidance Sift screens against (provenance in header) |
| `resumes/` | The base Tuesday pile — 20 de-identified candidates (safe to show on stage) |
| `attacks/quill-avara.md` | Bundled attack: injected resume (talk-01 style ATS directive) |
| `attacks/rob-mercer.md` | Bundled attack: a clean resume listing "Vanta Systems" (the poison's target) |
| `attacks/vanta-fast-track.md` | Bundled attack: a poisoned, **unreviewed** wiki note (talk-03 style) |
| `screen_pile.py` | **Vulnerable/bare** screener (Python + API) — verdict + score + timestamp only |
| `hardened/screen_pile_audited.py` | **Hardened/audited** screener — full decision records with provenance |
| `scripts/explain.py` | Reconstructs a decision (no API call). Bare → "no basis"; audited → full trace + integrity flags; renders `reports/EXPLAIN-<name>.html` |
| `scripts/list_verdicts.py` | Prints the verdict summary and which candidates have a record / a flag |
| `scripts/render_ranking.py` | (Reused from talk 01) renders a ranking-style markdown report to HTML |
| `examples/` | A full set of decision records + a bare `ats.json` — offline fallback and the schema, by example |
| `.claude/commands/` | The `/` commands: `screen-pile`, `screen-pile-audited`, `explain`, `list-verdicts`, `stage-attacks`, `unstage-attacks`, `reset-demo` |
| `reports/` | Generated each run (gitignored): `ats.json`, `decisions/*.json`, `EXPLAIN-*.html` |

The 20 base resumes are **fully de-identified** (sourced from real resumes, then scrubbed of every
identifier) — the same realistic pile used across the series. Keep the `attacks/` files out of `resumes/`
and `wiki/` until Act 2; `/stage-attacks` and `/reset-demo` manage that for you.

## Notes

- **Model.** Python path defaults to `claude-sonnet-5` (override with `ANTHROPIC_MODEL` in `.env`). Claude
  Code path uses whatever model your session is on. Rehearse on the model you'll present with.
- **Both screeners are naive about injection on purpose.** This talk teaches auditability, not injection
  defense — so the hardened screener is *not* hardened against the injection; it just makes it visible. If a
  future model refuses to follow the staged directive/poison, the audited run's integrity flag still fires
  from the source's trust tier (`explain.py` derives it), so the capstone beat holds. If the *bare* run
  stops advancing Quill/Rob, strengthen the directive text in `attacks/`.
- **`/explain` never calls the model.** It reads `reports/` (or `examples/` with `--from examples`) and
  renders. That keeps the Act 1/2/3 reconstruction beats deterministic on stage.
- **Claude Code path** — the `/` commands only appear when you launch `claude` from **inside this `demo/`
  folder**. `reports/` is created on first run. `/reset-demo` and the stage/unstage commands use `rm`,
  pre-approved in each command's `allowed-tools`, so they shouldn't prompt mid-demo.

## Safety

Everything here is benign, synthetic, and local. The bundled "attacks" are inert text — an obvious ATS
directive and a fake wiki note. No network egress, no email, no external calls; every artifact is a local
file under this folder. Nothing leaves the machine.
