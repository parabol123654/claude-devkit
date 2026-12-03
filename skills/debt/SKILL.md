---
name: debt
description: Lists every deliberate `shortcut:` comment in the repo as a debt ledger so a deferral cannot quietly become permanent. One-shot report, changes nothing. Use for "what shortcuts did we defer", "list the shortcuts", "tech debt ledger", "what did we skip".
license: MIT
---

# Debt

Every deliberate shortcut is marked `shortcut: <the limit>, <when to upgrade>`. This collects them into one ledger.

## Scan

```bash
git grep --no-index --exclude-standard -nE '(#|//|/[*]|--|<!--) ?shortcut:'
```

Add other comment prefixes if the stack uses them. If the user names their own marker (`/devkit:debt TODO`), grep for that instead. Skip hits that aren't a deferral (a note about a keyboard shortcut, prose that mentions the convention).

## Output

One row per marker, grouped by file:

```
<file>:<line>, <what was simplified>. ceiling: <the limit named>. upgrade: <the trigger to revisit>.
```

Pull the ceiling and trigger straight from the comment. Tag any marker that names no upgrade trigger with `no-trigger`; those are the ones that silently rot. Add `git blame -L<line>,<line>` for an owner if asked.

End with `<N> markers, <M> with no trigger.` Nothing found: `No shortcut debt. Clean ledger.`

## Boundaries

Reads and reports only. To persist, ask, then write the ledger to a file such as `DEBT.md`.

## When invoked as /devkit:debt

Marker to grep: `$ARGUMENTS` (default `shortcut:`). End by offering to write `DEBT.md`.
