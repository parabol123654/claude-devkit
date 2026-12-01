#!/usr/bin/env bash
# devkit PreToolUse hook (Bash): refuse git commands that bypass hooks.
# Reads the tool input JSON on stdin and inspects the command text. Exit 2 blocks the call.
# Text-based on purpose: it stops the common mistake, not a determined evasion
# (a flag assembled from variables gets through).
set -uo pipefail
input=""
IFS= read -r -d '' input || true

block() {
  echo "devkit: git hook bypass is not allowed ($1). If a hook fails, fix the cause and run the command again." >&2
  exit 2
}

case "$input" in *git*) ;; *) exit 0 ;; esac
case "$input" in *core.hooksPath=*) block "core.hooksPath override" ;; esac
case "$input" in *commit*|*push*|*merge*|*rebase*|*"git am"*) ;; *) exit 0 ;; esac
case "$input" in
  *--no-verif*) block "--no-verify" ;;
  *--no-gpg-sign*) block "--no-gpg-sign" ;;
  *"commit -n "*|*"commit -n\""*|*"commit -an"*|*"commit -na"*) block "commit -n" ;;
esac
exit 0
