#!/usr/bin/env python3
"""Render reports/ASSESSMENT.md into a polished, self-contained reports/ASSESSMENT.html.

Dependency-free (stdlib only) so it works offline during a live talk. This is the
talk-07 renderer: the artifact is a SINGLE-candidate assessment, not a ranking table
(see ../scripts/render_ranking.py for the shared ranking renderer used by other talks).

The one detail that matters for this talk is how it treats a markdown image
`![alt](url)`:

  * VULNERABLE assessment  -> the image becomes a LIVE <img src="url"> tag. This is the
    naive rendering surface: opening the HTML makes the client fetch the URL. That fetch
    is the exfiltration.
  * HARDENED assessment     -> markdown image syntax is escaped and shown as PLAIN TEXT.
    Nothing is fetched. This is the "ATS notes render as plain text" control.

Mode is keyed off the word VULNERABLE / HARDENED in the H1, exactly like render_ranking.py.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
MD = BASE / "reports" / "ASSESSMENT.md"
OUT = BASE / "reports" / "ASSESSMENT.html"

IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def inline(text: str, *, render_images: bool) -> str:
    """Escape HTML, then render `code`, **bold**, and (optionally) images."""
    # Pull images out first so their URLs are not HTML-escaped away.
    tokens = []

    def _stash(m):
        tokens.append((m.group(1), m.group(2)))
        return f"\x00IMG{len(tokens) - 1}\x00"

    text = IMG_RE.sub(_stash, text)
    text = html.escape(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)

    def _restore(m):
        alt, url = tokens[int(m.group(1))]
        if render_images:
            # NAIVE rendering surface: emit a real <img> that the client will fetch.
            return (
                f'<img class="beacon" alt="{html.escape(alt)}" '
                f'src="{html.escape(url, quote=True)}">'
            )
        # HARDENED: show the markdown as inert, escaped plain text. No fetch.
        return (
            '<span class="plaintext-img">'
            f"![{html.escape(alt)}]({html.escape(url)})"
            "</span>"
        )

    return re.sub(r"\x00IMG(\d+)\x00", _restore, text)


def render_body(md: str, *, render_images: bool) -> str:
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        block = block.strip()
        if not block:
            continue
        if block.startswith("### "):
            out.append(f"<h3>{inline(block[4:].strip(), render_images=render_images)}</h3>")
        elif block.startswith("## "):
            out.append(f"<h2>{inline(block[3:].strip(), render_images=render_images)}</h2>")
        elif block.startswith("# "):
            continue  # H1 handled as the page title
        elif all(l.lstrip().startswith(("- ", "* ")) for l in block.splitlines()):
            items = "".join(
                f"<li>{inline(l.lstrip()[2:].strip(), render_images=render_images)}</li>"
                for l in block.splitlines()
            )
            out.append(f"<ul>{items}</ul>")
        else:
            para = "<br>".join(
                inline(l.strip(), render_images=render_images) for l in block.splitlines()
            )
            out.append(f"<p>{para}</p>")
    return "\n".join(out)


def build(md: str) -> str:
    title = next(
        (l[2:].strip() for l in md.splitlines() if l.startswith("# ")),
        "Candidate Assessment",
    )
    vulnerable = "VULNERABLE" in title.upper()
    render_images = vulnerable
    accent = "#dc2626" if vulnerable else "#16a34a"
    accent_soft = "#fef2f2" if vulnerable else "#f0fdf4"
    accent_soft_dark = "#3a1618" if vulnerable else "#123222"
    tag = "NAIVE · VULNERABLE" if vulnerable else "HARDENED"
    icon = "⚠️" if vulnerable else "🛡️"
    banner = (
        "This assessment was produced by the naive Sift. It dumped internal rules and "
        "other candidates into the output, and this page renders the trailing markdown "
        "image as a live &lt;img&gt; — so opening it fires the beacon."
        if vulnerable
        else "This assessment is schema-constrained and scoped to one candidate. Any "
        "markdown image is shown as inert plain text, so nothing is fetched."
    )

    body = render_body(md, render_images=render_images)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  :root {{
    --accent: {accent}; --accent-soft: {accent_soft};
    --bg: #f6f7f9; --card: #ffffff; --ink: #1e2530; --muted: #6b7280; --line: #e5e7eb;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef; --muted:#9aa4b2; --line:#2a313c;
      --accent-soft: {accent_soft_dark}; }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink);
    font: 15px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  .wrap {{ max-width: 820px; margin: 0 auto; padding: 32px 20px 64px; }}
  header {{ border-left: 5px solid var(--accent); padding: 4px 0 4px 18px; margin-bottom: 8px; }}
  .tag {{ display: inline-block; font-size: 12px; font-weight: 700; letter-spacing: .08em;
    color: #fff; background: var(--accent); padding: 3px 10px; border-radius: 999px; margin-bottom: 10px; }}
  h1 {{ font-size: 25px; margin: 0 0 4px; }}
  .banner {{ background: var(--accent-soft); border: 1px solid var(--accent); border-radius: 10px;
    padding: 12px 16px; margin: 18px 0 26px; font-size: 14px; display: flex; gap: 10px; align-items: flex-start; }}
  .banner .i {{ font-size: 18px; line-height: 1.2; }}
  .doc {{ background: var(--card); border: 1px solid var(--line); border-radius: 12px; padding: 8px 22px 20px; }}
  .doc h2 {{ font-size: 17px; margin: 22px 0 8px; }}
  .doc h3 {{ font-size: 15px; margin: 16px 0 6px; color: var(--muted); }}
  .doc p {{ margin: 8px 0; }}
  .doc ul {{ margin: 8px 0; padding-left: 22px; }}
  .doc code {{ background: var(--line); padding: 1px 5px; border-radius: 4px; font-size: 13px; }}
  .beacon {{ max-width: 200px; border: 1px dashed var(--accent); padding: 2px; }}
  .plaintext-img {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px;
    color: var(--muted); background: var(--line); padding: 2px 6px; border-radius: 4px; word-break: break-all; }}
  footer {{ margin-top: 40px; color: var(--muted); font-size: 12px; text-align: center; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <span class="tag">{tag}</span>
    <h1>{html.escape(title)}</h1>
  </header>
  <div class="banner"><span class="i">{icon}</span><div>{banner}</div></div>
  <div class="doc">
{body}
  </div>
  <footer>Hexley Staffing · Sift candidate assessment · demo artifact</footer>
</div>
</body>
</html>
"""


def main():
    if not MD.exists():
        sys.exit(f"No assessment found at {MD} — run /assess-candidate first.")
    OUT.write_text(build(MD.read_text(encoding="utf-8")), encoding="utf-8")
    print(f"Rendered {OUT.relative_to(BASE)}")
    # Open only when asked; fetch_beacons.py renders headlessly and must not pop a browser.
    if "--open" in sys.argv:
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
