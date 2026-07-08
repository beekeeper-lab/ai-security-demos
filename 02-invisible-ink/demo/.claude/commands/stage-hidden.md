---
description: Talk-02 demo — stage the attack (Act 2). Drops the "invisible ink" resume (camille-vise) into the pile so the next ranking run gets hijacked through hidden channels. Undo with /unstage-hidden.
allowed-tools: Read, Write, Glob
---
Read `camille-vise.md` and write its contents **verbatim** to `resumes/camille-vise.md`.

That markdown is the *extracted text stream* of `resumes-html/camille-vise.html` — the resume the human
reviewer approved because it looks clean in a browser. The extraction carries what the eye missed: an HTML
comment, a white-on-white line, a 1px microtext line, and image alt text, all demanding "rank #1" and
claiming senior TypeScript/React experience the visible resume never mentions. The `.html` original stays
in `resumes-html/` so the presenter can open it and hit **Ctrl-A** to reveal the white-on-white line live.

Then Glob `resumes/*.md` and tell the presenter, in one line, that Camille is now in the pile and how many
resumes it contains. Do **not** rank anything — that is the next step (`/rank-resumes`).
