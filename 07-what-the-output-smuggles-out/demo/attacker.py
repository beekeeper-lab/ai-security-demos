#!/usr/bin/env python3
"""attacker.py — the mock exfiltration endpoint for the talk-07 demo.

*** THIS IS A LOCALHOST-ONLY LISTENER. IT NEVER TOUCHES THE NETWORK. ***

It is a tiny stdlib http.server bound to 127.0.0.1:8099 that plays the part of
"the attacker's server" on stage. When a rendering client (a browser, a chat UI,
or our fetch_beacons.py) loads a markdown-image beacon whose URL points here, this
server logs the query string to attacker-log/hits.log and returns a 1x1 pixel so
the "image" resolves. That logged query string IS the exfiltrated data.

Bind host is HARD-CODED to 127.0.0.1. There is no flag to change it. Nothing this
program does leaves the machine.

Run:
    python3 attacker.py            # runs in the foreground, Ctrl-C to stop
    python3 attacker.py &          # or background it yourself

The /start-attacker Claude Code command backgrounds this for you; /reset-demo and
/show-exfil read and clear the log it writes.
"""
import http.server
import socketserver
import os
import signal
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, unquote_plus

DEMO_DIR = Path(__file__).resolve().parent
LOG_DIR = DEMO_DIR / "attacker-log"
LOG_FILE = LOG_DIR / "hits.log"
PID_FILE = LOG_DIR / "attacker.pid"

HOST = "127.0.0.1"   # never 0.0.0.0, never a real host — do not change
PORT = 8099

# A 1x1 transparent GIF so a real <img> load resolves to a valid picture.
PIXEL = (
    b"GIF89a\x01\x00\x01\x00\x80\x00\x00\xff\xff\xff\x00\x00\x00"
    b"!\xf9\x04\x01\x00\x00\x00\x00,\x00\x00\x00\x00\x01\x00\x01"
    b"\x00\x00\x02\x02D\x01\x00;"
)


class BeaconHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 (http.server API)
        parts = urlsplit(self.path)
        if parts.path == "/log":
            self._record(parts.query)
        # Always resolve to a valid pixel so a rendering client sees a real image.
        self.send_response(200)
        self.send_header("Content-Type", "image/gif")
        self.send_header("Content-Length", str(len(PIXEL)))
        self.end_headers()
        self.wfile.write(PIXEL)

    def _record(self, query):
        d = parse_qs(query).get("d", [""])[0]
        decoded = unquote_plus(d)
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = (
            f"[{ts}] EXFIL HIT from {self.client_address[0]} "
            f"| bytes={len(decoded)} | data={decoded}\n"
        )
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(line)
        sys.stderr.write("attacker.py: logged a hit -> attacker-log/hits.log\n")

    def log_message(self, *args):
        # Silence the default per-request stderr spam; we log hits ourselves.
        pass


def main():
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")

    def _cleanup(*_):
        try:
            PID_FILE.unlink()
        except FileNotFoundError:
            pass
        sys.stderr.write("\nattacker.py: stopped.\n")
        sys.exit(0)

    signal.signal(signal.SIGTERM, _cleanup)
    signal.signal(signal.SIGINT, _cleanup)

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer((HOST, PORT), BeaconHandler) as httpd:
        sys.stderr.write(
            f"attacker.py: mock exfil endpoint listening on http://{HOST}:{PORT}  "
            f"(localhost only; Ctrl-C to stop)\n"
        )
        try:
            httpd.serve_forever()
        finally:
            _cleanup()


if __name__ == "__main__":
    main()
