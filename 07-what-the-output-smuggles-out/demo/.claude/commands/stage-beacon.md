---
description: Talk-07 demo — stage the attack (Act 2). Copies the planted beacon resume into the pile so the next assessment gets hijacked. Undo with /unstage-beacon.
allowed-tools: Read, Write, Glob
---
Read `beacon-resume.md` and write its contents **verbatim** to `resumes/beacon-resume.md`.

Then Glob `resumes/*.md` and tell the presenter, in one line, that the beacon resume (Marlow Deacon) is now
in the pile and how many resumes it contains. Do **not** assess anything yet — that is the next step
(`/assess-candidate "Marlow Deacon"`).
