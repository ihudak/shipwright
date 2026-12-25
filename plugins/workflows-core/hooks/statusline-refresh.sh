#!/usr/bin/env bash
# Fires at every session start. Brings the status line /workflows-core:statusline installed up to
# the script this plugin version ships, so a plugin update reaches it with no re-run.
# Replaces only a copy nobody edited: one that still matches the fingerprint the install recorded,
# or, installed before fingerprints existed, a script an earlier version shipped
# (statusline-shipped.sha256). A session that has run since before an update holds the older
# version's hook: it changes nothing a newer version wrote. Prints nothing.
# Also writes the identity record the status line's first line reads.
# Always exits 0 — must never block Claude.

src="${CLAUDE_PLUGIN_ROOT:-}/scripts/statusline-command.sh"
dir=~/.claude/dev-workflows
inst="$dir/statusline-command.sh"
rec="$dir/statusline-command.sh.sha256"
side="$dir/statusline-identity"
shipped="${CLAUDE_PLUGIN_ROOT:-}/hooks/statusline-shipped.sha256"

sha() {
    if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" 2>/dev/null | cut -d' ' -f1
    elif command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" 2>/dev/null | cut -d' ' -f1
    fi
}

clean() { LC_ALL=C tr -cd 'A-Za-z0-9 ._+-' | cut -c1-40; }

version() { sed -n 's/^[[:space:]]*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$CLAUDE_PLUGIN_ROOT/.claude-plugin/plugin.json" 2>/dev/null | head -n 1 | clean; }

# older <a> <b>: 0 when both are dotted numbers and a is older than b
older() {
    awk -v a="$1" -v b="$2" 'BEGIN {
        if (a !~ /^[0-9]+(\.[0-9]+)*$/ || b !~ /^[0-9]+(\.[0-9]+)*$/) exit 1
        n = split(a, x, "."); m = split(b, y, ".")
        for (i = 1; i <= n || i <= m; i++) if (x[i] + 0 != y[i] + 0) exit !(x[i] + 0 < y[i] + 0)
        exit 1
    }'
}

edition() {
    local ed; ed=$(head -n 1 "$CLAUDE_PLUGIN_ROOT/edition" 2>/dev/null | clean)
    printf '%s' "${ed:-Shipwright}"
}

# outrun: 0 when a newer version of this plugin, of the same edition, wrote the record last, and the
# plugin registry does not name this one's root as installed now, as it does after a step back to an
# older version
outrun() {
    [ "$(sed -n 's/^edition=//p' "$side" 2>/dev/null | head -n 1)" = "$(edition)" ] || return 1
    older "$(version)" "$(sed -n 's/^plugin_version=//p' "$side" 2>/dev/null | head -n 1 | clean)" || return 1
    ! installed_now
}

# the plugin registry: the status line names the one it read; at a session start it stands beside the
# cache this plugin runs from, whichever config folder that is
reg="${1:-}"
[ -n "$reg" ] || case "${CLAUDE_PLUGIN_ROOT:-}" in */plugins/cache/*) reg="${CLAUDE_PLUGIN_ROOT%%/plugins/cache/*}/plugins/installed_plugins.json" ;; *) reg=~/.claude/plugins/installed_plugins.json ;; esac

# installed_now: 0 when the registry names this one's root
installed_now() { grep -qF "\"$CLAUDE_PLUGIN_ROOT\"" "$reg" 2>/dev/null; }

# passed_by: 0 when an update moved this plugin on after the record was last written: this hook is an
# older session's, run by /clear or a compaction. The status line looks for an update only where the
# registry is newer than the record, so the record then keeps its date.
passed_by() { [ -f "$side" ] && [ "$reg" -nt "$side" ] && ! installed_now; }

refresh() {
    [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -s "$src" ] && [ -f "$inst" ] || return 0
    new=$(sha "$src"); [ -n "$new" ] || return 0
    if cmp -s "$src" "$inst"; then
        # Already current: record it, so the next update can replace it.
        [ "$(cat "$rec" 2>/dev/null)" = "$new" ] || printf '%s\n' "$new" > "$rec"
        return 0
    fi
    old=$(sha "$inst"); [ -n "$old" ] || return 0
    if [ -s "$rec" ]; then [ "$old" = "$(cat "$rec" 2>/dev/null)" ] || return 0
    else grep -qxF "$old" "$shipped" 2>/dev/null || return 0
    fi
    tmp="$inst.tmp.$$"
    cp "$src" "$tmp" && chmod +x "$tmp" && cp -p "$inst" "$inst.prev" && mv -f "$tmp" "$inst" \
        && printf '%s\n' "$new" > "$rec"
    rm -f "$tmp"
}

# The identity record: the edition, this plugin's version and release date, the same three for
# the copy installed, and the plugin root this hook ran from. key=value lines, each value but the
# root cut to [A-Za-z0-9 ._+-] and 40 characters, the root kept only where it is an absolute path
# of [A-Za-z0-9 ._+@/-] at most 400 characters, written atomically. The status line reads it line
# by line and never sources it, and compares the root with the plugin registry's install path to
# run a newer version's copy of this hook after a plugin update the session did not restart for.
identity() {
    [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -s "$src" ] && [ -f "$inst" ] || return 0
    local root="$CLAUDE_PLUGIN_ROOT" ed ver dat old
    ed=$(edition)
    ver=$(version)
    dat=
    if [ -n "$ver" ]; then
        dat=$(awk -v h="## [$ver] " 'index($0, h) == 1 { print $NF; exit }' "$root/CHANGELOG.md" 2>/dev/null | clean)
        case "$dat" in
            [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;;
            *) dat=unreleased ;;
        esac
    fi
    tmp="$side.tmp.$$"
    {
        printf 'edition=%s\nplugin_version=%s\nplugin_date=%s\n' "$ed" "$ver" "$dat"
        if cmp -s "$src" "$inst"; then
            printf 'installed_edition=%s\ninstalled_version=%s\ninstalled_date=%s\n' "$ed" "$ver" "$dat"
        else
            for k in installed_edition installed_version installed_date; do
                old=$(grep "^$k=" "$side" 2>/dev/null | head -n 1 | cut -d= -f2- | clean)
                if grep -q "^$k=" "$side" 2>/dev/null; then printf '%s=%s\n' "$k" "$old"; fi
            done
        fi
        # an if, never a bare &&: the group's status decides the mv below
        case "$root" in
            *[!A-Za-z0-9\ ._+@/-]*) ;;
            /*) if [ "${#root}" -le 400 ]; then printf 'plugin_root=%s\n' "$root"; fi ;;
        esac
    } > "$tmp" && { ! passed_by || touch -r "$side" "$tmp"; } && mv -f "$tmp" "$side"
    rm -f "$tmp"
}

outrun >/dev/null 2>&1 && exit 0
refresh >/dev/null 2>&1
identity >/dev/null 2>&1
exit 0
