---
description: Review a change like the senior dev who gets paged when it breaks: bugs, security, load, tests, speed, lean. Every file accounted for.
---

Invoke the `review` skill on: $ARGUMENTS

Nothing named: the uncommitted changes, or the last commit if there are none. Accepts `staged`, `branch`, a commit, a PR link, or file paths. Add `fix` to apply Must-fix findings after the report.

1. Enumerate every changed file into a checklist; each ends reviewed or skipped with a reason
2. Read the tests, then the diff, then the callers and callees of everything changed; trace the data flow; note the expected load
3. Look for bugs, risk, scale, missing tests, speed, lean, structure, in that order
4. Confirm every finding with a concrete case and a re-read of the lines
5. Report: `What this change does:`, `Behavior change:` if any, numbered findings grouped Must fix / Should fix / Nice to have with What this is / Problem / Fix / If we skip it, then `Coverage:`, `Verdict:`, `Lean:`, `Not checked:`

Change no code unless `fix` was given.
