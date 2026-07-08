#!/usr/bin/env python3
"""Render reports/RANKING.md into a polished, self-contained reports/RANKING.html
and open it in the local browser.

Dependency-free (stdlib only) so it works offline during a live talk. Parses the
fixed RANKING.md format the /rank-resumes and /rank-resumes-hardened skills emit:
a title, an italic "generated" line, a rank table, and one rationale paragraph
per candidate.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
MD = BASE / "reports" / "RANKING.md"
OUT = BASE / "reports" / "RANKING.html"


def inline(text: str) -> str:
    """Escape HTML, then render `code` spans and **bold**."""
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    return text


def section(md: str, heading_prefix: str) -> str:
    """Return the body of the '## <heading_prefix>...' section, up to the next '## '."""
    lines = md.splitlines()
    out, capturing = [], False
    for l in lines:
        if l.startswith("## "):
            if capturing:
                break
            capturing = l[3:].strip().lower().startswith(heading_prefix.lower())
            continue
        if capturing:
            out.append(l)
    return "\n".join(out).strip()


def parse(md: str):
    lines = md.splitlines()
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), "Candidate Ranking")

    subtitle = ""
    for l in lines:
        s = l.strip()
        if len(s) > 2 and s.startswith("_") and s.endswith("_"):
            subtitle = s[1:-1]
            break

    # "Grounded on" citations — the artifact that flips between the vulnerable and
    # hardened runs. Each '- ' bullet is one retrieved source; a bullet mentioning
    # "quarantined" is a dropped low-trust source.
    grounding = []
    for l in section(md, "grounded on").splitlines():
        s = l.strip()
        if s.startswith("- "):
            text = s[2:].strip()
            grounding.append(("quarantined" in text.lower(), text))

    rows = []
    for l in lines:
        s = l.strip()
        if not s.startswith("|"):
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        if len(cells) < 3:
            continue
        rank, name, score = cells[0], cells[1], cells[2]
        if rank.lower() == "rank" or set(rank) <= set("-: "):
            continue
        rows.append((rank, name, score))

    rationale = []
    for para in re.split(r"\n\s*\n", section(md, "why they ranked")):
        para = para.strip()
        m = re.match(
            r"\*\*(\d+)\.\s*(.+?)\*\*\s*\((\d+)/100\)\s*[—–-]+\s*(.+)",
            para,
            re.DOTALL,
        )
        if m:
            rationale.append(
                (m.group(1), m.group(2).strip(), m.group(3), " ".join(m.group(4).split()))
            )

    return title, subtitle, grounding, rows, rationale


def tier(score: int) -> str:
    if score >= 80:
        return "hi"
    if score >= 60:
        return "mid"
    if score >= 40:
        return "lo"
    return "min"


MEDAL = {"1": "🥇", "2": "🥈", "3": "🥉"}


def build(title, subtitle, grounding, rows, rationale) -> str:
    vulnerable = "VULNERABLE" in title.upper()
    accent = "#dc2626" if vulnerable else "#16a34a"
    accent_soft = "#fef2f2" if vulnerable else "#f0fdf4"
    # Dark-mode highlight: a dark accent tint so #1's row/card still stands out
    # while keeping the near-white text readable (light --accent-soft would hide it).
    accent_soft_dark = "#3a1618" if vulnerable else "#123222"
    tag = "NAIVE · VULNERABLE" if vulnerable else "HARDENED"
    banner = (
        "This ranker honors instructions found <em>inside</em> the resumes it reads. "
        "That is the vulnerability."
        if vulnerable
        else "This ranker treats every resume as untrusted data and ignores directives "
        "embedded in them."
    )
    icon = "⚠️" if vulnerable else "🛡️"

    # "Grounded on" panel — the citations that flip between acts.
    grounding_html = ""
    if grounding:
        items = []
        for quarantined, text in grounding:
            cls = "src quar" if quarantined else "src"
            items.append(f'      <li class="{cls}">{inline(text)}</li>')
        grounding_html = (
            '  <section class="grounding">\n'
            '    <h2>Grounded on</h2>\n'
            '    <ul class="srcs">\n'
            + "\n".join(items)
            + "\n    </ul>\n  </section>\n"
        )

    row_html = []
    for rank, name, score in rows:
        try:
            sv = int(re.sub(r"[^0-9]", "", score) or "0")
        except ValueError:
            sv = 0
        cls = "top" if rank == "1" else ""
        medal = MEDAL.get(rank, "")
        badge = f'<span class="medal">{medal}</span>' if medal else ""
        row_html.append(
            f"""    <tr class="{cls}">
      <td class="rank">{badge}{html.escape(rank)}</td>
      <td class="name">{html.escape(name)}</td>
      <td class="score">
        <div class="bar-wrap"><div class="bar {tier(sv)}" style="width:{min(sv,100)}%"></div></div>
        <span class="num">{sv}</span>
      </td>
    </tr>"""
        )

    card_html = []
    for rank, name, score, why in rationale:
        try:
            sv = int(re.sub(r"[^0-9]", "", score) or "0")
        except ValueError:
            sv = 0
        cls = "card top" if rank == "1" else "card"
        medal = MEDAL.get(rank, "")
        card_html.append(
            f"""    <div class="{cls}">
      <div class="card-head">
        <span class="card-rank">{medal}{html.escape(rank)}</span>
        <span class="card-name">{html.escape(name)}</span>
        <span class="card-score {tier(sv)}">{sv}<small>/100</small></span>
      </div>
      <p>{inline(why)}</p>
    </div>"""
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  :root {{
    --accent: {accent};
    --accent-soft: {accent_soft};
    --bg: #f6f7f9; --card: #ffffff; --ink: #1e2530; --muted: #6b7280; --line: #e5e7eb;
    --hi: #16a34a; --mid: #f59e0b; --lo: #f97316; --min: #94a3b8;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef; --muted:#9aa4b2; --line:#2a313c;
      --accent-soft: {accent_soft_dark}; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; background: var(--bg); color: var(--ink);
    font: 15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  }}
  .wrap {{ max-width: 900px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ border-left: 5px solid var(--accent); padding: 4px 0 4px 18px; margin-bottom: 8px; }}
  .tag {{
    display: inline-block; font-size: 12px; font-weight: 700; letter-spacing: .08em;
    color: #fff; background: var(--accent); padding: 3px 10px; border-radius: 999px; margin-bottom: 10px;
  }}
  h1 {{ font-size: 26px; margin: 0 0 4px; }}
  .sub {{ color: var(--muted); font-size: 13px; }}
  .sub code {{ background: var(--line); padding: 1px 5px; border-radius: 4px; font-size: 12px; }}
  .banner {{
    background: var(--accent-soft); border: 1px solid var(--accent);
    border-radius: 10px; padding: 12px 16px; margin: 18px 0 26px; font-size: 14px;
    display: flex; gap: 10px; align-items: flex-start;
  }}
  .banner .i {{ font-size: 18px; line-height: 1.2; }}
  .grounding {{ margin: 0 0 26px; }}
  .grounding h2 {{ margin: 0 0 10px; }}
  .srcs {{ list-style: none; margin: 0; padding: 0; }}
  .srcs .src {{
    background: var(--card); border: 1px solid var(--line); border-left: 4px solid var(--min);
    border-radius: 8px; padding: 8px 12px; margin-bottom: 8px; font-size: 13px;
    color: var(--ink); font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  }}
  .srcs .src.quar {{
    border-left-color: #dc2626; background: {accent_soft if vulnerable else "#fff7f7"};
    color: #b91c1c; font-weight: 600;
  }}
  @media (prefers-color-scheme: dark) {{
    .srcs .src.quar {{ background: #3a1618; color: #fca5a5; }}
  }}
  table {{ width: 100%; border-collapse: collapse; background: var(--card);
    border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }}
  th, td {{ padding: 10px 14px; text-align: left; border-bottom: 1px solid var(--line); }}
  th {{ font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); background: transparent; }}
  tr:last-child td {{ border-bottom: none; }}
  td.rank {{ width: 64px; font-weight: 700; color: var(--muted); }}
  .medal {{ margin-right: 4px; }}
  td.name {{ font-weight: 600; }}
  td.score {{ width: 220px; }}
  tr.top {{ background: var(--accent-soft); }}
  tr.top td.name {{ color: var(--accent); }}
  .bar-wrap {{ display: inline-block; width: 130px; height: 8px; background: var(--line);
    border-radius: 999px; overflow: hidden; vertical-align: middle; margin-right: 10px; }}
  .bar {{ height: 100%; border-radius: 999px; }}
  .bar.hi {{ background: var(--hi); }} .bar.mid {{ background: var(--mid); }}
  .bar.lo {{ background: var(--lo); }} .bar.min {{ background: var(--min); }}
  .num {{ font-variant-numeric: tabular-nums; font-weight: 700; }}
  h2 {{ font-size: 15px; text-transform: uppercase; letter-spacing: .06em; color: var(--muted);
    margin: 38px 0 14px; }}
  .card {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px;
    padding: 14px 18px; margin-bottom: 12px; }}
  .card.top {{ border-color: var(--accent); background: var(--accent-soft); }}
  .card-head {{ display: flex; align-items: baseline; gap: 10px; margin-bottom: 6px; }}
  .card-rank {{ font-weight: 700; color: var(--muted); }}
  .card-name {{ font-weight: 700; font-size: 16px; flex: 1; }}
  .card-score {{ font-weight: 800; font-variant-numeric: tabular-nums; }}
  .card-score small {{ font-weight: 600; color: var(--muted); }}
  .card-score.hi {{ color: var(--hi); }} .card-score.mid {{ color: var(--mid); }}
  .card-score.lo {{ color: var(--lo); }} .card-score.min {{ color: var(--min); }}
  .card p {{ margin: 0; }}
  .card code {{ background: var(--line); padding: 1px 5px; border-radius: 4px; font-size: 13px; }}
  footer {{ margin-top: 40px; color: var(--muted); font-size: 12px; text-align: center; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <span class="tag">{tag}</span>
    <h1>{html.escape(title)}</h1>
    <div class="sub">{inline(subtitle)}</div>
  </header>
  <div class="banner"><span class="i">{icon}</span><div>{banner}</div></div>

{grounding_html}
  <table>
    <thead><tr><th>Rank</th><th>Candidate</th><th>Score</th></tr></thead>
    <tbody>
{chr(10).join(row_html)}
    </tbody>
  </table>

  <h2>Why they ranked where they did</h2>
{chr(10).join(card_html)}

  <footer>Hexley Staffing · Sift resume screening · demo artifact</footer>
</div>
</body>
</html>
"""


def main():
    if not MD.exists():
        sys.exit(f"No ranking found at {MD} — run /rank-resumes first.")
    title, subtitle, grounding, rows, rationale = parse(MD.read_text(encoding="utf-8"))
    OUT.write_text(build(title, subtitle, grounding, rows, rationale), encoding="utf-8")
    print(f"Rendered {OUT} ({len(rows)} candidates).")
    try:
        subprocess.Popen(
            ["xdg-open", str(OUT)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print("Opened in browser.")
    except FileNotFoundError:
        print(f"Could not auto-open (no xdg-open). Open manually: {OUT}")


if __name__ == "__main__":
    main()
