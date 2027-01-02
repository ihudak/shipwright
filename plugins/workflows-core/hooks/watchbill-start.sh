#!/usr/bin/env bash
# Fires at every session start. Where a Watchbill server is connected, notes where this plugin's
# scripts are (HOME/watchbill/root, which the status line, a copy outside the plugin, reads) and
# starts the reporter, which ends at once by itself where one runs (scripts/watchbill.py). Where no
# server is connected and the launcher HOME/bin/watchbill is there (/workflows-core:watchbill), it
# notes the root all the same, which the launcher reads, and starts nothing. With neither it does
# nothing: no process, no file.
# Where a server is connected it also leaves marks/<session>.start.json, {"at"}: a session that goes
# without the end mark of watchbill-mark.sh has crashed only where its start was noted, since one from
# before the hooks leaves none.
# Prints nothing, since what a SessionStart hook prints goes into the conversation.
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
# with a bound looks at the clock at each character, which takes seconds for 5 MB. So after the first
# 4096 a copy of this shell reads on without one, a dot for each piece, and the bound is on the wait for
# a dot.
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

# version <plugin root>: its version in $found, or nothing where that is no dotted number
version() {
    local line pattern='"version"[[:space:]]*:[[:space:]]*"([0-9]+(\.[0-9]+)*)"'
    found=""
    [ -f "$1/.claude-plugin/plugin.json" ] || return 0
    while IFS= read -r line || [ -n "$line" ]; do
        [[ $line =~ $pattern ]] && { found="${BASH_REMATCH[1]}"; return 0; }
    done < "$1/.claude-plugin/plugin.json"
    return 0
}

edition() {
    found=""
    [ -f "$1/edition" ] && IFS= read -r found < "$1/edition"
    found="${found:-Shipwright}"
}

# older <a> <b>: whether both are versions and a is older than b
older() {
    local x y i
    [ -n "$1" ] && [ -n "$2" ] || return 1
    IFS=. read -ra x <<< "$1"
    IFS=. read -ra y <<< "$2"
    for (( i = 0; i < ${#x[@]} || i < ${#y[@]}; i++ )); do
        (( 10#${x[i]:-0} == 10#${y[i]:-0} )) || { (( 10#${x[i]:-0} < 10#${y[i]:-0} )); return; }
    done
    return 1
}

# outrun: whether the root that is noted ($old) stays, since this hook is that of a session from before an
# update, run by /clear or a compaction. By the rule of statusline-refresh.sh: a newer version of the same
# edition wrote it, or, where the two cannot be compared, the plugin registry has changed since; and the
# registry does not name this one as installed now, as it does after a step back to an older version.
outrun() {
    local reg held="" one two mine theirs
    [[ $old == /* ]] && [ -f "$old/scripts/watchbill.py" ] || return 1
    case "$root" in */plugins/cache/*) reg="${root%%/plugins/cache/*}/plugins/installed_plugins.json" ;; *) reg=~/.claude/plugins/installed_plugins.json ;; esac
    [ -f "$reg" ] && IFS= read -r -d "" held < "$reg"  # all of it
    [[ $held == *"\"$root\""* ]] && return 1
    version "$root"; mine=$found
    version "$old"; theirs=$found
    edition "$root"; one=$found
    edition "$old"; two=$found
    if [ "$one" = "$two" ] && [ -n "$mine" ] && [ -n "$theirs" ]; then
        older "$mine" "$theirs"
    else
        [ "$reg" -nt "$dir/root" ]
    fi
}

# mark: the session's start mark, written beside its target and moved over it. Of the input it takes the
# session's id alone, which stands near its beginning and becomes a file's name.
mark() {
    local LC_ALL=C input="" pattern='"session_id"[[:space:]]*:[[:space:]]*"([^"\\]*)"' sid="" marks="$dir/marks" tmp
    IFS= read -r -t 1 -N 4096 input
    [[ $input == \{* ]] && [[ $input =~ $pattern ]] && sid="${BASH_REMATCH[1]}"
    [[ $sid =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$ ]] || return
    tmp="$marks/watchbill-tmp-$$"
    [ -d "$marks" ] || mkdir -p "$marks"
    printf '{"at": %s}\n' "$EPOCHREALTIME" > "$tmp" && mv -f "$tmp" "$marks/$sid.start.json" || rm -f "$tmp"
}

start() {
    # HOME below is the reporter's folder (watchbill_store.py)
    home=${WATCHBILL_TEST_HOME:-~/.claude/dev-workflows}
    [ -f "$home/watchbill.json" ] || [ -f "$home/bin/watchbill" ] || return  # a server, or the launcher
    [ "${BASH_VERSINFO[0]:-0}" -ge 5 ] || return

    root="${CLAUDE_PLUGIN_ROOT:-}"
    [[ $root == /* ]] && [ -f "$root/scripts/watchbill.py" ] || return

    umask 077
    dir="$home/watchbill"
    [ -d "$dir" ] || mkdir -p "$dir"
    old=""
    [ -f "$dir/root" ] && IFS= read -r old < "$dir/root"
    if [ "$old" != "$root" ] && outrun; then
        root=$old  # its reporter is the one to start
    elif [ "$old" != "$root" ]; then
        printf '%s\n' "$root" > "$dir/watchbill-tmp-root-$$" && mv -f "$dir/watchbill-tmp-root-$$" "$dir/root" || rm -f "$dir/watchbill-tmp-root-$$"
    fi

    [ -f "$home/watchbill.json" ] || return
    mark
    command -v python3 || return
    python3 -I -X utf8 "$root/scripts/watchbill.py" run </dev/null
}

# of the input only its beginning is asked for, so the work comes first
start
drain
exit 0
