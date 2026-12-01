---
description: TDD loop for a feature or the prove-it pattern for a bug: failing test first, then the change, then the full suite.
---

Invoke the `build` skill's test-driven loop on: $ARGUMENTS

Discover the repo's test commands first (focused and full suite). Never assume `npm test`.

**New behavior:** write tests describing the expected behavior (they must fail) → implement the minimum to pass → refactor with tests green → full suite.

**Bug fix (prove-it):** write a test that reproduces the bug → confirm it fails → fix the root cause (grep every caller first) → confirm it passes → full suite for regressions.

Test state not interactions; one concept per test; names that read like a spec; real > fake > stub > mock. Report the actual test output, not "tests pass".
