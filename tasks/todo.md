# Todo: claude-devkit fixes D1-D5

- [x] Task 1: plugin-root reference paths (D2) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings)
- [x] Task 2: bounded SessionStart context (D1) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings)
- [x] Task 3: robust plan and todo reading in session-start and stop-check (D3.1, D3.2) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings)
- [x] Task 4: block-no-verify matches only the command (D3.3) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings)
- [x] Task 5: check_references validates agents, skills and reference paths (D4.1) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings; breaking a real reference path or agent name → FAIL)
- [x] Task 6: tighter secret scan, kept identical in both places (D4.2) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings; real git -G lists sk-/ghp_ files, not 'task-1 risk-free')
- [x] Task 7: explicit agent override for ship (D4.3) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings)
- [x] Task 8: merge commands into skills, batch 1 (D5 expand) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings; wc -l audit 57, commit 130, compound 88, debt 37, design-review 66)
- [x] Task 9: merge commands into skills, batch 2 (D5 expand) (tests: python3 scripts/validate.py → OK: 14 skills, 12 commands, 4 agents, hooks tested.; claude plugin validate . → Validation passed with warnings; wc -l plan 144, review 126, simplify 89, spec 174 (162 + 12 merged))
- [ ] Task 10: merge build and ship, moving overflow to references (D5 expand)
- [ ] Task 11: delete the 11 shadowing commands (D5 contract)
