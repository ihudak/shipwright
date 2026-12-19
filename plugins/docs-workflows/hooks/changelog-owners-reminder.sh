#!/usr/bin/env bash
# PostToolUse (Edit|Write|MultiEdit): warn-only reminder for example-docs
# frontmatter conventions (changelog entry on change; self-hosted-docs owners).
# Delegates to the Python logic, passing the payload through on stdin.
# Always exits 0 — must never block Claude.

command -v python3 &>/dev/null || exit 0

ROOT="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
# -X utf8: the script reads the payload's path and the profile's roots as UTF-8, and opens
# files by that path, so the file system encoding must be UTF-8 whatever the locale.
CLAUDE_PLUGIN_ROOT="$ROOT" python3 -I -X utf8 "$ROOT/hooks/changelog-owners-reminder.py" || true

exit 0
