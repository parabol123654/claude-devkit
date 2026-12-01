---
description: Reduce complexity of recently changed code without changing behavior. One change at a time, tests after each.
---

Invoke the `simplify` skill on: $ARGUMENTS

Default scope: recently changed code. Read project conventions and the code's callers, edge cases and tests before touching anything. Apply one simplification at a time, run the tests after each, revert any step that fails. No behavior change, no weakened error handling, no drive-by edits outside scope. Finish with the before/after judgement and a clean diff.
