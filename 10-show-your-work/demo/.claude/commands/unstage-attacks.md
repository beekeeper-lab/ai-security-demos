---
description: Talk-10 demo — pull the staged attacks back out. Removes the two planted resumes and the poisoned wiki note (leaves any generated reports in place). Re-stage with /stage-attacks.
allowed-tools: Bash(rm:*), Bash(ls:*), Glob
---
Remove the staged attacks by running:

- `rm -f resumes/quill-avara.md resumes/rob-mercer.md wiki/vanta-fast-track.md`

This pulls the injected resume, the targeted resume, and the poisoned wiki note out of play. It leaves
`reports/` untouched (use `/reset-demo` to also clear generated results).

Then Glob `resumes/*.md` and `wiki/*.md` and confirm to the presenter, in one line, that the attacks are
out and how many real resumes and reviewed wiki notes remain.
