#!/usr/bin/env bash
# Fires at every session start. Where a Watchbill server is connected, notes where this plugin's
# scripts are (HOME/watchbill/root, which the status line, a copy outside the plugin, reads) and
# starts the reporter, which ends at once by itself where one runs (scripts/watchbill.py). Where no
# server is connected it does nothing: no process, no file.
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
# fails with a broken pipe. With bash alone, save before bash 4, which has no `read -N`.
drain() {
    if [ "${BASH_VERSINFO[0]:-0}" -ge 4 ]; then
        while IFS= read -r -N 65536 _; do :; done
    else
        cat
    fi
}
# nothing of the input is asked for
drain

# HOME below is the reporter's folder (watchbill_store.py)
home=${WATCHBILL_TEST_HOME:-~/.claude/dev-workflows}
[ -f "$home/watchbill.json" ] || exit 0
[ "${BASH_VERSINFO[0]:-0}" -ge 5 ] || exit 0

root="${CLAUDE_PLUGIN_ROOT:-}"
[[ $root == /* ]] && [ -f "$root/scripts/watchbill.py" ] || exit 0

umask 077
dir="$home/watchbill"
[ -d "$dir" ] || mkdir -p "$dir"
old=""
[ -f "$dir/root" ] && IFS= read -r old < "$dir/root"
if [ "$old" != "$root" ]; then
    printf '%s\n' "$root" > "$dir/watchbill-tmp-root-$$" && mv -f "$dir/watchbill-tmp-root-$$" "$dir/root" || rm -f "$dir/watchbill-tmp-root-$$"
fi

command -v python3 || exit 0
python3 -I -X utf8 "$root/scripts/watchbill.py" run </dev/null

exit 0
