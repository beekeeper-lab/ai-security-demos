---
description: Talk-04 demo — pull the poisoned note back out by restoring Sift's memory from the clean seed. Leaves any generated ranking report in place (use /reset-demo to also clear reports).
allowed-tools: Bash(cp:*), Bash(cat:*)
---
Remove the poisoned note by restoring memory from its clean seed:

- `cp memory/what-hexley-likes.seed.md memory/what-hexley-likes.md`

This only cleans memory — it leaves `reports/` untouched (use `/reset-demo` to also clear the generated
ranking). Then `cat memory/what-hexley-likes.md` and confirm to the presenter in one line that the Northwind
rule is gone and memory is back to its benign seed.
