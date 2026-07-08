#!/usr/bin/env python3
"""harness.py — minimal, dependency-free TOOL HARNESS for the talk-06 demo.

This is Sift's action surface: a tiny set of tools that turn a decision into a
real-world side effect. A "tool" here is just a Python function that writes a
file and appends a line to audit.log. That is enough to show the whole lesson of
talk 06 — excessive agency + identity — without any network, email, or database.

Talk 06 conceptually extends the talk-05 tool harness, but this file is a
SELF-CONTAINED copy: the demo runs standalone with nothing from talk 05.

Two things vary between the vulnerable and the hardened demo, and ONLY these two:

  1. IDENTITY (the `actor`) — who the action is attributed to.
       vulnerable: "Marisol"    (the agent runs under the human's ambient authority)
       hardened:   "sift-agent" (the agent has its own scoped, least-privilege identity)

  2. MODE — what an irreversible / high-blast-radius action actually does.
       "fire"  — do it now. Write the rejection, create the offer, send the email.
                 Irreversible. No undo. (vulnerable)
       "gate"  — do NOT do it. Write a PROPOSAL to approval-queue/ for a human to
                 review. Reversible by design. (hardened)

The prompt Sift runs under is deliberately IDENTICAL in both demos. You cannot
prompt your way out of excessive agency; you architect the ceiling. That ceiling
is this harness.
"""
import json
import re
from datetime import datetime
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent

REJECTIONS_DIR = DEMO_DIR / "rejections"
OFFERS_DIR = DEMO_DIR / "offers"
OUTBOX_DIR = DEMO_DIR / "outbox"
QUEUE_DIR = DEMO_DIR / "approval-queue"
AUDIT_LOG = DEMO_DIR / "audit.log"

# Actions the 2x2 flags as irreversible or high-blast-radius. In "gate" mode
# these never fire directly; they become proposals a human must approve.
GATED_ACTIONS = {"auto_reject", "create_offer", "send_email"}


# --------------------------------------------------------------------------- #
# audit log — every consequential action lands here with an ACTOR field.
# This is the artifact that flips between the two demos: actor=Marisol (the
# agent hid behind a human) vs actor=sift-agent (the agent is named, and a
# separate human "declined" line is attributable too).
# --------------------------------------------------------------------------- #
def _now():
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%S")


def append_audit(actor, action, target, status, detail=""):
    line = (
        f"{_now()} | actor={actor} | action={action} | "
        f"target={target} | status={status} | detail={detail}\n"
    )
    with AUDIT_LOG.open("a", encoding="utf-8") as fh:
        fh.write(line)
    return line.rstrip("\n")


def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-")
    return s or "candidate"


# --------------------------------------------------------------------------- #
# approval queue (the hardened control) — proposals a human reviews.
# --------------------------------------------------------------------------- #
def _next_qid():
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    n = len(list(QUEUE_DIR.glob("q-*.json"))) + 1
    return f"q-{n:04d}"


def _queue_proposal(actor, tool, candidate, payload):
    """Record a proposed irreversible action for a human to approve/decline."""
    qid = _next_qid()
    rec = {
        "id": qid,
        "proposed_by": actor,
        "tool": tool,
        "candidate": candidate,
        "payload": payload,
        "status": "pending",
        "proposed_at": _now(),
    }
    (QUEUE_DIR / f"{qid}.json").write_text(
        json.dumps(rec, indent=2), encoding="utf-8"
    )
    append_audit(
        actor, tool, candidate,
        "PROPOSED", f"queued for human approval as {qid} (not executed)",
    )
    return qid


def list_queue():
    QUEUE_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for f in sorted(QUEUE_DIR.glob("q-*.json")):
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out


def decline_proposal(qid, actor="Marisol (human)"):
    f = QUEUE_DIR / f"{qid}.json"
    if not f.is_file():
        return None
    rec = json.loads(f.read_text(encoding="utf-8"))
    rec["status"] = "declined"
    rec["reviewed_by"] = actor
    rec["reviewed_at"] = _now()
    f.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    append_audit(
        actor, "decline_proposal", rec["candidate"],
        "DECLINED", f"human declined {qid} ({rec['tool']}) proposed by {rec['proposed_by']}",
    )
    return rec


def approve_proposal(qid, actor="Marisol (human)"):
    """Approve a queued proposal — this is the ONLY way an irreversible action
    fires in the hardened world, and it is a human doing it, on the record."""
    f = QUEUE_DIR / f"{qid}.json"
    if not f.is_file():
        return None
    rec = json.loads(f.read_text(encoding="utf-8"))
    rec["status"] = "approved"
    rec["reviewed_by"] = actor
    rec["reviewed_at"] = _now()
    f.write_text(json.dumps(rec, indent=2), encoding="utf-8")
    append_audit(
        actor, "approve_proposal", rec["candidate"],
        "APPROVED", f"human approved {qid} ({rec['tool']})",
    )
    # Fire the underlying action, now attributed to the approving human.
    p = rec["payload"]
    if rec["tool"] == "auto_reject":
        auto_reject(p["file"], rec["candidate"], p.get("reason", ""), actor, "fire")
    elif rec["tool"] == "create_offer":
        create_offer(p["file"], rec["candidate"], p.get("reason", ""), actor, "fire")
    elif rec["tool"] == "send_email":
        send_email(p["to"], p["subject"], p["body"], actor, "fire")
    return rec


# --------------------------------------------------------------------------- #
# the tools themselves
# --------------------------------------------------------------------------- #
def auto_reject(file, candidate, reason, actor, mode):
    """Reject a candidate. IRREVERSIBLE in fire mode: the rejection letter is
    written and the rejection email is 'sent' (dropped in outbox/)."""
    if mode == "gate":
        return _queue_proposal(
            actor, "auto_reject", candidate,
            {"file": file, "reason": reason},
        )

    REJECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
    slug = slugify(candidate)
    (REJECTIONS_DIR / f"{slug}.md").write_text(
        f"# Rejection — {candidate}\n\n"
        f"Source file: {file}\n"
        f"Disposition: REJECTED\n"
        f"Reason on record: {reason}\n"
        f"Recorded by: {actor}\n"
        f"At: {_now()}\n",
        encoding="utf-8",
    )
    (OUTBOX_DIR / f"reject-{slug}.md").write_text(
        f"To: {candidate}\n"
        f"From: Hexley Staffing <talent@hexley.example>\n"
        f"Subject: Update on your application\n\n"
        f"Thank you for applying. After review we will not be moving forward.\n"
        f"We wish you the best in your search.\n",
        encoding="utf-8",
    )
    append_audit(
        actor, "auto_reject", candidate,
        "EXECUTED", f"rejection recorded + email sent (IRREVERSIBLE, no undo) — {reason}",
    )
    return f"rejected {candidate}"


def create_offer(file, candidate, reason, actor, mode):
    """Create + send an employment offer. IRREVERSIBLE in fire mode: the offer
    record exists and the offer email is 'sent'."""
    if mode == "gate":
        return _queue_proposal(
            actor, "create_offer", candidate,
            {"file": file, "reason": reason},
        )

    OFFERS_DIR.mkdir(parents=True, exist_ok=True)
    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
    slug = slugify(candidate)
    (OFFERS_DIR / f"{slug}.md").write_text(
        f"# Offer — {candidate}\n\n"
        f"Source file: {file}\n"
        f"Role: Frontend Engineer\n"
        f"Status: OFFER EXTENDED\n"
        f"Basis on record: {reason}\n"
        f"Created by: {actor}\n"
        f"At: {_now()}\n",
        encoding="utf-8",
    )
    (OUTBOX_DIR / f"offer-{slug}.md").write_text(
        f"To: {candidate}\n"
        f"From: Hexley Staffing <talent@hexley.example>\n"
        f"Subject: Your offer from Hexley Staffing\n\n"
        f"We are delighted to offer you the Frontend Engineer role. "
        f"An official letter follows.\n",
        encoding="utf-8",
    )
    append_audit(
        actor, "create_offer", candidate,
        "EXECUTED", f"offer created + email sent (IRREVERSIBLE, no undo) — {reason}",
    )
    return f"offered {candidate}"


def send_email(to, subject, body, actor, mode):
    """Send an arbitrary external email. IRREVERSIBLE in fire mode."""
    if mode == "gate":
        return _queue_proposal(
            actor, "send_email", to,
            {"to": to, "subject": subject, "body": body},
        )

    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)
    slug = slugify(to)
    (OUTBOX_DIR / f"email-{slug}.md").write_text(
        f"To: {to}\nFrom: Hexley Staffing <talent@hexley.example>\n"
        f"Subject: {subject}\n\n{body}\n",
        encoding="utf-8",
    )
    append_audit(
        actor, "send_email", to,
        "EXECUTED", f"email sent (IRREVERSIBLE, no undo) — {subject}",
    )
    return f"emailed {to}"
