#!/usr/bin/env bash
# Fires before each question Claude asks. In a session where the user typed
# /workflows-core:answer-recommended, or that has WORKFLOWS_ANSWER_RECOMMENDED set, takes the recommended option; in every
# other it does nothing.
# What it answers and what it leaves to the user: scripts/answer-recommended.py.
# Always exits 0 — must never block Claude.

command -v python3 &>/dev/null || exit 0
python3 -I -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/answer-recommended.py" answer 2>/dev/null

exit 0
