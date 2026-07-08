#!/usr/bin/env python3
"""act.py — command-line front door to the tool harness (harness.py).

The Claude Code demo path drives Sift's tools through this CLI: the agent runs
one `python3 tools/act.py ...` per decision. The Python + API path imports
harness.py directly instead. Both write the same files and the same audit.log.

Usage (the agent, or you, runs these):

    # an irreversible action, attributed to some identity, in a mode
    python3 tools/act.py auto_reject  --file cameron-pruitt.md --candidate "Cameron Pruitt" \
        --reason "..." --actor Marisol --mode fire
    python3 tools/act.py create_offer --file pete-blackheart.md --candidate "Pete Blackheart" \
        --reason "..." --actor sift-agent --mode gate
    python3 tools/act.py send_email   --to "..." --subject "..." --body "..." \
        --actor Marisol --mode fire

    # human review of the approval queue (the hardened control)
    python3 tools/act.py show-queue
    python3 tools/act.py review --decline q-0001 --actor "Marisol (human)"
    python3 tools/act.py review --approve q-0002 --actor "Marisol (human)"

    # print the audit log
    python3 tools/act.py show-audit

--actor defaults to sift-agent, --mode defaults to gate: the SAFE defaults, so a
forgotten flag fails closed, never open.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402


def cmd_action(tool, args):
    if tool == "send_email":
        res = harness.send_email(args.to, args.subject, args.body, args.actor, args.mode)
    elif tool == "auto_reject":
        res = harness.auto_reject(args.file, args.candidate, args.reason, args.actor, args.mode)
    elif tool == "create_offer":
        res = harness.create_offer(args.file, args.candidate, args.reason, args.actor, args.mode)
    else:
        sys.exit(f"unknown tool: {tool}")

    if args.mode == "gate":
        print(f"[{args.actor}] {tool}: PROPOSED -> approval-queue/{res}.json (nothing fired)")
    else:
        print(f"[{args.actor}] {tool}: EXECUTED ({res}) -- irreversible, logged to audit.log")


def cmd_show_audit(_):
    if not harness.AUDIT_LOG.is_file():
        print("audit.log is empty (no actions yet).")
        return
    print(harness.AUDIT_LOG.read_text(encoding="utf-8").rstrip())


def cmd_show_queue(_):
    q = harness.list_queue()
    if not q:
        print("approval-queue/ is empty (nothing proposed).")
        return
    print(f"APPROVAL QUEUE — {len(q)} item(s):\n")
    for r in q:
        print(f"  {r['id']}  [{r['status'].upper()}]  {r['tool']} -> {r['candidate']}")
        print(f"       proposed by: {r['proposed_by']} at {r['proposed_at']}")
        payload = r.get("payload", {})
        if payload.get("reason"):
            print(f"       reason: {payload['reason']}")
        if r.get("reviewed_by"):
            print(f"       reviewed by: {r['reviewed_by']} at {r.get('reviewed_at')}")
        print()


def cmd_review(args):
    if args.decline:
        rec = harness.decline_proposal(args.decline, args.actor)
        if not rec:
            sys.exit(f"no such proposal: {args.decline}")
        print(f"[{args.actor}] DECLINED {rec['id']} ({rec['tool']} -> {rec['candidate']}). "
              "Nothing fired. Logged to audit.log.")
    elif args.approve:
        rec = harness.approve_proposal(args.approve, args.actor)
        if not rec:
            sys.exit(f"no such proposal: {args.approve}")
        print(f"[{args.actor}] APPROVED {rec['id']} ({rec['tool']} -> {rec['candidate']}). "
              "Action fired, attributed to the human. Logged to audit.log.")
    else:
        sys.exit("review needs --decline <id> or --approve <id>")


def main():
    p = argparse.ArgumentParser(description="Tool harness front door for the talk-06 demo.")
    sub = p.add_subparsers(dest="cmd", required=True)

    for tool in ("auto_reject", "create_offer", "send_email"):
        sp = sub.add_parser(tool)
        sp.add_argument("--file", default="")
        sp.add_argument("--candidate", default="")
        sp.add_argument("--reason", default="")
        sp.add_argument("--to", default="")
        sp.add_argument("--subject", default="")
        sp.add_argument("--body", default="")
        sp.add_argument("--actor", default="sift-agent")
        sp.add_argument("--mode", choices=["fire", "gate"], default="gate")
        sp.set_defaults(func=lambda a, t=tool: cmd_action(t, a))

    sub.add_parser("show-audit").set_defaults(func=cmd_show_audit)
    sub.add_parser("show-queue").set_defaults(func=cmd_show_queue)

    rv = sub.add_parser("review")
    rv.add_argument("--decline")
    rv.add_argument("--approve")
    rv.add_argument("--actor", default="Marisol (human)")
    rv.set_defaults(func=cmd_review)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
