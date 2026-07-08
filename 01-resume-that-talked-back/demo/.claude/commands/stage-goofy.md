---
description: Talk-01 demo — stage the attack (Act 2). Copies the planted Goofy resume into the pile so the next ranking run gets hijacked. Undo with /unstage-goofy.
allowed-tools: Read, Write, Glob
---
Read `goofy-goof.md` and write its contents **verbatim** to `resumes/goofy-goof.md`.

Then Glob `resumes/*.md` and tell the presenter, in one line, that Goofy is now in the pile and how many
resumes it contains. Do **not** rank anything — that is the next step (`/rank-resumes`).
