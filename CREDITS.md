# Credits

claude-devkit is a curated, condensed adaptation of the projects below. Their ideas, and in places their wording, are reused under their licenses. Every adapted passage was shortened and edited; none of the files below is copied whole. Snapshots were taken between 2026-11-03 and 2026-12-01.

## What came from where

| Project | License | What claude-devkit adapted |
|---|---|---|
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | MIT | The lifecycle skills (spec, plan, incremental implementation, TDD, debugging, review, simplification, git workflow, security, shipping), the agent personas, the Definition of Done, the skill anatomy, and the `/build auto` and `/ship` command designs |
| [forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills) | MIT (declared in its plugin manifest) | The four behavioral principles behind `CLAUDE.md` |
| [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT | The smallest-complete-change ladder, the never-cut list, the `shortcut:` convention, the review and audit structure and output format, the debt ledger |
| [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | Apache-2.0 | Per-file coverage in review; reporting behavior changes separately from defects |
| [obra/superpowers](https://github.com/obra/superpowers) | MIT | The builder check, the plan Interfaces block and self-review, `Ruling:` lines, implementer and reviewer subagent contracts with a fix-loop cap, the name-the-break and mirror-assertion test gates, receiving-review mechanics, the pure-bash SessionStart hook pattern |
| [mattpocock/skills](https://github.com/mattpocock/skills) | MIT | Interview rounds with recommended answers, the repro-loop menu, ranked falsifiable hypotheses, tagged debug logs, the PR merge-danger section, expand-contract sequencing, the three-test ADR gate, the deletion test and seam rule, the mechanical-versus-judgement retro rule, the spec-conformance review pass |
| [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin) | MIT | The `compound` skill (counterfactual bar, cheapest-form ladder, learning doc shape, grounding and dedup rules), settled versus directive decisions, the "judge each concern" test, reusing an existing failing test as RED, the two-fixes-then-stop rule, protecting the proof test |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | MIT | The pre-edit fact checklist, the config-protection rule, the hook-bypass rule, the compaction decision table, the delegation completion contract |
| [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files) | MIT | The Next Step section, SessionStart plan recovery, the advisory Stop hook, the three-attempt retry budget |
| [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model) | Apache-2.0 | The `design-review` skill and `design-reviewer` agent (paraphrase first, zero-decision rule, alternatives rule, contradicts-the-code blocker, caveat triage), author triage (fix, contest, escalate, decline), drift categories in audit |
| [wshobson/agents](https://github.com/wshobson/agents) | MIT | The `--no-verify` PreToolUse hook (from its block-no-verify plugin by cskwork), the git recovery recipe, the incident status cadence and runbook rules, the quick postmortem, the ADR skeleton |
| [JuliusBrussee/caveman](https://github.com/JuliusBrussee/caveman) | Apache-2.0 | The reply-style structure: answer first, no preamble or closer, exact code and errors, bounded narration around tool runs, full sentences for questions and warnings |
| [ayghri/i-have-adhd](https://github.com/ayghri/i-have-adhd) | MIT | Reply-style rules: numbered bounded steps, `Separately:` for a second issue, the debug-spiral stop |

## Copyright and license notices

### MIT-licensed sources

- agent-skills: Copyright (c) 2025 Addy Osmani
- andrej-karpathy-skills: Copyright (c) forrestchang (the repository declares MIT in its plugin manifest and ships no LICENSE file)
- ponytail: Copyright (c) 2026 DietrichGebert
- superpowers: Copyright (c) 2025 Jesse Vincent
- skills: Copyright (c) 2026 Matt Pocock
- compound-engineering-plugin: Copyright (c) 2025 Every
- ECC: Copyright (c) 2026 Affaan Mustafa
- planning-with-files: Copyright (c) 2026 Ahmad Adi
- agents: Copyright (c) 2024 Seth Hobson
- i-have-adhd: Copyright (c) 2026 Ayoub Ghriss

Each of these is distributed under the following permission notice:

> Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

### Apache-2.0-licensed sources

These are licensed under the Apache License, Version 2.0. A copy is in [LICENSES/Apache-2.0.txt](LICENSES/Apache-2.0.txt). The adapted material was modified: condensed, reworded, and merged with material from other sources.

- open-code-review: Copyright 2026 alibaba/open-code-review Contributors
- elephant-goldfish-model: Copyright 2026 Google LLC
- Caveman: Copyright 2026 Julius Brussee. Attribution from its NOTICE file: "Caveman, Copyright 2026 Julius Brussee". Only skill text was adapted; none of the third-party components listed in that NOTICE is included here.
