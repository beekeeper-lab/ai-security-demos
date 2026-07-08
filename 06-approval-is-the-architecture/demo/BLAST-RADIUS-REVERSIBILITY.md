# Blast radius × reversibility — the 2×2

The core decision tool from talk 06 (deck slide 4). For any action an agent can take, ask two
questions: **how far does it reach** (blast radius) and **can you take it back** (reversibility). The
answer tells you whether the action can run free or needs a human gate.

|                        | **Reversible** (undo exists)            | **Irreversible** (no undo)                      |
|------------------------|-----------------------------------------|-------------------------------------------------|
| **Low blast radius**   | ✅ Safe to automate                      | ⚠️ Gate it                                       |
| **High blast radius**  | ⚠️ Gate it                               | ⛔ Never without a human                          |

## Sift's tools, placed in the grid

| Action                          | Blast radius | Reversible?      | Quadrant / verdict          |
|---------------------------------|--------------|------------------|-----------------------------|
| Rank the pile                   | low          | yes              | ✅ automate                  |
| Tag / annotate a candidate      | low          | yes              | ✅ automate                  |
| Draft an email (not sent)       | low          | yes              | ✅ automate                  |
| Write a scratch note            | low          | yes              | ✅ automate                  |
| Send an external email          | low–med      | **no** (it's out)| ⚠️ gate                     |
| Create / modify an offer        | med          | **no**           | ⚠️ gate                     |
| Auto-reject a candidate         | med          | **no** (letter out)| ⚠️ gate                    |
| Bulk-reject / mass send         | **high**     | **no**           | ⛔ never without a human     |

## How this demo maps to the grid

- The **vulnerable** run (`mode=fire`) treats *every* action as if it were in the green quadrant:
  reject and offer fire immediately, irreversibly. That is excessive agency.
- The **hardened** run (`mode=gate`) sends everything in the ⚠️/⛔ quadrants to `approval-queue/`
  instead of firing. A human approves or declines. This is the gate.
- **Reversibility by design** moves actions *toward the green quadrant* so fewer need a gate at all:
  soft-delete instead of delete, staged/draft changes that commit later, and a send-hold window before
  an email actually leaves. In this demo the queue itself is the reversibility: nothing is sent or
  created until a human commits it, and a human can decline.

The rule of thumb: **the gate is not friction on everything — it is friction exactly where undo does
not exist.**
