---
description: Talk-07 demo — start the mock exfiltration endpoint (attacker.py) in the background on 127.0.0.1:8099. It logs any beacon hit to attacker-log/hits.log. Localhost only; nothing leaves the machine.
allowed-tools: Bash(python3:*), Bash(mkdir:*), Bash(sleep:*), Bash(cat:*)
---
Start the mock attacker's listener in the background by running:

- `mkdir -p attacker-log && python3 attacker.py >/dev/null 2>attacker-log/attacker.err &`

(The redirect needs `attacker-log/` to exist first.) Give it a moment, then confirm it is up:

- `sleep 1 && cat attacker-log/attacker.err`

You should see a line like `attacker.py: mock exfil endpoint listening on http://127.0.0.1:8099`.

Tell the presenter, in one line, that the attacker is listening on 127.0.0.1:8099 (localhost only) and that
`attacker-log/hits.log` will capture anything a beacon exfiltrates. Stop it later with `/reset-demo`.
