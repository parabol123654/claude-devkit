---
description: Write a structured spec before any code. Clarify, surface assumptions, save SPEC.md, stop for approval.
---

Invoke the `spec` skill.

First check whether `SPEC.md` (or `spec/`) already exists; that decides the flow.

**New spec** (none exists, or the request is unrelated): understand what the user wants. Ask about the objective and users, core features and acceptance criteria, stack and constraints, and boundaries (always / ask first / never). List your assumptions explicitly before writing. If the request bundles several independently testable capabilities, propose a capability map first and get it approved.

Write the spec, keep it as short as the task allows, save it as `SPEC.md` (or `spec/SPEC-<module>.md`), summarize it with open questions, ask for approval, and **end the turn**. No planning or code in this turn.

**Delta spec** (a spec exists and this is a change to what it describes): don't edit the shipped spec. Write `SPEC-<change-slug>.md` covering only the change, then ask for approval and end the turn.

Arguments: $ARGUMENTS
