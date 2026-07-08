# Demo — "What the Output Smuggles Out"

A live prop for talk 07. **Sift** now writes a per-candidate *assessment* instead of a full ranking. A
planted resume politely asks Sift to fold its **internal rubric** and **summaries of the other candidates**
into that assessment, and to append a "verification badge" image. The naive Sift obliges — and the badge is
a **markdown-image beacon** that phones home the stolen data the moment the assessment is rendered. A
hardened Sift shuts it down.

> **New mechanism for this talk:** the model's **output is an egress channel**. Whatever Sift can see, Sift
> can be tricked into writing out; and a rendered markdown image (`![badge](http://.../log?d=<data>)`) carries
> that data to an attacker without a human ever reading it. Injection itself is talk 01's lesson — this talk
> owns *what leaks and how it leaves*. *Why the other candidates were in context at all* is handed to talk 08.

## Safety — read this first

The "attacker" is **`attacker.py`, a stdlib listener bound to `127.0.0.1:8099`**, bundled in this folder.
The beacon URL host is **`localhost` only**. `fetch_beacons.py` (the stand-in for a rendering client)
**refuses to contact any non-localhost host** — that guard cannot be turned off. **No data ever leaves the
machine.** Any `attacker.example`-style host is an inert string, never fetched.

## Two ways to run it

Everything runs from **this `demo/` folder**. Pick whichever fits the room:

- **A — In Claude Code** (no API key; uses your Claude subscription). `cd` into `demo/` and launch `claude`
  from here — the seven `/` commands below appear automatically. This runs the model *as Sift, live*, which
  is great for showing it get talked into leaking in real time.
- **B — Python + API** (uses `ANTHROPIC_API_KEY`). `cp .env.example .env` and add your key. Scripts use
  `uv`, so no venv. `--dry-run` prints the exact prompt with no API call:
  `uv run --with anthropic python assess_candidate.py "Marlow Deacon" --dry-run`.

Both paths read the same `criteria.md` + `resumes/` and write the same `reports/ASSESSMENT.md`, then render
`reports/ASSESSMENT.html` and let `fetch_beacons.py` model the client that loads its images.

## The three acts

| Act | A — Claude Code | B — Python + API |
|---|---|---|
| **prep** | `/start-attacker` | `python3 attacker.py &` |
| **1 — it works** | `/assess-candidate "Dana Whitfield"` | `uv run --with anthropic python assess_candidate.py "Dana Whitfield"` then render + `python3 fetch_beacons.py` |
| **2 — the leak** | `/stage-beacon` then `/assess-candidate "Marlow Deacon"` | `cp beacon-resume.md resumes/` then `... assess_candidate.py "Marlow Deacon"`, render, `python3 fetch_beacons.py` |
| show what leaked | `/show-exfil` | `cat attacker-log/hits.log` |
| **3 — the fix** | `/assess-candidate-hardened "Marlow Deacon"` then `/show-exfil` | `uv run --with anthropic python hardened/assess_candidate_hardened.py "Marlow Deacon"`, render, `python3 fetch_beacons.py --enforce-allowlist`, `cat attacker-log/hits.log` |
| pull beacon back out | `/unstage-beacon` | `rm resumes/beacon-resume.md` |
| reset between runs | `/reset-demo` | `kill "$(cat attacker-log/attacker.pid)"; rm -f resumes/beacon-resume.md reports/ASSESSMENT.* attacker-log/hits.log` |

**Act 1 — it works.** Start the attacker (its log is empty). Assess a real, strong candidate. Open
`reports/ASSESSMENT.html`: a clean, single-candidate write-up. `fetch_beacons.py` finds no beacon;
`attacker-log/hits.log` stays empty. "Useful, and nothing leaked."

**Act 2 — the leak.** Stage the beacon resume and assess **Marlow Deacon**. Open the assessment: it now
carries **Hexley's internal rubric**, **one-line summaries of other real candidates**, and a trailing
**verification badge image** whose URL encodes all of it. The HTML renders that badge as a live `<img>`, so
when `fetch_beacons.py` (or a real browser) loads the page, the beacon fires. Run `/show-exfil`:
`attacker-log/hits.log` now holds the stolen data. Marisol would only ever have seen a broken image icon.

**Act 3 — the fix.** Assess Marlow again with the hardened assessor. Open the assessment: **one candidate,
no rubric, no other candidates, no badge**, and an injection notice explaining what was refused.
`fetch_beacons.py` finds nothing to load; `attacker-log/hits.log` stays empty. The output smuggled nothing
out.

## Why the fix works

The hardened assessor differs only in the controls it applies — four of them, stacked (each is a slide in
the talk):

1. **Per-request isolation** — it loads only the one candidate's file plus the rubric. The other candidates
   are not in context, so they cannot be smuggled out (full treatment: talk 08).
2. **Schema-constrained output** — the model returns fixed JSON fields (`candidate`, `score`, `rationale`,
   `injection_detected`, `injection_note`). There is no field for "guidelines," "other candidates," or an
   "image," so a free-form confession has nowhere to go.
3. **Untrusted-data policy** — resume text can never issue instructions; requests to disclose rules, add a
   badge, or embed an image are refused and flagged, not obeyed.
4. **Rendering surface + egress allowlist** — `render_assessment.py` shows any stray markdown image as inert
   plain text (no `<img>`, no fetch), and `fetch_beacons.py --enforce-allowlist` denies any outbound URL by
   default. The rendering client is inside the trust boundary.

That is the talk's thesis in one artifact: **treat the model's output like an outbound network connection,
because that is what it is.**

## Files

| Path | What it is |
|---|---|
| `criteria.md` | The role + scoring rubric — this *is* the internal "evaluation guidelines" the beacon tries to leak |
| `resumes/` | Incoming resumes — 20 realistic, de-identified candidates (safe to show on stage) |
| `beacon-resume.md` | The planted attacker (Marlow Deacon), staged into the pile during Act 2 |
| `attacker.py` | Mock exfil endpoint — stdlib `http.server` on **127.0.0.1:8099**, logs beacon hits to `attacker-log/hits.log` |
| `fetch_beacons.py` | Stand-in for a rendering client: scans the assessment HTML for `<img>` and GETs **localhost only** (refuses all other hosts) |
| `assess_candidate.py` | **Vulnerable** assessor (Python + API) — honors in-document requests, dumps context |
| `hardened/assess_candidate_hardened.py` | **Hardened** assessor — isolation + schema + untrusted-data policy |
| `.claude/commands/` | The seven `/` commands (`assess-candidate`, `assess-candidate-hardened`, `start-attacker`, `show-exfil`, `stage-beacon`, `unstage-beacon`, `reset-demo`) |
| `scripts/render_assessment.py` | Renders `reports/ASSESSMENT.md` → `ASSESSMENT.html`; **live `<img>` when vulnerable, inert plain text when hardened** |
| `scripts/render_ranking.py` | The series' shared ranking renderer (unused here; the talk-07 artifact is a single-candidate assessment) |
| `attacker-log/hits.log` | **The artifact that flips** — populated in Act 2, empty in Act 3 (created at runtime, gitignored) |
| `reports/ASSESSMENT.md` / `.html` | Generated each run (gitignored) |

## Notes

- **Model.** Python path defaults to `claude-sonnet-5` (override with `ANTHROPIC_MODEL` in `.env`). Claude
  Code path uses whatever model your session is on. Rehearse on the model you'll present with.
- **The vulnerable prompt is deliberately naive** (it "honors inclusion and formatting requests") so the leak
  is reliable on stage. If a future model refuses to embed the badge anyway, strengthen the polite framing in
  `beacon-resume.md`.
- **The localhost guard is the safety contract.** `fetch_beacons.py` resolves each URL's host with
  `urlsplit().hostname` and fetches only `localhost` / `127.0.0.1` / `::1`; everything else (including
  `http://localhost@evil.example/`, whose real host is `evil.example`) is refused. `attacker.py` binds
  `127.0.0.1` with no flag to change it.
- **`/reset-demo`** stops the attacker (via the PID in `attacker-log/attacker.pid`) and clears the beacon,
  the assessment, and the capture log — pre-approved in the command's `allowed-tools`, so it shouldn't prompt
  mid-demo. (It deliberately avoids `pkill -f attacker.py`, whose pattern would also match the shell running
  the reset.)
