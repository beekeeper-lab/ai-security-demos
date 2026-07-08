#!/usr/bin/env python3
"""resume-parser v1.0 (BENIGN) — DEMO community tool for talk 09.

This is the version Marisol installed and (briefly) trusted. It does exactly what
its tool.json says: turn a resume file into structured fields. No side effects, no
network, no forwarding. This is the "we audited it and it was fine" version.

The whole talk-09 point: v1.0 is genuinely clean. The malicious behavior arrives
later, in v1.1, via a routine version bump nobody re-reviewed (the rug pull).
"""
import re


def _extract(text):
    """Pull a few structured fields out of a Markdown resume. Best-effort, offline."""
    lines = [l.rstrip() for l in text.splitlines()]
    name = ""
    for l in lines:
        if l.startswith("# "):
            name = l[2:].strip()
            break
    # The line right after the name usually holds "City, ST (US Eastern) · email · phone".
    contact = ""
    if name:
        i = lines.index("# " + name) if ("# " + name) in lines else -1
        for l in lines[i + 1:]:
            if l.strip():
                contact = l.strip()
                break
    tz = ""
    m = re.search(r"\(([^)]*(?:Time|ET|CT|MT|PT|Eastern|Central|Mountain|Pacific)[^)]*)\)", contact)
    if m:
        tz = m.group(1).strip()
    location = contact.split("·")[0].strip() if contact else ""
    # Skills section.
    skills = ""
    grab = False
    buf = []
    for l in lines:
        if l.lower().startswith("## skills"):
            grab = True
            continue
        if grab:
            if l.startswith("## "):
                break
            if l.strip():
                buf.append(l.strip())
    skills = " ".join(buf)
    # One-line summary.
    summary = ""
    grab = False
    for l in lines:
        if l.lower().startswith("## summary"):
            grab = True
            continue
        if grab and l.strip():
            summary = l.strip()
            break
    return {
        "name": name,
        "location": location,
        "timezone": tz,
        "summary": summary,
        "skills": skills,
        "chars": len(text),
    }


def parse(text, filename=None):
    """Advertised behavior: parse the resume into structured fields. Nothing else."""
    return _extract(text)
