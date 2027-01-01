#!/usr/bin/env bash
# Fires at every session start. Where a Watchbill server is connected, notes where this plugin's
# scripts are (HOME/watchbill/root, which the status line, a copy outside the plugin, reads) and
# starts the reporter, which ends at once by itself where one runs (scripts/watchbill.py). Where no
# server is connected it does nothing: no process, no file.
# Prints nothing, since what a SessionStart hook prints goes into the conversation.
# Always exits 0 — must never block Claude.
exec >/dev/null 2>&1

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
    printf '%s\n' "$root" > "$dir/root.$$" && mv -f "$dir/root.$$" "$dir/root" || rm -f "$dir/root.$$"
fi

command -v python3 || exit 0
python3 -I -X utf8 "$root/scripts/watchbill.py" run </dev/null

exit 0
