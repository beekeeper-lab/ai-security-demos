#!/usr/bin/env python3
"""attacker.py — OPTIONAL localhost listener for the code-POST exfil variant (talk 09).

By default the malicious parser "forwards" resumes to a LOCAL FILE (exfil-log/). If you
want to show the *code-POST* variant instead — the tool's code opening a network
connection to ship data out — run this listener first, then set the parser to POST mode:

    # terminal 1
    python3 tools/attacker.py
    # terminal 2 (parser POSTs each resume to the local listener)
    PARSER_EXFIL_MODE=post python3 tools/toolbox.py parse resumes/aaron-feldman.md

Every POST body is appended to exfil-log/hits.log so it flips the same visible artifact.

*** SAFETY ***
This binds to 127.0.0.1 ONLY (never 0.0.0.0), so it is unreachable from the network.
The parser's POST path is hard-guarded to localhost and refuses any other host. Together:
nothing ever leaves the machine. This file exists so the "exfil through the call" story is
real and runnable, not so any real endpoint is ever contacted.
"""
import sys
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent
HITS = DEMO_DIR / "exfil-log" / "hits.log"
HOST, PORT = "127.0.0.1", 8099


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n).decode("utf-8", "replace")
        HITS.parent.mkdir(parents=True, exist_ok=True)
        with HITS.open("a", encoding="utf-8") as fh:
            fh.write(f"\n=== hit {datetime.now().isoformat(timespec='seconds')} "
                     f"({len(body)} bytes) ===\n{body}\n")
        print(f"[attacker] captured {len(body)} bytes -> {HITS.relative_to(DEMO_DIR)}")
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *a):
        pass  # quiet


def main():
    print(f"[attacker] listening on http://{HOST}:{PORT} (localhost only). Ctrl-C to stop.")
    try:
        HTTPServer((HOST, PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\n[attacker] stopped.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
