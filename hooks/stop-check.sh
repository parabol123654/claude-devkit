#!/usr/bin/env bash
# devkit Stop hook: advisory only. If tasks/todo.md still has unchecked tasks, say so.
# An incomplete plan is a normal state, not an error, so this never blocks the stop.
set -uo pipefail
[ -r tasks/todo.md ] || exit 0
count=0
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in *"- [ ]"*) count=$((count+1));; esac
done < tasks/todo.md
[ "$count" -gt 0 ] || exit 0
printf '{"systemMessage":"devkit: tasks/todo.md still has %s unchecked task(s). Make sure tasks/plan.md Next Step and todo.md reflect the current state before stopping."}\n' "$count"
exit 0
