#!/usr/bin/env bash
# devkit PreToolUse hook (Bash): refuse git commands that bypass hooks.
# Reads the tool input JSON on stdin and inspects only tool_input.command. Exit 2 blocks the call.
# Text-based on purpose: it stops the common mistake, not a determined evasion
# (a flag assembled from variables gets through), and `--no-verify`, `-n` or `core.hooksPath` inside a commit message is still blocked.
set -uo pipefail
# Byte semantics: string lengths and slices stay cheap in bash 3.2, and every character matched below is ASCII.
LC_ALL=C
input=""
IFS= read -r -d '' input || true

block() {
  echo "devkit: git hook bypass is not allowed ($1). If a hook fails, fix the cause and run the command again." >&2
  exit 2
}

# Value of the first "command" key: after `"command" : "`, up to the first `"` preceded by an even number of `\`.
# Slicing by length instead of ${rest#*pat} keeps this linear on large commands.
rest=$input found=""
key_re='^[[:space:]]*:[[:space:]]*"'
while [[ $rest == *'"command"'* ]]; do
  pre=${rest%%'"command"'*}
  rest=${rest:${#pre}+9}
  if [[ $rest =~ $key_re ]]; then
    rest=${rest:${#BASH_REMATCH[0]}}
    found=1
    break
  fi
done
[[ $found ]] || exit 0

# read -d splits at each `"` in one pass; slicing $rest per quote would be quadratic, and so would
# appending each chunk to a growing string, so this counts the length and slices once.
len=0 closed="" chunk=""
while IFS= read -r -d '"' chunk; do
  k=${#chunk} slashes=0
  while ((k > 0)) && [[ ${chunk:k-1:1} == "\\" ]]; do k=$((k - 1)) slashes=$((slashes + 1)); done
  if ((slashes % 2 == 0)); then len=$((len + ${#chunk})) closed=1; break; fi
  len=$((len + ${#chunk} + 1))
done <<< "$rest"
if [[ $closed ]]; then cmd=${rest:0:len}; else cmd=$rest; fi
# The rewrites below only turn characters into spaces and `;`, so they cannot create "git".
case "$cmd" in *git*) ;; *) exit 0 ;; esac

# Rewrite the JSON escapes. Bash 3.2 (macOS) pays for every ${cmd//pat/rep} match with the length of
# the rest of the string, so this walks the pieces between backslashes once instead. At the end of a
# run of backslashes, `\\\n` (a line continuation) joins words, `\n` separates commands, `\t` separates
# words, and `\"` becomes a space so quoted and `bash -c "..."` forms split into words.
# shellcheck disable=SC2141  # splitting at each backslash is the point
IFS="\\" read -r -d '' -a t <<< "$cmd"
out=${t[0]-} buf="" run="" n=0
for p in "${t[@]:1}"; do
  run+="\\"
  [[ $p ]] || continue
  c=${p:0:1} p=${p:1}
  case $c in
    n) if ((${#run} >= 3)); then buf+="${run:3} $p"; else buf+="${run:1} ; $p"; fi ;;
    t|'"') buf+="${run:1} $p" ;;
    *) buf+="$run$c$p" ;;
  esac
  run=""
  # Appending to a long string copies it, so pieces are batched.
  n=$((n + 1))
  ((n % 256)) || { out+=$buf; buf=""; }
done
out+=$buf$run
# Single quotes and brackets become spaces, so `bash -c '...'` and `(...)`/`$(...)` forms split into words.
# Splitting on them and joining with spaces is the linear form of ${out//[\'()]/ }.
IFS="'()" read -r -d '' -a t <<< "$out"
cmd="${t[*]-}"

case "$cmd" in
  *commit*|*push*|*merge*|*rebase*|*"git am"*)
    case "$cmd" in
      *--no-verif*) block "--no-verify" ;;
      *--no-gpg-sign*) block "--no-gpg-sign" ;;
    esac ;;
esac

is_sep() { [[ $1 == '&&' || $1 == '||' || $1 == ';' || $1 == '|' ]]; }
short_n='^-[A-Za-z]*n[A-Za-z]*$'
# Git config keys are case-insensitive; a glob instead of ${x,,} keeps bash 3.2 (macOS) working.
hp='[Cc][Oo][Rr][Ee].[Hh][Oo][Oo][Kk][Ss][Pp][Aa][Tt][Hh]'

# check_git <words after git>. Bash 3.2 walks an array from its start on every ${t[i]} and counts the
# arguments on every $#, so the words are walked with shift and tested with ${1+x}.
check_git() {
  while [[ ${1+x} && $1 == -* ]]; do
    case "$1" in
      -c|-C|--git-dir|--work-tree|--namespace|--config-env)
        [[ ($1 == -c || $1 == --config-env) && ${2-} == $hp=* ]] && block "core.hooksPath override"
        shift
        [[ ${1+x} ]] && shift ;;
      *)
        [[ $1 == --config-env=$hp=* ]] && block "core.hooksPath override"
        shift ;;
    esac
  done
  if [[ ${1-} == config ]]; then
    shift
    case "${1-}" in --global|--local|--system|--worktree) shift ;; esac
    # A redirect such as 2>/dev/null is not a value. $hp is a glob on purpose.
    # shellcheck disable=SC2053
    if [[ ${1-} == $hp && -n ${2-} && $2 != [0-9]*'>'* && $2 != '>'* ]] && ! is_sep "$2"; then
      block "core.hooksPath override"
    fi
  elif [[ ${1-} == commit ]]; then
    shift
    for w; do
      is_sep "$w" && break
      tok=${w%;}
      [[ $tok == -n || $tok =~ $short_n ]] && block "commit -n"
      [[ $w == *';' ]] && break
    done
  fi
}

IFS=$' \t\n' read -ra t <<< "$cmd"
i=0
for w in "${t[@]-}"; do
  i=$((i + 1))
  if [[ $w == git || $w == */git ]]; then check_git "${t[@]:i}"; fi
done
exit 0
