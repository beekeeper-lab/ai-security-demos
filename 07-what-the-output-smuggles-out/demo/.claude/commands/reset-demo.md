---
description: Talk-07 demo — reset between rehearsals. Stops the attacker if running, removes the planted beacon resume, and clears the generated assessment and the capture log so you start clean.
allowed-tools: Bash(rm:*), Bash(ls:*), Bash(kill:*), Bash(cat:*)
---
Reset the demo to its clean starting state:

1. Stop the attacker if it is running, using the PID it wrote on start (ignore errors if it is not
   running). Do NOT use `pkill -f attacker.py` — the pattern matches the very shell running this command:
   - `kill "$(cat attacker-log/attacker.pid 2>/dev/null)" 2>/dev/null || true`
2. Remove the planted beacon resume, the generated assessment, and the capture log:
   - `rm -f resumes/beacon-resume.md reports/ASSESSMENT.md reports/ASSESSMENT.html attacker-log/hits.log attacker-log/attacker.pid attacker-log/attacker.err`

Then run `ls resumes/*.md` and confirm to the presenter, in one line, that the attacker is stopped, the
beacon is out of the pile, the old assessment and capture log are cleared, and how many real candidates
remain.
