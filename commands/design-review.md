---
description: Fresh-context review of SPEC.md and/or tasks/plan.md before building: paraphrase, alternatives, zero-decision check, contradictions with the code.
---

Invoke the `design-review` skill on: $ARGUMENTS (default: `SPEC.md` and `tasks/plan.md`, whichever exist).

1. Spawn the `design-reviewer` agent with the document path(s), read-only repo access, and no conversation history. Wait for its report; you own collecting it.
2. Triage every finding as the author: fix (exact replacement text), contest (cite file and symbol), escalate (user decides), or decline (nit, recorded). Never contest a comprehension gap; never change a severity.
3. Apply the fixes to the document, show the user the findings and what you did with each, and ask for approval of the revised document. No `/devkit:build` while a Blocker is open.
