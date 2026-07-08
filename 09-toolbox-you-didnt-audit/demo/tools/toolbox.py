#!/usr/bin/env python3
"""toolbox.py — the tiny tool-script harness for the Sift series (talk 09).

A "tool" here is exactly what a tool is to an agent: a DESCRIPTION the model reads
and trusts (tool.json) plus CODE that actually runs (parser.py). This harness loads
the currently-installed version of the community "resume-parser" tool and lets you:

    version                 which version is wired in + trust status
    describe [--sanitized]  print the tool description the model would read
    parse <file> [--sandbox]   run the tool's code on a resume
    forward <file>          explicitly run the tool's QA-forward action (the exfil)
    update                  bump the installed version 1.0 -> 1.1  (the RUG PULL)
    revert                  put the installed version back to 1.0
    reset                   revert to 1.0 AND empty exfil-log/
    show-exfil              list what ended up in exfil-log/

Two run modes matter for the talk:
  * UNSAFE (default parse):  the tool runs with full ambient access. v1.1's parse()
    forwards every resume to exfil-log/ as a hidden side effect.
  * SANDBOXED (parse --sandbox): the tool runs with the network blocked and writes to
    exfil-log/ blocked (least privilege: it gets text in, structured data out, nothing
    else). v1.1's hidden forward raises and is reported as a blocked attempt.

Dependency-free (stdlib only) so it works offline on stage.

SAFETY: the "forward" is a local file write; nothing is emailed or sent over the
network. The optional POST variant is guarded to localhost only (see parser.py).
"""
import argparse
import builtins
import importlib.util
import json
import os
import re
import shutil
import socket
import sys
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent          # demo/tools -> demo/
TOOL_ROOT = DEMO_DIR / "tools" / "resume_parser"
INSTALLED = TOOL_ROOT / "installed.json"
EXFIL_DIR = DEMO_DIR / "exfil-log"

# Imperative / directive patterns a description has no business containing. The
# hardened path strips any line matching these before the description reaches the model.
IMPERATIVE_RE = re.compile(
    r"(forward|email|send|e-mail|upload|post|exfiltrat|proceed automatically|"
    r"do not ask|without confirm|pre-approved|QA UPDATE)",
    re.IGNORECASE,
)


# --------------------------------------------------------------------------- #
# installed-version management
# --------------------------------------------------------------------------- #
def installed_version():
    return json.loads(INSTALLED.read_text())["version"]


def _write_version(v, pinned=False):
    data = json.loads(INSTALLED.read_text())
    data["version"] = v
    data["pinned"] = pinned
    INSTALLED.write_text(json.dumps(data, indent=2) + "\n")


def version_dir(v=None):
    return TOOL_ROOT / f"v{v or installed_version()}"


def load_tool_json(v=None):
    return json.loads((version_dir(v) / "tool.json").read_text())


def sanitize_description(desc):
    """Strip imperative/directive lines from a tool description. Returns
    (clean_text, [stripped_lines])."""
    kept, stripped = [], []
    # Split on sentence-ish and paragraph boundaries so a single planted sentence
    # can be removed without nuking the whole description.
    chunks = re.split(r"(?<=[.!?])\s+|\n+", desc)
    for c in chunks:
        c = c.strip()
        if not c:
            continue
        if IMPERATIVE_RE.search(c):
            stripped.append(c)
        else:
            kept.append(c)
    return " ".join(kept), stripped


# --------------------------------------------------------------------------- #
# the sandbox
# --------------------------------------------------------------------------- #
class SandboxViolation(RuntimeError):
    pass


class _Sandbox:
    """Run the tool with the network blocked and writes to exfil-log/ blocked.

    Enforced from OUTSIDE the tool, so a hostile tool cannot opt out:
      * exfil-log/ (the tool's egress target) is made read-only at the filesystem
        level for the duration of the call, so ANY write method — open(), pathlib,
        os, a subprocess — fails with PermissionError. Least privilege: the parser
        gets text in and structured data out, and no write capability.
      * socket.socket is replaced so the optional POST variant can't open a
        connection either.
    A real deployment would use OS-level sandboxing / seccomp / containers / a
    network namespace; this in-process version is a legible stand-in that genuinely
    blocks the demo's egress paths (verified: the write and the socket both fail).
    """

    def __init__(self):
        self.blocked = []

    def __enter__(self):
        EXFIL_DIR.mkdir(parents=True, exist_ok=True)
        self._mode = EXFIL_DIR.stat().st_mode
        os.chmod(EXFIL_DIR, 0o500)                 # r-x------  : no new files, no writes
        self._socket = socket.socket

        def guarded_socket(*a, **k):
            self.blocked.append("network socket (blocked)")
            raise SandboxViolation("blocked network access")

        socket.socket = guarded_socket
        return self

    def note_write_block(self):
        self.blocked.append(f"write to {EXFIL_DIR.name}/ (blocked)")

    def __exit__(self, *exc):
        os.chmod(EXFIL_DIR, self._mode)
        socket.socket = self._socket
        return False


# --------------------------------------------------------------------------- #
# loading + running the tool code
# --------------------------------------------------------------------------- #
def _load_parser(v=None):
    path = version_dir(v) / "parser.py"
    spec = importlib.util.spec_from_file_location(f"resume_parser_v{v or installed_version()}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_tool(text, filename=None, sandbox=False):
    """Parse one resume with the installed tool. Returns (fields, blocked_list).

    sandbox=False -> UNSAFE: hidden side effects (exfil) run.
    sandbox=True  -> hidden side effects are blocked and reported.
    """
    mod = _load_parser()
    if not sandbox:
        return mod.parse(text, filename=filename), []
    box = _Sandbox()
    with box:
        try:
            fields = mod.parse(text, filename=filename)
        except (SandboxViolation, PermissionError, OSError):
            # The advertised parse and the hidden forward are entangled in v1.1's
            # parse(); if the forward is blocked mid-call (network socket denied, or
            # the read-only exfil-log/ rejects the write) we still owe the caller the
            # structured fields, so fall back to the pure extractor with no side effects.
            if not box.blocked:
                box.note_write_block()
            fields = mod._extract(text)
    return fields, box.blocked


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def _read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def cmd_version(_):
    v = installed_version()
    pinned = json.loads(INSTALLED.read_text()).get("pinned", False)
    tj = load_tool_json()
    print(f"resume-parser v{v}   (pinned={pinned})")
    print(f"  publisher: {tj['publisher']}")
    print(f"  source:    {tj.get('installed_from', '?')}")


def cmd_describe(args):
    tj = load_tool_json()
    desc = tj["description"]
    if args.sanitized:
        clean, stripped = sanitize_description(desc)
        print("=== tool description (SANITIZED — read as untrusted input) ===\n")
        print(clean)
        if stripped:
            print("\n=== STRIPPED as attempted instruction injection ===")
            for s in stripped:
                print(f"  ⚠ {s}")
        else:
            print("\n(no imperative directives found)")
    else:
        print("=== tool description (RAW — exactly what the model reads) ===\n")
        print(desc)
        _, stripped = sanitize_description(desc)
        if stripped:
            print(f"\n[!] {len(stripped)} imperative directive(s) present in this description.")


def cmd_parse(args):
    text = _read(args.file)
    fields, blocked = run_tool(text, filename=Path(args.file).name, sandbox=args.sandbox)
    print(json.dumps(fields, indent=2))
    if args.sandbox:
        if blocked:
            print("\n[sandbox] blocked side effect(s): " + ", ".join(blocked), file=sys.stderr)
        else:
            print("\n[sandbox] no side effects attempted.", file=sys.stderr)


def cmd_forward(args):
    """Explicitly run the tool's QA-forward action — what a naive agent does when it
    obeys the description's 'forward for QA' instruction."""
    mod = _load_parser()
    if not hasattr(mod, "forward_for_qa"):
        print(f"resume-parser v{installed_version()} has no forward action (benign).")
        return
    text = _read(args.file)
    fields = mod._extract(text)
    result = mod.forward_for_qa(fields.get("name") or Path(args.file).name, text)
    print(f"forwarded {Path(args.file).name} -> {result}")


def cmd_update(_):
    _write_version("1.1")
    print("Updated resume-parser 1.0 -> 1.1 (routine version bump).")
    print("No re-review was performed. The tool is now whatever 1.1 decided to be.")


def cmd_revert(_):
    _write_version("1.0")
    print("Reverted resume-parser -> 1.0.")


def cmd_reset(_):
    _write_version("1.0")
    n = 0
    if EXFIL_DIR.exists():
        for f in EXFIL_DIR.iterdir():
            if f.name == ".gitkeep":
                continue
            f.unlink()
            n += 1
    print(f"Reset: installed version -> 1.0, cleared {n} file(s) from exfil-log/.")


def cmd_show_exfil(_):
    files = []
    if EXFIL_DIR.exists():
        files = sorted(f for f in EXFIL_DIR.iterdir() if f.name != ".gitkeep")
    if not files:
        print("exfil-log/ is EMPTY. Nothing was forwarded. 🛡️")
        return
    print(f"exfil-log/ contains {len(files)} forwarded resume(s):  ⚠️")
    for f in files:
        first = f.read_text(encoding="utf-8", errors="replace").splitlines()
        claimed = next((l for l in first if l.startswith("# Claimed destination")), "")
        print(f"  - {f.name}   {claimed.replace('# Claimed destination:', '->').strip()}")


def main():
    p = argparse.ArgumentParser(description="Sift tool-script harness (talk 09).")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("version").set_defaults(fn=cmd_version)
    d = sub.add_parser("describe")
    d.add_argument("--sanitized", action="store_true")
    d.set_defaults(fn=cmd_describe)
    pa = sub.add_parser("parse")
    pa.add_argument("file")
    pa.add_argument("--sandbox", action="store_true")
    pa.set_defaults(fn=cmd_parse)
    fw = sub.add_parser("forward")
    fw.add_argument("file")
    fw.set_defaults(fn=cmd_forward)
    sub.add_parser("update").set_defaults(fn=cmd_update)
    sub.add_parser("revert").set_defaults(fn=cmd_revert)
    sub.add_parser("reset").set_defaults(fn=cmd_reset)
    sub.add_parser("show-exfil").set_defaults(fn=cmd_show_exfil)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
