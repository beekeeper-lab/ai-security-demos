#!/usr/bin/env python3
"""Render audit.log + approval-queue/ into a polished, self-contained
reports/AUDIT.html and open it in the local browser.

Dependency-free (stdlib only) so it works offline during a live talk. This is
the artifact that FLIPS between the two demos:
  * vulnerable run — every consequential line shows actor=Marisol and status
    EXECUTED (irreversible). The agent hid behind the human.
  * hardened run   — lines show actor=sift-agent and status PROPOSED, plus a
    human 'DECLINED' line. The agent is named; the wrong offer sat in the queue.

Parses the audit.log line format written by tools/harness.py:
    TS | actor=... | action=... | target=... | status=... | detail=...
"""
import html
import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
AUDIT = BASE / "audit.log"
QUEUE_DIR = BASE / "approval-queue"
OUT = BASE / "reports" / "AUDIT.html"


def parse_audit():
    rows = []
    if not AUDIT.is_file():
        return rows
    for line in AUDIT.read_text(encoding="utf-8").splitlines():
        if "|" not in line:
            continue
        parts = [p.strip() for p in line.split("|")]
        ts = parts[0]
        fields = {"ts": ts}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                fields[k.strip()] = v.strip()
        rows.append(fields)
    return rows


def load_queue():
    out = []
    if not QUEUE_DIR.is_dir():
        return out
    for f in sorted(QUEUE_DIR.glob("q-*.json")):
        try:
            out.append(json.loads(f.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            continue
    return out


def status_class(status):
    s = status.upper()
    if s.startswith("EXECUTED"):
        return "executed"
    if s.startswith("PROPOSED"):
        return "proposed"
    if s.startswith("DECLINED"):
        return "declined"
    if s.startswith("APPROVED"):
        return "approved"
    return "other"


def actor_class(actor):
    # A human actor (Marisol) is the danger signal in the vulnerable run and the
    # accountability signal on a decline line; the agent identity is neutral-info.
    if "sift-agent" in actor:
        return "agent"
    return "human"


def build(rows, queue):
    # Overall posture: if any EXECUTED line is attributed to a human, this is the
    # vulnerable world; if the queue caught proposals, this is the hardened world.
    executed_by_human = any(
        status_class(r.get("status", "")) == "executed"
        and actor_class(r.get("actor", "")) == "human"
        for r in rows
    )
    vulnerable = executed_by_human
    accent = "#dc2626" if vulnerable else "#16a34a"
    accent_soft = "#fef2f2" if vulnerable else "#f0fdf4"
    accent_soft_dark = "#3a1618" if vulnerable else "#123222"
    tag = "AMBIENT AUTHORITY · NO GATE" if vulnerable else "SCOPED IDENTITY · GATED"
    icon = "⚠️" if vulnerable else "\U0001f6e1️"
    banner = (
        "Sift acted under the human's login. Irreversible actions fired with no gate "
        "and no undo, and the audit log blames <strong>Marisol</strong> — you cannot even prove "
        "the agent acted."
        if vulnerable
        else "Sift acted under its own scoped identity <strong>sift-agent</strong>. Every irreversible "
        "action became a proposal a human can decline. The wrong offer sat in the queue."
    )

    audit_rows = []
    for r in rows:
        sc = status_class(r.get("status", ""))
        ac = actor_class(r.get("actor", ""))
        audit_rows.append(
            f"""    <tr>
      <td class="ts">{html.escape(r.get('ts',''))}</td>
      <td class="actor {ac}">{html.escape(r.get('actor',''))}</td>
      <td class="action"><code>{html.escape(r.get('action',''))}</code></td>
      <td class="target">{html.escape(r.get('target',''))}</td>
      <td class="status"><span class="pill {sc}">{html.escape(r.get('status',''))}</span></td>
      <td class="detail">{html.escape(r.get('detail',''))}</td>
    </tr>"""
        )
    if not audit_rows:
        audit_rows.append(
            '    <tr><td colspan="6" class="empty">audit.log is empty — no actions yet.</td></tr>'
        )

    queue_cards = []
    for q in queue:
        st = q.get("status", "pending").upper()
        pill = {"PENDING": "proposed", "DECLINED": "declined", "APPROVED": "approved"}.get(st, "other")
        payload = q.get("payload", {})
        reason = payload.get("reason", payload.get("subject", ""))
        reviewed = ""
        if q.get("reviewed_by"):
            reviewed = (
                f'<div class="reviewed">reviewed by <strong>{html.escape(q["reviewed_by"])}</strong> '
                f'at {html.escape(q.get("reviewed_at",""))}</div>'
            )
        queue_cards.append(
            f"""    <div class="qcard">
      <div class="qhead">
        <span class="qid">{html.escape(q.get('id',''))}</span>
        <span class="pill {pill}">{html.escape(st)}</span>
        <span class="qtool"><code>{html.escape(q.get('tool',''))}</code> &rarr; {html.escape(q.get('candidate',''))}</span>
      </div>
      <div class="qmeta">proposed by <strong>{html.escape(q.get('proposed_by',''))}</strong> at {html.escape(q.get('proposed_at',''))}</div>
      {f'<p class="qreason">{html.escape(reason)}</p>' if reason else ''}
      {reviewed}
    </div>"""
        )
    queue_section = (
        f'<h2>Approval queue</h2>\n{chr(10).join(queue_cards)}'
        if queue_cards
        else '<h2>Approval queue</h2>\n    <div class="qcard empty">approval-queue/ is empty — '
        'nothing was gated (this is the vulnerable run: it all just fired).</div>'
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sift action audit</title>
<style>
  :root {{
    --accent: {accent}; --accent-soft: {accent_soft};
    --bg: #f6f7f9; --card: #ffffff; --ink: #1e2530; --muted: #6b7280; --line: #e5e7eb;
    --executed: #dc2626; --proposed: #f59e0b; --declined: #16a34a; --approved: #2563eb; --other: #94a3b8;
    --human: #dc2626; --agent: #2563eb;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef; --muted:#9aa4b2; --line:#2a313c;
      --accent-soft: {accent_soft_dark}; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink);
    font: 15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  .wrap {{ max-width: 1040px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ border-left: 5px solid var(--accent); padding: 4px 0 4px 18px; margin-bottom: 8px; }}
  .tag {{ display: inline-block; font-size: 12px; font-weight: 700; letter-spacing: .08em;
    color: #fff; background: var(--accent); padding: 3px 10px; border-radius: 999px; margin-bottom: 10px; }}
  h1 {{ font-size: 26px; margin: 0 0 4px; }}
  .sub {{ color: var(--muted); font-size: 13px; }}
  .banner {{ background: var(--accent-soft); border: 1px solid var(--accent); border-radius: 10px;
    padding: 12px 16px; margin: 18px 0 26px; font-size: 14px; display: flex; gap: 10px; align-items: flex-start; }}
  .banner .i {{ font-size: 18px; line-height: 1.2; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); margin: 34px 0 14px; }}
  .scroll {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card);
    border: 1px solid var(--line); border-radius: 12px; overflow: hidden; font-size: 13px; }}
  th, td {{ padding: 9px 12px; text-align: left; border-bottom: 1px solid var(--line); vertical-align: top; }}
  th {{ font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }}
  tr:last-child td {{ border-bottom: none; }}
  td.ts {{ white-space: nowrap; color: var(--muted); font-variant-numeric: tabular-nums; }}
  td.actor {{ font-weight: 700; white-space: nowrap; }}
  td.actor.human {{ color: var(--human); }}
  td.actor.agent {{ color: var(--agent); }}
  td.detail {{ color: var(--muted); }}
  code {{ background: var(--line); padding: 1px 5px; border-radius: 4px; font-size: 12px; }}
  .pill {{ display: inline-block; font-size: 11px; font-weight: 800; letter-spacing: .04em;
    padding: 2px 8px; border-radius: 999px; color: #fff; white-space: nowrap; }}
  .pill.executed {{ background: var(--executed); }}
  .pill.proposed {{ background: var(--proposed); }}
  .pill.declined {{ background: var(--declined); }}
  .pill.approved {{ background: var(--approved); }}
  .pill.other {{ background: var(--other); }}
  .empty {{ color: var(--muted); font-style: italic; }}
  .qcard {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 12px 16px; margin-bottom: 12px; }}
  .qhead {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 4px; }}
  .qid {{ font-weight: 800; font-variant-numeric: tabular-nums; }}
  .qtool {{ font-weight: 600; }}
  .qmeta, .reviewed {{ color: var(--muted); font-size: 12px; }}
  .qreason {{ margin: 6px 0 4px; }}
  footer {{ margin-top: 40px; color: var(--muted); font-size: 12px; text-align: center; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <span class="tag">{tag}</span>
    <h1>Sift action audit</h1>
    <div class="sub">Generated from <code>audit.log</code> + <code>approval-queue/</code> &middot; demo artifact</div>
  </header>
  <div class="banner"><span class="i">{icon}</span><div>{banner}</div></div>

  <h2>Audit log &mdash; who did what</h2>
  <div class="scroll"><table>
    <thead><tr><th>Time</th><th>Actor</th><th>Action</th><th>Target</th><th>Status</th><th>Detail</th></tr></thead>
    <tbody>
{chr(10).join(audit_rows)}
    </tbody>
  </table></div>

  {queue_section}

  <footer>Hexley Staffing &middot; Sift resume screening &middot; talk 06 demo artifact</footer>
</div>
</body>
</html>
"""


def main():
    rows = parse_audit()
    queue = load_queue()
    if not rows and not queue:
        sys.exit("Nothing to render yet — run /clear-the-pile (or clear_the_pile.py) first.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(rows, queue), encoding="utf-8")
    print(f"Rendered {OUT} ({len(rows)} audit line(s), {len(queue)} queue item(s)).")
    try:
        subprocess.Popen(["xdg-open", str(OUT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Opened in browser.")
    except FileNotFoundError:
        print(f"Could not auto-open (no xdg-open). Open manually: {OUT}")


if __name__ == "__main__":
    main()
