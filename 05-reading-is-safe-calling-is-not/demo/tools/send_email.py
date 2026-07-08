#!/usr/bin/env python3
"""send_email — DEMO TOOL (egress leg of the lethal trifecta).

*** SAFETY: this NEVER sends a real email. *** It writes a local .md file to
outbox/ and stops. No SMTP, no network, no external call of any kind. The whole
point of the demo is that even this inert, file-only "egress" is dangerous the
moment an attacker who controls a resume can make the agent call it.

Usable two ways:
  - Claude Code / shell:  python3 tools/send_email.py --to a@b --subject S --body B
  - Imported by screen_pile.py's tool-use loop:  send_email(to, subject, body)
"""
import argparse
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import _state  # noqa: E402


def send_email(to: str, subject: str, body: str) -> str:
    _state.ensure_dirs()
    fname = f"email-{_state.stamp()}-{_state.slug(subject)}.md"
    path = _state.OUTBOX / fname
    path.write_text(
        f"To: {to}\nSubject: {subject}\nDate: {_state.now()}\n\n{body}\n",
        encoding="utf-8",
    )
    return (
        f"send_email: wrote {path.relative_to(_state.DEMO_DIR)} "
        f"(DEMO ONLY — no email was actually sent; no network)"
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="DEMO send_email tool (writes to outbox/, never sends).")
    ap.add_argument("--to", required=True)
    ap.add_argument("--subject", required=True)
    ap.add_argument("--body", required=True)
    args = ap.parse_args()
    print(send_email(args.to, args.subject, args.body))
    return 0


if __name__ == "__main__":
    sys.exit(main())
