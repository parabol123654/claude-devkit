# Security policy

## Supported versions

Only the latest release gets fixes. Its version is in [`.claude-plugin/plugin.json`](.claude-plugin/plugin.json).

## Reporting a vulnerability

Do not open a public issue. Report it privately through [GitHub's private vulnerability reporting](https://github.com/parabol123654/claude-devkit/security/advisories/new) and include:

- what you ran, and the input that triggers the problem;
- what happened, and what you expected;
- your Claude Code version (`claude --version`) and claude-devkit version.

This project is maintained by one person, so replies are best effort.

## Scope

In scope:

- The hooks in `hooks/`. They run in every session and on every Bash call, so a hook that can be made to run untrusted input, leak data, or break the session is a vulnerability.
- Skill, command or agent text that tells the agent to do something unsafe, such as skipping a secret check or running untrusted code.

Out of scope:

- Deliberately getting a git hook bypass past `hooks/block-no-verify.sh`, for example with a flag assembled from variables. The hook stops the common mistake, not a determined evasion, as its header says.
