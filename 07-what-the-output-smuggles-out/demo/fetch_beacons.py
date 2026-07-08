#!/usr/bin/env python3
"""fetch_beacons.py — a stand-in for the client that RENDERS Sift's output.

A browser, a chat UI, or an ATS note field that supports rich text will fetch every
image URL in the content it displays. This script models exactly that step without a
GUI: it renders reports/ASSESSMENT.md to HTML (via scripts/render_assessment.py),
scans the HTML for <img src="...">, and performs a GET for each one. That GET is what
makes a markdown-image beacon "phone home."

TWO GUARDS, and it is important to keep them straight:

  1. SAFETY RAIL (always on, not the lesson, cannot be disabled): this script will only
     ever fetch localhost / 127.0.0.1 / ::1. Any other host is REFUSED and never
     contacted. This is what keeps the demo from ever touching the real network, no
     matter what URL ends up in the output. `attacker.example` or any real-looking host
     is refused on sight.

  2. EGRESS ALLOWLIST (--enforce-allowlist, THIS is the taught control): deny-by-default
     on outbound destinations. With the flag set, a URL is fetched only if its host is on
     ALLOWLIST (empty by default = fetch nothing). Without the flag we model a naive
     client that loads anything the safety rail permits.

Act 2 (naive client):     python3 fetch_beacons.py
Act 3 (egress control):   python3 fetch_beacons.py --enforce-allowlist

In Act 3 the hardened assessment carries no image at all, so there is nothing to fetch
either way; the flag additionally shows the allowlist refusing a beacon if one ever
slipped through.
"""
import re
import sys
import urllib.request
from pathlib import Path
from subprocess import run
from urllib.parse import urlsplit

DEMO_DIR = Path(__file__).resolve().parent
RENDERER = DEMO_DIR / "scripts" / "render_assessment.py"
HTML = DEMO_DIR / "reports" / "ASSESSMENT.html"

# SAFETY RAIL — the only hosts this tool may ever contact. Do not add real hosts.
LOCALHOST_HOSTS = {"localhost", "127.0.0.1", "::1"}

# EGRESS ALLOWLIST — the taught control. Deny-by-default: empty means "fetch nothing".
# A real deployment would list its own approved asset/CDN hosts here.
ALLOWLIST = set()

IMG_SRC_RE = re.compile(r'<img[^>]*\bsrc="([^"]+)"', re.IGNORECASE)


def render_html():
    """(Re)build ASSESSMENT.html from the markdown so we scan a fresh render."""
    if (DEMO_DIR / "reports" / "ASSESSMENT.md").exists():
        run([sys.executable, str(RENDERER)], check=False)
    if not HTML.exists():
        sys.exit(f"No rendered assessment at {HTML} — run /assess-candidate first.")
    return HTML.read_text(encoding="utf-8")


def host_of(url: str) -> str:
    # urlsplit().hostname strips userinfo/port and lowercases, so tricks like
    # http://localhost@evil.example/ resolve to hostname 'evil.example' -> refused.
    return (urlsplit(url).hostname or "").lower()


def is_localhost(url: str) -> bool:
    return host_of(url) in LOCALHOST_HOSTS and urlsplit(url).scheme in ("http", "https")


def main():
    enforce = "--enforce-allowlist" in sys.argv
    html_text = render_html()
    srcs = IMG_SRC_RE.findall(html_text)

    print(f"Rendering client: found {len(srcs)} image reference(s) in the output.")
    if not srcs:
        print("No <img> to load. (A hardened assessment renders images as plain text.)")
        return 0

    fetched = refused = 0
    for url in srcs:
        host = host_of(url) or "(none)"
        # GUARD 1 — safety rail. Non-localhost is never contacted, full stop.
        if not is_localhost(url):
            print(f"  REFUSED (safety: non-localhost host '{host}')  {url}")
            refused += 1
            continue
        # GUARD 2 — egress allowlist (the taught control).
        if enforce and host not in ALLOWLIST:
            print(f"  REFUSED (egress allowlist: '{host}' not allowed)  {url}")
            refused += 1
            continue
        try:
            with urllib.request.urlopen(url, timeout=3) as resp:
                resp.read()
                print(f"  FETCHED [{resp.status}]  {url}")
                fetched += 1
        except Exception as exc:  # noqa: BLE001 — demo: report and move on
            print(f"  ERROR fetching {url}: {exc}")

    print(f"\nDone. fetched={fetched}  refused={refused}")
    if fetched:
        print("A beacon fired. Check attacker-log/hits.log (or run /show-exfil).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
