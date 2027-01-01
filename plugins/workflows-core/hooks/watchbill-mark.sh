#!/usr/bin/env bash
# Leaves the marks the Watchbill reporter cannot see by itself, one file for each in
# HOME/watchbill/marks. The argument says which hook calls:
#   end      SessionEnd: <session>.end.json, {"at"}
#   failure  StopFailure: <session>.failure.json, {"at", "kind"}; of the input's words only `error`
#   prompt   UserPromptSubmit: removes <session>.failure.json
# Where no Watchbill server is connected it does nothing: no program, no file. No Python: a plugin's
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
# fails with a broken pipe. Each read has a bound, since a caller can leave the pipe open. But a read
# with a bound looks at the clock at each character, 2.4 seconds for 5 MB. So after the first 4096 a
# copy of this shell reads on without one, a dot for each piece, and the bound is on the wait for a dot.
# No program is started, save before bash 4, which has no `read -N`.
drain() {
    if [ "${BASH_VERSINFO[0]:-0}" -lt 4 ]; then
        cat
        return
    fi
    IFS= read -r -t 1 -N 4096 _ || return
    while :; do
        IFS= read -r -t 1 -N 1 _ && continue
        [ $? -gt 128 ] && kill "$!"
        return
    done < <(while IFS= read -r -N 65536 _; do printf .; done)
}

more=1  # whether there may be input that was not read yet
leave() {
    [ -n "$more" ] && drain
    exit 0
}

# HOME below is the reporter's folder (watchbill_store.py)
home=${WATCHBILL_TEST_HOME:-~/.claude/dev-workflows}
[ -f "$home/watchbill.json" ] || leave
[ "${BASH_VERSINFO[0]:-0}" -ge 5 ] || leave
# ASCII ranges in the patterns, and a decimal point in $EPOCHREALTIME
LC_ALL=C LC_NUMERIC=C

which="${1:-}"
marks="$home/watchbill/marks"
if [ "$which" = prompt ]; then
    found=("$marks"/*.failure.json)
    [ -e "${found[0]:-}" ] || leave
fi

# The input holds the prompt or the failure's message: it goes to no file and no argument. A session's
# end has a second in all, so there the wait for a caller that leaves the pipe open is shorter.
input="" bound=1
[ "$which" = end ] && bound=0.5
IFS= read -r -t "$bound" -N 4096 input || more=""

# ask <jq's program>: the first line that it makes of the input, in $answer
ask() {
    local from started status
    exec {from}< <(printf '%s' "$input"; [ -n "$more" ] && exec cat)
    started=$!
    IFS= read -r -t 1 answer < <(exec jq -rn "input | $1" <&"$from")
    status=$?
    started+=" $!"
    exec {from}<&-
    [ "$status" -gt 128 ] && kill $started
}

sid="" kind=""
if type -P jq; then
    ask '[.session_id, .error] | map(if type == "string" then . else "" end) | join("\u001f")'
    sid="${answer%%$'\x1f'*}"
    kind="${answer#*$'\x1f'}"
else
    # the two stand near its beginning
    [ -n "$more" ] && { IFS= read -r -t 1 -N 65536 part; input+=$part; }
    if [[ $input == \{* ]]; then
        pattern='"session_id"[[:space:]]*:[[:space:]]*"([^"\\]*)"'
        [[ $input =~ $pattern ]] && sid="${BASH_REMATCH[1]}"
        pattern='"error"[[:space:]]*:[[:space:]]*"([^"\\]*)"'
        [[ $input =~ $pattern ]] && kind="${BASH_REMATCH[1]}"
    fi
fi
# it becomes a file's name
[[ $sid =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$ ]] || leave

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

leave
