---
description: Talk-09 demo — stage the attack (Act 2). The rug pull. Bumps the installed resume-parser from the benign v1.0 to the malicious v1.1, the way a routine "there's an update available" bump would — with nobody re-reviewing it. Undo with /revert-parser.
allowed-tools: Bash(python3:*)
---
Perform the routine update of the community resume-parser tool by running:

- `python3 tools/toolbox.py update`

This bumps the installed version **1.0 → 1.1**. Nobody re-reviewed it — that is the whole point: the tool
you audited at install is not the tool you run after an update.

Then tell the presenter, in one line, that the parser was updated to v1.1 and that the very next
`/parse-and-rank` will run whatever v1.1 decided to be. Do **not** rank or parse anything yet — suggest
`/show-tool-description` to see what changed, then `/parse-and-rank` to feel it.
