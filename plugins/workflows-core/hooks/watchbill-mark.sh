#!/usr/bin/env bash
# Leaves the marks the Watchbill reporter cannot see by itself, one file for each in
# HOME/watchbill/marks. The argument says which hook calls:
#   end      SessionEnd: <session>.end.json, {"at"}
#   failure  StopFailure: <session>.failure.json, {"at", "kind"}; of the input's words only `error`
#   prompt   UserPromptSubmit: removes <session>.failure.json
# Where no Watchbill server is connected it does nothing: no process, no file. No Python: a plugin's
# SessionEnd hook has 1.5 seconds. Without jq a pattern finds the two values.
# Prints nothing, since what a UserPromptSubmit hook prints goes into the conversation.
# Always exits 0 — must never block Claude.
# A shell can hand its options on to every bash it starts (SHELLOPTS, BASHOPTS, GLOBIGNORE): none
# of them may change the exit code, what is printed, or what is done.
{ set +x; } 2>/dev/null
exec >/dev/null 2>&1
set +efuvC
set +o posix
shopt -u nullglob failglob nocasematch
unset GLOBIGNORE

# The input is read away before an end: where nobody reads it, Claude Code's write of a large prompt
# fails with a broken pipe. With bash alone, save before bash 4, which has no `read -N`.
drain() {
    if [ "${BASH_VERSINFO[0]:-0}" -ge 4 ]; then
        while IFS= read -r -N 65536 _; do :; done
    else
        cat
    fi
}

# HOME below is the reporter's folder (watchbill_store.py)
home=${WATCHBILL_TEST_HOME:-~/.claude/dev-workflows}
[ -f "$home/watchbill.json" ] || { drain; exit 0; }
[ "${BASH_VERSINFO[0]:-0}" -ge 5 ] || { drain; exit 0; }
# ASCII ranges in the patterns, and a decimal point in $EPOCHREALTIME
LC_ALL=C LC_NUMERIC=C

which="${1:-}"
marks="$home/watchbill/marks"
if [ "$which" = prompt ]; then
    found=("$marks"/*.failure.json)
    [ -e "${found[0]:-}" ] || { drain; exit 0; }
fi

# the input holds the prompt or the failure's message: it goes to no file and no argument
input=$(cat)
sid="" kind=""
if type -P jq; then
    fields=$(printf '%s' "$input" | jq -r '[.session_id, .error] | map(if type == "string" then . else "" end) | join("\u001f")' 2>/dev/null)
    sid="${fields%%$'\x1f'*}"
    kind="${fields#*$'\x1f'}"
elif [[ $input == \{* ]]; then
    pattern='"session_id"[[:space:]]*:[[:space:]]*"([^"\\]*)"'
    [[ $input =~ $pattern ]] && sid="${BASH_REMATCH[1]}"
    pattern='"error"[[:space:]]*:[[:space:]]*"([^"\\]*)"'
    [[ $input =~ $pattern ]] && kind="${BASH_REMATCH[1]}"
fi
# it becomes a file's name
[[ $sid =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$ ]] || exit 0

# write <file> <text>: a file of 0600 beside its target, moved over it. The reporter prunes a
# watchbill-tmp- file that was left behind.
write() {
    local tmp="$marks/watchbill-tmp-$$"
    umask 077
    [ -d "$marks" ] || mkdir -p "$marks"
    printf '%s\n' "$2" > "$tmp" && mv -f "$tmp" "$1" || rm -f "$tmp"
}

case "$which" in
    end) write "$marks/$sid.end.json" "{\"at\": $EPOCHREALTIME}" ;;
    failure)
        [[ $kind =~ ^[a-z_]{1,40}$ ]] || kind=unknown
        write "$marks/$sid.failure.json" "{\"at\": $EPOCHREALTIME, \"kind\": \"$kind\"}" ;;
    prompt) [ -e "$marks/$sid.failure.json" ] && rm -f "$marks/$sid.failure.json" ;;
esac

exit 0
