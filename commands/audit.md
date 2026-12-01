---
description: Audit the whole repo (or a folder), ranked by what to fix first. One-shot report, changes nothing.
---

Invoke the `audit` skill on: $ARGUMENTS

Nothing named: the whole repo. Map first (README, deploy config, dependencies, entry points, tests, expected load), trace the main flows end to end, go deep where mistakes cost most. Report at most 20 numbered findings grouped Must fix / Should fix / Nice to have, each with What this is / Problem / Fix / If we skip it, then `Verdict:`, `Lean:`, `Not checked:`. Change no code.
