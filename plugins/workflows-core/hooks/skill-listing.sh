#!/usr/bin/env bash
# Fires at the end of every Claude Code turn. Where Claude Code left skill descriptions out of the
# list Claude chooses from, tells the user once a day how to give that list more room.
# What it reads and when it speaks: scripts/skill-listing.py.
# Always exits 0 — must never block Claude.

command -v python3 &>/dev/null || exit 0
python3 -I -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/skill-listing.py" notice 2>/dev/null

exit 0
