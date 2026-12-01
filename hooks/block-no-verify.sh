#!/usr/bin/env bash
# devkit PreToolUse hook (Bash): refuse git commands that bypass hooks.
# Reads the tool input JSON on stdin and inspects only tool_input.command. Exit 2 blocks the call.
# Text-based on purpose: it stops the common mistake, not a determined evasion
# (a flag assembled from variables gets through), and `--no-verify`, `-n` or `core.hooksPath` inside a commit message is still blocked.
set -uo pipefail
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

# read -d splits at each `"` in one pass; slicing $rest per quote would be quadratic.
cmd="" closed="" chunk=""
while IFS= read -r -d '"' chunk; do
  cmd+=$chunk
  k=${#chunk} slashes=0
  while ((k > 0)) && [[ ${chunk:k-1:1} == '\' ]]; do k=$((k - 1)) slashes=$((slashes + 1)); done
  if ((slashes % 2 == 0)); then closed=1; break; fi
  cmd+='"'
done <<< "$rest"
[[ $closed ]] || cmd+=$chunk
# A line continuation joins words; other escaped newlines separate commands; escaped tabs separate words.
cmd=${cmd//'\\\n'/ }
cmd=${cmd//\\n/ ; }
cmd=${cmd//\\t/ }
# Quotes and brackets become spaces, so quoted, `bash -c "..."` and `(...)`/`$(...)` forms split into words.
cmd=${cmd//\\\"/ }
cmd=${cmd//[\'()]/ }

case "$cmd" in *git*) ;; *) exit 0 ;; esac
case "$cmd" in
  *commit*|*push*|*merge*|*rebase*|*"git am"*)
    case "$cmd" in
      *--no-verif*) block "--no-verify" ;;
      *--no-gpg-sign*) block "--no-gpg-sign" ;;
    esac ;;
esac

IFS=$' \t\n' read -ra t <<< "$cmd"
n=${#t[@]}
is_sep() { [[ $1 == '&&' || $1 == '||' || $1 == ';' || $1 == '|' ]]; }
short_n='^-[A-Za-z]*n[A-Za-z]*$'
# Git config keys are case-insensitive; a glob instead of ${x,,} keeps bash 3.2 (macOS) working.
hp='[Cc][Oo][Rr][Ee].[Hh][Oo][Oo][Kk][Ss][Pp][Aa][Tt][Hh]'

for ((i = 0; i < n; i++)); do
  [[ ${t[i]} == git || ${t[i]} == */git ]] || continue
  j=$((i + 1))
  while ((j < n)) && [[ ${t[j]} == -* ]]; do
    case "${t[j]}" in
      -c|-C|--git-dir|--work-tree|--namespace|--config-env)
        x=${t[j + 1]-}
        [[ (${t[j]} == -c || ${t[j]} == --config-env) && $x == $hp=* ]] && block "core.hooksPath override"
        j=$((j + 2)) ;;
      *)
        [[ ${t[j]} == --config-env=$hp=* ]] && block "core.hooksPath override"
        j=$((j + 1)) ;;
    esac
  done
  sub=${t[j]-}
  if [[ $sub == config ]]; then
    k=$((j + 1))
    case "${t[k]-}" in --global|--local|--system|--worktree) k=$((k + 1)) ;; esac
    x=${t[k]-} v=${t[k + 1]-}
    # A redirect such as 2>/dev/null is not a value.
    if [[ $x == $hp && -n $v && $v != [0-9]*'>'* && $v != '>'* ]] && ! is_sep "$v"; then
      block "core.hooksPath override"
    fi
  elif [[ $sub == commit ]]; then
    for ((k = j + 1; k < n; k++)); do
      is_sep "${t[k]}" && break
      tok=${t[k]%;}
      [[ $tok == -n || $tok =~ $short_n ]] && block "commit -n"
      [[ ${t[k]} == *';' ]] && break
    done
  fi
done
exit 0
