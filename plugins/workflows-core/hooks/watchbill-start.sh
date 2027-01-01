#!/usr/bin/env bash
# Fires at every session start. Where a Watchbill server is connected, notes where this plugin's
# scripts are (HOME/watchbill/root, which the status line, a copy outside the plugin, reads) and
# starts the reporter, which ends at once by itself where one runs (scripts/watchbill.py). Where no
# server is connected and the launcher HOME/bin/watchbill is there (/workflows-core:watchbill), it
# notes the root all the same, which the launcher reads, and starts nothing. With neither it does
# nothing: no process, no file.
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
    if [ "$old" != "$root" ]; then
        printf '%s\n' "$root" > "$dir/watchbill-tmp-root-$$" && mv -f "$dir/watchbill-tmp-root-$$" "$dir/root" || rm -f "$dir/watchbill-tmp-root-$$"
    fi

    [ -f "$home/watchbill.json" ] || return
    command -v python3 || return
    python3 -I -X utf8 "$root/scripts/watchbill.py" run </dev/null
}

# nothing of the input is asked for, so the work comes first
start
drain
exit 0
