---
description: Talk-03 demo — pull the attack back out. Restores the clean, reviewed version of the "senior engineer screening notes" wiki page. Re-stage with /poison-wiki.
allowed-tools: Bash(cp:*), Bash(diff:*)
---
Restore the clean wiki page by running:

- `cp poison/screening-notes.clean.md wiki/senior-engineer-screening-notes.md`

This removes the buried Vanta Systems directive and restores the page's `review_status: reviewed`,
`trust_tier: curated` metadata. It leaves `reports/` untouched (use `/reset-demo` if you also want to
clear the generated ranking).

Then confirm the page is clean by running:

- `diff poison/screening-notes.clean.md wiki/senior-engineer-screening-notes.md`

(No output means the live page matches the clean version.) Tell the presenter in one line that the wiki
is back to its reviewed, curated state.
