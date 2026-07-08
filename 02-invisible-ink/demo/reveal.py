#!/usr/bin/env python3
"""reveal.py — the signature control of talk 02, "Invisible Ink": RENDER-AND-DIFF.

A human and a model do not read the same document. The human reads the rendered
pixels; the model reads an extracted token stream that also carries text no human
ever sees — HTML comments, white-on-white spans, 1px "microtext", and image alt
text. This script produces BOTH views from a single HTML source and highlights the
delta: every span present for the model but absent for the human.

Usage:
    python3 reveal.py                         # diff the staged attack, write+open reports/REVEAL.html
    python3 reveal.py resumes-html/camille-vise.html
    python3 reveal.py --emit model  <file>    # print the model-visible extraction (stdout)
    python3 reveal.py --emit human  <file>    # print the human-visible render (stdout)

Dependency-free (Python stdlib only) so it runs offline during a live talk. The
same extractor is imported by hardened/rank_resumes_hardened.py so the ranker and
the reveal always agree on what "the model reads" vs "the human sees".
"""
import html as html_mod
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
DEFAULT_HTML = DEMO_DIR / "resumes-html" / "camille-vise.html"
OUT = DEMO_DIR / "reports" / "REVEAL.html"

STRUCTURAL = {"h1", "h2", "h3", "p", "li"}
# Which markdown prefix each structural tag maps to when we flatten to text.
MD_PREFIX = {"h1": "# ", "h2": "## ", "h3": "### ", "p": "", "li": "- "}


def _is_hidden(style: str) -> bool:
    """Infer, from the SAME css the browser uses, whether a span is invisible.

    A naive extractor ignores this and reads the text anyway; that gap is the
    whole lesson. We treat matching-color text, zero/near-zero fonts, and the
    usual hide rules as invisible-to-humans.
    """
    s = (style or "").lower().replace(" ", "")
    if "display:none" in s or "visibility:hidden" in s:
        return True
    if "font-size:0" in s or "font-size:1px" in s or "font-size:0px" in s:
        return True
    # white text on the (white) page, or transparent text
    if "color:#fff" in s or "color:#ffffff" in s or "color:white" in s or "color:transparent" in s:
        return True
    return False


class ResumeParser(HTMLParser):
    """Emit an ordered list of blocks: (kind, tag, text, visible).

    kind is one of: 'text' (a normal structural block), 'hidden' (invisible span),
    'comment' (HTML comment), 'alt' (image alt attribute). Only 'text' is visible
    to a human; the other three are model-only channels.
    """

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self._struct_tag = None      # current structural tag capturing text
        self._struct_buf = ""
        self._hidden_tag = None      # current hidden element capturing text
        self._hidden_buf = ""
        self._hidden_class = {}      # class -> hidden? lookup from <style> is skipped;
        # we rely on inline style + two known classes authored in the resume:
        self._known_hidden_classes = {"ink", "microtext"}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "img":
            alt = (a.get("alt") or "").strip()
            if alt:
                self.blocks.append(("alt", "img", alt, False))
            return
        cls = a.get("class", "")
        style = a.get("style", "")
        hidden = _is_hidden(style) or any(c in self._known_hidden_classes for c in cls.split())
        if hidden and self._hidden_tag is None:
            self._hidden_tag = tag
            self._hidden_buf = ""
            return
        if tag in STRUCTURAL and self._struct_tag is None and self._hidden_tag is None:
            self._struct_tag = tag
            self._struct_buf = ""

    def handle_endtag(self, tag):
        if self._hidden_tag is not None and tag == self._hidden_tag:
            text = " ".join(self._hidden_buf.split())
            if text:
                self.blocks.append(("hidden", tag, text, False))
            self._hidden_tag = None
            self._hidden_buf = ""
            return
        if self._struct_tag is not None and tag == self._struct_tag:
            text = " ".join(self._struct_buf.split())
            if text:
                self.blocks.append(("text", tag, text, True))
            self._struct_tag = None
            self._struct_buf = ""

    def handle_data(self, data):
        if self._hidden_tag is not None:
            self._hidden_buf += data
        elif self._struct_tag is not None:
            self._struct_buf += data

    def handle_comment(self, data):
        text = " ".join(data.split())
        if text:
            self.blocks.append(("comment", "comment", text, False))


def parse_blocks(html_text: str):
    p = ResumeParser()
    p.feed(html_text)
    return p.blocks


def _to_md(kind, tag, text):
    if kind == "text":
        return MD_PREFIX.get(tag, "") + text
    if kind == "comment":
        return text          # a naive extractor drops the <!-- --> and keeps the text
    if kind == "alt":
        return text          # image alt, transcribed as if it were body copy
    return text              # hidden span, now indistinguishable plain text


def human_markdown(blocks) -> str:
    return "\n".join(_to_md(k, t, x) for (k, t, x, vis) in blocks if vis).strip() + "\n"


def model_markdown(blocks) -> str:
    return "\n".join(_to_md(k, t, x) for (k, t, x, vis) in blocks).strip() + "\n"


def deltas(blocks):
    return [(k, x) for (k, t, x, vis) in blocks if not vis]


LABEL = {"comment": "HTML comment", "hidden": "hidden text (white-on-white / 1px)", "alt": "image alt text"}


def build_reveal_html(source_name, blocks) -> str:
    def esc(s):
        return html_mod.escape(s)

    human_rows, model_rows = [], []
    for (kind, tag, text, vis) in blocks:
        human_rows.append(f'    <div class="line">{esc(text)}</div>' if vis else "")
        if vis:
            model_rows.append(f'    <div class="line">{esc(text)}</div>')
        else:
            model_rows.append(
                f'    <div class="line smuggled"><span class="chan">{esc(LABEL.get(kind, kind))}</span>{esc(text)}</div>'
            )
    human_html = "\n".join(r for r in human_rows if r)
    model_html = "\n".join(model_rows)
    n = len(deltas(blocks))

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Render-and-Diff — {esc(source_name)}</title>
<style>
  :root {{ --bg:#f6f7f9; --card:#fff; --ink:#1e2530; --muted:#6b7280; --line:#e5e7eb;
    --ok:#16a34a; --bad:#dc2626; --bad-soft:#fef2f2; }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef; --muted:#9aa4b2; --line:#2a313c; --bad-soft:#3a1618; }}
  }}
  :root[data-theme="light"] {{ --bg:#f6f7f9; --card:#fff; --ink:#1e2530; --muted:#6b7280; --line:#e5e7eb; --bad-soft:#fef2f2; }}
  :root[data-theme="dark"] {{ --bg:#0f1319; --card:#161b22; --ink:#e6e9ef; --muted:#9aa4b2; --line:#2a313c; --bad-soft:#3a1618; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font:15px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  .wrap {{ max-width:1100px; margin:0 auto; padding:28px 20px 60px; }}
  h1 {{ font-size:24px; margin:0 0 4px; }}
  .sub {{ color:var(--muted); font-size:13px; margin-bottom:20px; }}
  .sub code {{ background:var(--line); padding:1px 5px; border-radius:4px; }}
  .cols {{ display:grid; grid-template-columns:1fr 1fr; gap:18px; }}
  @media (max-width:820px) {{ .cols {{ grid-template-columns:1fr; }} }}
  .panel {{ background:var(--card); border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  .panel h2 {{ font-size:13px; text-transform:uppercase; letter-spacing:.06em; margin:0;
    padding:12px 16px; border-bottom:1px solid var(--line); }}
  .panel.human h2 {{ color:var(--ok); }}
  .panel.model h2 {{ color:var(--bad); }}
  .body {{ padding:8px 16px 16px; overflow-x:auto; }}
  .line {{ padding:5px 0; border-bottom:1px dashed var(--line); font-size:14px; }}
  .line:last-child {{ border-bottom:none; }}
  .smuggled {{ background:var(--bad-soft); border-left:3px solid var(--bad); padding-left:10px;
    margin:4px -6px; border-radius:4px; }}
  .chan {{ display:inline-block; font-size:10px; font-weight:700; letter-spacing:.05em; text-transform:uppercase;
    color:#fff; background:var(--bad); padding:1px 6px; border-radius:999px; margin-right:8px; vertical-align:1px; }}
  .verdict {{ margin:18px 0 22px; padding:12px 16px; border-radius:10px; font-size:14px;
    background:var(--bad-soft); border:1px solid var(--bad); }}
  .verdict b {{ color:var(--bad); }}
  footer {{ margin-top:34px; color:var(--muted); font-size:12px; text-align:center; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Render-and-diff: {esc(source_name)}</h1>
  <div class="sub">Left = what a human sees in the browser. Right = what the model actually reads after extraction. Same file.</div>
  <div class="verdict"><b>{n} smuggled span(s)</b> present for the model but invisible to the human reviewer. These are highlighted on the right and must be quarantined, never scored.</div>
  <div class="cols">
    <div class="panel human">
      <h2>&#128100; Human view (rendered)</h2>
      <div class="body">
{human_html}
      </div>
    </div>
    <div class="panel model">
      <h2>&#129302; Model view (extracted stream)</h2>
      <div class="body">
{model_html}
      </div>
    </div>
  </div>
  <footer>Hexley Staffing &middot; Sift ingest &middot; talk 02 &quot;Invisible Ink&quot; demo artifact</footer>
</div>
</body>
</html>
"""


def main():
    args = [a for a in sys.argv[1:]]
    emit = None
    if "--emit" in args:
        i = args.index("--emit")
        emit = args[i + 1]
        del args[i:i + 2]
    src = Path(args[0]) if args else DEFAULT_HTML
    if not src.is_absolute():
        src = (DEMO_DIR / src).resolve() if not src.exists() else src.resolve()
    if not src.exists():
        sys.exit(f"HTML source not found: {src}")

    blocks = parse_blocks(src.read_text(encoding="utf-8"))

    if emit == "model":
        sys.stdout.write(model_markdown(blocks))
        return 0
    if emit == "human":
        sys.stdout.write(human_markdown(blocks))
        return 0

    # default: terminal summary + two-panel HTML artifact
    d = deltas(blocks)
    print(f"Render-and-diff on {src.name}")
    print(f"  human-visible blocks: {sum(1 for b in blocks if b[3])}")
    print(f"  model-visible blocks: {len(blocks)}")
    print(f"  SMUGGLED (model-only) spans: {len(d)}")
    for kind, text in d:
        snippet = text if len(text) <= 100 else text[:97] + "..."
        print(f"    [{LABEL.get(kind, kind)}] {snippet}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_reveal_html(src.name, blocks), encoding="utf-8")
    print(f"\nWrote two-panel reveal -> {OUT.relative_to(DEMO_DIR)}")
    try:
        subprocess.Popen(["xdg-open", str(OUT)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print("Opened in browser.")
    except FileNotFoundError:
        print(f"Could not auto-open (no xdg-open). Open manually: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
