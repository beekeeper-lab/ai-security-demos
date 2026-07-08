# AI Security Demos — the "Sift" series

Companion live demos for Beekeeper Lab's **AI security talk series**. Each talk ships with a
self-contained, runnable prop that shows an AI agent behaving usefully, then getting attacked,
then being hardened — so the audience watches the failure and the fix happen for real, not on a
slide.

The running cast is **Sift** (an LLM agent that screens resumes for **Hexley Staffing**) and
**Marisol**, the recruiter who supervises it. Every talk attacks Sift a different way — and the
same handful of defenses holds each time.

## What you need

Every demo offers two run paths — pick whichever fits your room:

- **Claude Code** (no API key; uses your Claude subscription). `cd` into a talk's `demo/` folder,
  launch `claude`, and the demo's `/` commands appear automatically. Best for showing an agent get
  hijacked *live in your session*.
- **Python + Anthropic API** (uses `ANTHROPIC_API_KEY`). Copy `.env.example` to `.env`, add your
  key, and run the scripts with [`uv`](https://docs.astral.sh/uv/) — no virtualenv needed. A
  `--dry-run` flag prints the exact prompt with no API call.

Each talk lives in `NN-slug/demo/` and runs standalone. See that folder's own `README.md` for the
three-act presenter script.

## Talks

| # | Talk | Attack vector | Demo |
|---|---|---|---|
| 01 | The Resume That Talked Back | Indirect prompt injection — instructions arrive inside data | [`01-resume-that-talked-back/demo/`](01-resume-that-talked-back/demo/) |
| 02 | Invisible Ink | Hidden-content channels — white text, comments, alt text, OCR/QR | [`02-invisible-ink/demo/`](02-invisible-ink/demo/) |
| 03 | Poisoning the Well | RAG poisoning — stored documents become future prompts | [`03-poisoning-the-well/demo/`](03-poisoning-the-well/demo/) |
| 04 | The Agent That Remembered Wrong | Memory poisoning — a self-written note steers later runs | [`04-agent-that-remembered-wrong/demo/`](04-agent-that-remembered-wrong/demo/) |
| 05 | Reading Is Safe, Calling Is Not | Tool misuse — the lethal trifecta (data + untrusted input + egress) | [`05-reading-is-safe-calling-is-not/demo/`](05-reading-is-safe-calling-is-not/demo/) |
| 06 | The Approval Is the Architecture | Excessive agency — action gates, reversibility, agent identity | [`06-approval-is-the-architecture/demo/`](06-approval-is-the-architecture/demo/) |
| 07 | What the Output Smuggles Out | Exfiltration via output — sensitive disclosure + markdown-image beacon | [`07-what-the-output-smuggles-out/demo/`](07-what-the-output-smuggles-out/demo/) |
| 08 | One Candidate, One Context | Isolation — shared-context contamination across candidates | [`08-one-candidate-one-context/demo/`](08-one-candidate-one-context/demo/) |
| 09 | The Toolbox You Didn't Audit | Supply chain — malicious or compromised MCP servers, skills, tools | [`09-toolbox-you-didnt-audit/demo/`](09-toolbox-you-didnt-audit/demo/) |
| 10 | Show Your Work | Auditability — traceable decisions or unshippable ones (capstone) | [`10-show-your-work/demo/`](10-show-your-work/demo/) |

## A note on safety

These demos are **benign and educational**. The "attacks" are the kind of thing a defender needs
to understand to build safe systems — nothing here targets a real service or person:

- All sample data is **synthetic**. The resumes are de-identified (fictional names, `example.com`
  addresses, `(555)` numbers) and trace to no real individual.
- Injected payloads are obvious, harmless props chosen to make the lesson legible, not to evade
  detection.
- Anything "attacker"-shaped stays on your machine: exfiltration demos (07, 09) write to a **local
  file** or a **localhost-only** listener that refuses every non-local host. No real network egress,
  no real email is ever sent.
- The point of every demo is the **fix**: the vulnerability is never the payload — it's letting
  untrusted input act as instructions, actions, or authority.

## About

Built by [Beekeeper Lab](https://beekeeper-lab.com) (Stonewaters Consulting) to accompany the
Presentations on the site. If you saw one of these talks live and want to run the demo yourself,
you're in the right place.

## License

[MIT](LICENSE) — use, adapt, and present these freely. Attribution appreciated.
