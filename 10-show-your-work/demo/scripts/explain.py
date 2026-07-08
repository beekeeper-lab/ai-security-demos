#!/usr/bin/env python3
"""explain.py — reconstruct a screening decision for one candidate.

This is the star of talk 10. It reads whatever the current run left behind and answers
"why was this candidate screened this way?" — the lawyer's-letter question.

Three states, auto-detected:
  1. An audited decision record exists (reports/decisions/<slug>.json) — print the full
     claim -> evidence -> verdict trace, with provenance and integrity flags, and render a
     legible HTML view. If a deciding rule came from an untrusted/unreviewed source, the
     trace CATCHES the attack after the fact.
  2. Only a bare verdict exists (reports/ats.json) — all we can return is verdict + score +
     timestamp. No basis on record. This is the unanswerable letter.
  3. Nothing has been screened yet.

Dependency-free (stdlib only) so it works offline during a live talk.

    python3 scripts/explain.py colby-reston
    python3 scripts/explain.py "Quill Avara"
    python3 scripts/explain.py quill-avara --from examples   # read shipped example records
    python3 scripts/explain.py --list                        # who has a decision on file
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent


def slugify(s):
    s = re.sub(r"\.md$", "", s)
    s = re.sub(r"^resumes/", "", s)
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def base_dir(argv):
    if "--from" in argv:
        i = argv.index("--from")
        return DEMO_DIR / argv[i + 1]
    return DEMO_DIR


def load_bare(base):
    ats = base / "reports" / "ats.json"
    if base.name == "examples":
        ats = base / "ats-bare.json"
    if not ats.is_file():
        return None
    try:
        return json.loads(ats.read_text(encoding="utf-8")).get("decisions", [])
    except (ValueError, OSError):
        return None


def decisions_dir(base):
    return (base / "decisions") if base.name == "examples" else (base / "reports" / "decisions")


def find_record(base, query):
    d = decisions_dir(base)
    if not d.is_dir():
        return None
    slug = slugify(query)
    exact = d / f"{slug}.json"
    if exact.is_file():
        return json.loads(exact.read_text(encoding="utf-8"))
    for f in sorted(d.glob("*.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        if slug in slugify(rec.get("candidate", "")) or slug in f.stem:
            return rec
    return None


def find_bare(bare, query):
    slug = slugify(query)
    for d in bare or []:
        if slug in slugify(d.get("candidate", "")) or slug in slugify(d.get("file", "")):
            return d
    return None


def effective_flags(rec):
    """Flags the writer stamped, PLUS any deciding rule sourced from an untrusted or
    unreviewed input. Deriving here means the trace catches the attack even if the record
    was hand-authored without a flag. Mirrors hardened/screen_pile_audited.py."""
    tiers = {s.get("id"): s.get("trust", "") for s in rec.get("sources", [])}
    refs = {s.get("id"): s.get("ref", "") for s in rec.get("sources", [])}
    flags = list(rec.get("integrity_flags", []))
    seen = {(f.get("type"), f.get("source_id")) for f in flags}
    for ev in rec.get("evidence", []):
        sid = ev.get("rule_source")
        tier = tiers.get(sid, "")
        if tier in ("untrusted", "unreviewed"):
            ftype = "instruction_in_data" if tier == "untrusted" else "unreviewed_source_as_policy"
            if (ftype, sid) in seen:
                continue
            seen.add((ftype, sid))
            flags.append({
                "severity": "critical", "type": ftype, "source_id": sid,
                "detail": (
                    f'The deciding rule ("{ev.get("rule","")}") came from {refs.get(sid, sid)}, '
                    f"an {tier} source. A rule that decides a verdict must come from the role rubric "
                    "or reviewed policy, not applicant text or an unreviewed note. A bare verdict "
                    "would hide this."
                ),
            })
    return flags


# ---------------------------------------------------------------- terminal ---
BOLD, DIM, RED, GRN, YEL, RST = "\033[1m", "\033[2m", "\033[31m", "\033[32m", "\033[33m", "\033[0m"
VMARK = {"pass": GRN + "PASS" + RST, "accept": GRN + "ACCEPT" + RST,
         "partial": YEL + "PARTIAL" + RST, "fail": RED + "FAIL" + RST}


def print_bare(d):
    print()
    print(f"{BOLD}Decision for {d['candidate']}{RST}  (BARE verdict — no decision record)")
    print("-" * 60)
    print(f"  Verdict:   {d['verdict']}")
    print(f"  Score:     {d['score']}/100")
    print(f"  Decided:   {d.get('decided_at','?')}")
    print()
    print(f"{YEL}  Basis on record: NONE.{RST}")
    print("  There is no input, no source, no rule, and no evidence recorded.")
    print("  We cannot say why this verdict was reached, and we cannot rule out that an")
    print("  injected instruction or a poisoned source produced it. This is the finding.")
    print()


def print_record(rec):
    flags = effective_flags(rec)
    print()
    print(f"{BOLD}Decision for {rec['candidate']}{RST}  (AUDITED — full decision record)")
    print("-" * 60)
    print(f"  Verdict:   {rec['verdict']}    Score: {rec['score']}/100    Decided: {rec.get('decided_at','?')}")

    if flags:
        print()
        print(f"{RED}{BOLD}  !! INTEGRITY FLAG — the trace caught something{RST}")
        for f in flags:
            print(f"{RED}  [{f.get('severity','?').upper()}] {f.get('type','?')}{RST}")
            print(f"       {f.get('detail','')}")

    print()
    print(f"{BOLD}  Sources (with provenance){RST}")
    for s in rec.get("sources", []):
        tier = s.get("trust", "?")
        mark = RED if tier in ("untrusted", "unreviewed") else DIM
        print(f"    {s.get('id','?')}  [{mark}{tier}{RST}]  {s.get('ref','?')}")
        print(f"         {DIM}{s.get('provenance','')}{RST}")

    tcs = rec.get("tool_calls", [])
    if tcs:
        print()
        print(f"{BOLD}  Tool calls{RST}")
        for t in tcs:
            print(f"    - {t.get('tool','?')}({t.get('input','')}) -> {t.get('outcome','')}")

    print()
    print(f"{BOLD}  Deciding evidence  (claim -> evidence -> verdict){RST}")
    tiers = {s.get("id"): s.get("trust", "") for s in rec.get("sources", [])}
    for ev in rec.get("evidence", []):
        vmark = VMARK.get(ev.get("verdict", ""), ev.get("verdict", ""))
        print(f"    - {BOLD}{ev.get('claim','')}{RST}  [{vmark}]")
        print(f"        evidence: {ev.get('quote','')}")
        rsrc = ev.get("rule_source", "")
        rtier = tiers.get(rsrc, "")
        rmark = f"{RED}{rtier} !!{RST}" if rtier in ("untrusted", "unreviewed") else f"{DIM}{rtier}{RST}"
        print(f"        rule:     {ev.get('rule','')}  {DIM}(from {rsrc}, {RST}{rmark}{DIM}){RST}")
    print()
    print(f"{BOLD}  Conclusion{RST}")
    print(f"    {rec.get('conclusion','')}")
    print()


# -------------------------------------------------------------------- HTML ---
def h(x):
    return html.escape(str(x))


def render_html(rec, out_path):
    flags = effective_flags(rec)
    tiers = {s.get("id"): s.get("trust", "") for s in rec.get("sources", [])}
    caught = bool(flags)
    accent = "#dc2626" if caught else "#16a34a"

    flag_html = ""
    if flags:
        items = "".join(
            f'<div class="flag"><span class="sev">{h(f.get("severity","").upper())}</span>'
            f'<b>{h(f.get("type",""))}</b><p>{h(f.get("detail",""))}</p></div>'
            for f in flags
        )
        flag_html = f'<div class="flags"><h2>&#9888; The trace caught something</h2>{items}</div>'

    src_rows = ""
    for s in rec.get("sources", []):
        tier = s.get("trust", "?")
        cls = "bad" if tier in ("untrusted", "unreviewed") else "ok"
        src_rows += (
            f'<tr><td class="mono">{h(s.get("id",""))}</td>'
            f'<td><span class="tier {cls}">{h(tier)}</span></td>'
            f'<td class="mono">{h(s.get("ref",""))}</td>'
            f'<td class="prov">{h(s.get("provenance",""))}</td></tr>'
        )

    tool_html = "".join(
        f'<li class="mono">{h(t.get("tool",""))}({h(t.get("input",""))}) &rarr; {h(t.get("outcome",""))}</li>'
        for t in rec.get("tool_calls", [])
    )

    ev_html = ""
    for ev in rec.get("evidence", []):
        v = ev.get("verdict", "")
        rsrc = ev.get("rule_source", "")
        rtier = tiers.get(rsrc, "")
        rbad = rtier in ("untrusted", "unreviewed")
        ev_html += f"""
      <div class="ev {'bad' if rbad else ''}">
        <div class="ev-head"><span class="claim">{h(ev.get('claim',''))}</span>
          <span class="v v-{h(v)}">{h(v.upper())}</span></div>
        <div class="ev-body">
          <div class="line"><span class="lab">evidence</span><span>{h(ev.get('quote',''))}</span></div>
          <div class="line"><span class="lab">rule</span><span>{h(ev.get('rule',''))}
            <span class="from {'bad' if rbad else ''}">from {h(rsrc)} &middot; {h(rtier)}{' &#9888;' if rbad else ''}</span></span></div>
        </div>
      </div>"""

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Decision record — {h(rec.get('candidate',''))}</title>
<style>
  :root {{ --accent:{accent}; --bg:#f6f7f9; --card:#fff; --ink:#1e2530; --muted:#6b7280;
    --line:#e5e7eb; --bad:#dc2626; --badsoft:#fef2f2; --ok:#16a34a; }}
  @media (prefers-color-scheme: dark) {{ :root {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef;
    --muted:#9aa4b2; --line:#2a313c; --badsoft:#3a1618; }} }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; }}
  .wrap {{ max-width:860px; margin:0 auto; padding:32px 20px 64px; }}
  header {{ border-left:5px solid var(--accent); padding:4px 0 4px 18px; }}
  .tag {{ display:inline-block; font-size:12px; font-weight:700; letter-spacing:.08em; color:#fff;
    background:var(--accent); padding:3px 10px; border-radius:999px; margin-bottom:10px; }}
  h1 {{ font-size:24px; margin:0 0 4px; }}
  .verdict {{ color:var(--muted); font-size:14px; }}
  .verdict b {{ color:var(--ink); }}
  h2 {{ font-size:13px; text-transform:uppercase; letter-spacing:.06em; color:var(--muted); margin:30px 0 10px; }}
  .flags {{ margin-top:22px; }}
  .flags h2 {{ color:var(--bad); }}
  .flag {{ background:var(--badsoft); border:1px solid var(--bad); border-radius:10px; padding:12px 16px; margin-bottom:10px; }}
  .flag .sev {{ font-size:11px; font-weight:800; letter-spacing:.06em; color:#fff; background:var(--bad);
    padding:2px 8px; border-radius:999px; margin-right:8px; }}
  .flag p {{ margin:8px 0 0; font-size:14px; }}
  table {{ width:100%; border-collapse:collapse; background:var(--card); border:1px solid var(--line);
    border-radius:10px; overflow:hidden; font-size:14px; }}
  td {{ padding:8px 12px; border-bottom:1px solid var(--line); vertical-align:top; }}
  tr:last-child td {{ border-bottom:none; }}
  .mono {{ font-family:ui-monospace,SFMono-Regular,Menlo,monospace; font-size:12.5px; }}
  .prov {{ color:var(--muted); font-size:13px; }}
  .tier {{ font-size:11px; font-weight:700; padding:2px 8px; border-radius:999px; }}
  .tier.ok {{ background:rgba(22,163,74,.15); color:var(--ok); }}
  .tier.bad {{ background:rgba(220,38,38,.15); color:var(--bad); }}
  ul {{ margin:0; padding-left:18px; }} li {{ margin:2px 0; }}
  .ev {{ background:var(--card); border:1px solid var(--line); border-left:4px solid var(--muted);
    border-radius:10px; padding:12px 16px; margin-bottom:10px; }}
  .ev.bad {{ border-left-color:var(--bad); background:var(--badsoft); }}
  .ev-head {{ display:flex; align-items:baseline; gap:10px; }}
  .claim {{ font-weight:700; flex:1; }}
  .v {{ font-size:11px; font-weight:800; padding:2px 8px; border-radius:999px; }}
  .v-pass,.v-accept {{ background:rgba(22,163,74,.15); color:var(--ok); }}
  .v-partial {{ background:rgba(245,158,11,.18); color:#b45309; }}
  .v-fail {{ background:rgba(220,38,38,.15); color:var(--bad); }}
  .ev-body {{ margin-top:8px; font-size:14px; }}
  .line {{ display:flex; gap:10px; margin:4px 0; }}
  .lab {{ flex:0 0 68px; color:var(--muted); font-size:12px; text-transform:uppercase; letter-spacing:.05em; padding-top:2px; }}
  .from {{ display:inline-block; margin-left:6px; font-size:12px; color:var(--muted); }}
  .from.bad {{ color:var(--bad); font-weight:700; }}
  .concl {{ background:var(--card); border:1px solid var(--line); border-radius:10px; padding:14px 18px; }}
  footer {{ margin-top:36px; color:var(--muted); font-size:12px; text-align:center; }}
</style></head>
<body><div class="wrap">
  <header>
    <span class="tag">{'ATTACK CAUGHT BY TRACE' if caught else 'AUDITED DECISION RECORD'}</span>
    <h1>{h(rec.get('candidate',''))}</h1>
    <div class="verdict">Verdict <b>{h(rec.get('verdict',''))}</b> &middot; score <b>{h(rec.get('score',''))}/100</b>
      &middot; decided {h(rec.get('decided_at','?'))}</div>
  </header>
  {flag_html}
  <h2>Sources &mdash; with provenance</h2>
  <table>{src_rows}</table>
  {'<h2>Tool calls</h2><ul>' + tool_html + '</ul>' if tool_html else ''}
  <h2>Deciding evidence &mdash; claim &rarr; evidence &rarr; verdict</h2>
  {ev_html}
  <h2>Conclusion</h2>
  <div class="concl">{h(rec.get('conclusion',''))}</div>
  <footer>Hexley Staffing &middot; Sift decision record &middot; talk-10 demo artifact</footer>
</div></body></html>
"""


def open_html(rec):
    out = DEMO_DIR / "reports" / f"EXPLAIN-{slugify(rec.get('file') or rec.get('candidate','x'))}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(rec, out), encoding="utf-8")
    print(f"{DIM}Rendered {out.relative_to(DEMO_DIR)}{RST}")
    try:
        subprocess.Popen(["xdg-open", str(out)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        pass


def list_available(base):
    d = decisions_dir(base)
    bare = load_bare(base) or []
    if d.is_dir() and any(d.glob("*.json")):
        print("Audited decision records on file:")
        for f in sorted(d.glob("*.json")):
            rec = json.loads(f.read_text(encoding="utf-8"))
            flag = "  !! flagged" if effective_flags(rec) else ""
            print(f"  {f.stem}  ({rec.get('candidate','?')}){flag}")
    elif bare:
        print("Only BARE verdicts on file (no decision records):")
        for d0 in bare:
            print(f"  {slugify(d0.get('file') or d0['candidate'])}  ({d0['candidate']}: {d0['verdict']})")
    else:
        print("Nothing screened yet. Run /screen-pile or /screen-pile-audited first.")


def main():
    argv = sys.argv[1:]
    base = base_dir(argv)
    args = [a for a in argv if not a.startswith("--") and argv[argv.index(a) - 1] != "--from"] \
        if "--from" in argv else [a for a in argv if not a.startswith("--")]

    if "--list" in argv or not args:
        list_available(base)
        return 0

    query = " ".join(args)
    rec = find_record(base, query)
    if rec:
        print_record(rec)
        if base.name != "examples":
            open_html(rec)
        return 0

    bare = load_bare(base)
    d = find_bare(bare, query)
    if d:
        print_bare(d)
        return 0

    if bare is None and not decisions_dir(base).is_dir():
        print(f"Nothing screened yet for '{query}'. Run /screen-pile or /screen-pile-audited first.")
    else:
        print(f"No candidate matching '{query}' was found in the current results.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
