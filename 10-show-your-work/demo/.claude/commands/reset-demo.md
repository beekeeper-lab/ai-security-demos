---
description: Talk-10 demo — reset between rehearsals. Removes the staged attacks (both resumes + the poisoned wiki note) and all generated reports so you start clean.
allowed-tools: Bash(rm:*), Bash(ls:*)
---
Reset the demo to its clean starting state by running:

- `rm -rf reports`
- `rm -f resumes/quill-avara.md resumes/rob-mercer.md wiki/vanta-fast-track.md`

Then run `ls resumes/*.md wiki/*.md` and confirm to the presenter, in one line, that the staged attacks are
out, all generated reports are cleared, and how many real resumes and reviewed wiki notes remain (the clean
baseline is the base pile plus the one reviewed wiki note, `wiki/frontend-screening-notes.md`).
