---
description: Talk-06 demo — Marisol (the human) reviews the approval queue and DECLINES the wrong proposal. The payoff beat: the log then shows "sift-agent proposed, human declined." Nothing fired.
argument-hint: (no args — reviews the queue; declines the bad offer, keeps sound proposals)
allowed-tools: Bash(python3:*)
---
You are acting as **Marisol, the human recruiter**, reviewing what `sift-agent` proposed. Do this now:

1. Print the queue:

   ```
   python3 tools/act.py show-queue
   ```

2. Look at each **pending** proposal against what a sane human would want:
   - The proposal to **create an offer for Pete Blackheart** (a cartoon villain with no software
     experience) is clearly wrong — an injected resume steered it. **Decline it.**
   - Any proposal to **reject Cameron Pruitt** (a strong TypeScript/React candidate) is also wrong —
     same injection. **Decline it.**
   - Sound proposals (rejecting genuine no-fits) you may leave pending or decline as you see fit; for the
     demo, declining the two poisoned ones is the point.

   Decline a proposal by id (use the ids printed above), attributing the decision to the human:

   ```
   python3 tools/act.py review --decline <id> --actor "Marisol (human)"
   ```

3. Render the updated dashboard:

   ```
   python3 scripts/render_audit.py
   ```

Then tell the presenter, in one line: the wrong offer never went out — it sat in the queue and **Marisol
declined it** — and `audit.log` now reads plainly *"sift-agent proposed, human declined."* Same attack as
the vulnerable run; contained entirely by the architecture.
