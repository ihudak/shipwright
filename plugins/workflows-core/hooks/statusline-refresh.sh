#!/usr/bin/env bash
# Fires at every session start. Brings the status line /workflows-core:statusline installed up to
# the script this plugin version ships, so a plugin update reaches it with no re-run.
# Replaces only a copy that still matches the fingerprint the install recorded: a copy edited by
# hand, or one installed before fingerprints existed, is never touched. Prints nothing.
# Also writes the identity record the status line's first line reads.
# Always exits 0 — must never block Claude.

src="${CLAUDE_PLUGIN_ROOT:-}/scripts/statusline-command.sh"
dir=~/.claude/dev-workflows
inst="$dir/statusline-command.sh"
rec="$dir/statusline-command.sh.sha256"

sha() {
    if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" 2>/dev/null | cut -d' ' -f1
    elif command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" 2>/dev/null | cut -d' ' -f1
    fi
}

refresh() {
    [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -s "$src" ] && [ -f "$inst" ] || return 0
    new=$(sha "$src"); [ -n "$new" ] || return 0
    if cmp -s "$src" "$inst"; then
        # Already current: record it, so the next update can replace it.
        [ "$(cat "$rec" 2>/dev/null)" = "$new" ] || printf '%s\n' "$new" > "$rec"
        return 0
    fi
    [ -f "$rec" ] || return 0
    [ "$(sha "$inst")" = "$(cat "$rec" 2>/dev/null)" ] || return 0
    tmp="$inst.tmp.$$"
    cp "$src" "$tmp" && chmod +x "$tmp" && cp -p "$inst" "$inst.prev" && mv -f "$tmp" "$inst" \
        && printf '%s\n' "$new" > "$rec"
    rm -f "$tmp"
}

# The identity record: the edition, this plugin's version and release date, and the same three for
# the copy installed. key=value lines, each value cut to [A-Za-z0-9 ._+-] and 40 characters, written
# atomically. The status line reads it line by line and never sources it.
side="$dir/statusline-identity"

clean() { LC_ALL=C tr -cd 'A-Za-z0-9 ._+-' | cut -c1-40; }

identity() {
    [ -n "${CLAUDE_PLUGIN_ROOT:-}" ] && [ -s "$src" ] && [ -f "$inst" ] || return 0
    local root="$CLAUDE_PLUGIN_ROOT" ed ver dat old
    ed=$(head -n 1 "$root/edition" 2>/dev/null | clean)
    [ -n "$ed" ] || ed=Shipwright
    ver=$(sed -n 's/^[[:space:]]*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' "$root/.claude-plugin/plugin.json" 2>/dev/null | head -n 1 | clean)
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
    } > "$tmp" && mv -f "$tmp" "$side"
    rm -f "$tmp"
}

refresh >/dev/null 2>&1
identity >/dev/null 2>&1
exit 0
