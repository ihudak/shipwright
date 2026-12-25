#!/usr/bin/env bash
# Fires after a compaction (SessionStart, matcher compact). Where a long command of the family is
# under way, tells Claude which file holds its text and on which lines each section stands.
# What it reads and when it speaks: scripts/after-compaction.py.
# Always exits 0 — must never block Claude.

command -v python3 &>/dev/null || exit 0
python3 -I -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/after-compaction.py" note 2>/dev/null

exit 0
