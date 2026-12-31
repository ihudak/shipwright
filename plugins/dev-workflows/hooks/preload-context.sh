#!/usr/bin/env bash
# Fires on every message submission. Matches /implement and /vuln bare or
# prefixed with this plugin's own namespace (e.g. /dev-workflows:implement),
# and /upgrade in the QUALIFIED form only — see the note above the regexes for
# why — and routes per spec §3:
#   • /implement, /vuln, /upgrade       → full (model-routing + git status +
#                                         recent commits + small-repo directory
#                                         listing); /implement also preloads
#                                         specs context when its argument is a
#                                         address (keyed — /implement resolves
#                                         its own argument via resolve-address)
#
# /epics moved to the companion product-workflows plugin along with the command
# itself. Its preload row — specs + repos context, no model-routing, no full
# status/log, no directory listing — now ships from product-workflows's own
# preload-context.sh, carried across intact rather than re-derived.
#
# emit_specs_context surfaces $SPECS_PATH; /implement itself resolves no $REPOS_PATH, so it is not shown.
# On an Epic, the program behind its question about missing code reads that variable.
#
# Two sibling plugins each ship a hook of this name, matching only their own
# commands: docs-workflows covers /document and /release-notes;
# product-workflows covers /epics. A UserPromptSubmit hook fires whichever
# plugin ships it, so all three run on every prompt. Disjointness holds two
# ways at once: the bare-command alternations share no command name across the
# three plugins, and the plugin-name prefix each regex accepts is a literal,
# distinct string per plugin — required rather than optional for the two
# commands that collide with a Claude Code built-in (/upgrade here,
# /release-notes in docs-workflows) — so no single prompt can match more than
# one of the three.
#
# Exits immediately (near-zero overhead) if the message doesn't match.
# Always exits 0 — must never block Claude.

# Guard: if python3 is not available, skip silently
command -v python3 &>/dev/null || exit 0

# Read prompt from stdin JSON. Claude Code's UserPromptSubmit payload uses the
# key "prompt"; hookify's rule engine also accepts "user_prompt". Try all three
# known names for robustness across versions.
# -I on each python3 here: without it, Python imports from the working folder
# first, and a json.py lying there would run on every prompt.
prompt=$(python3 -I -X utf8 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    print(d.get('prompt') or d.get('user_prompt') or d.get('message') or '')
except Exception:
    print('')
" 2>/dev/null) || true

# Match the command token. The optional first capture group holds this
# plugin's own namespace prefix when the caller used the qualified form; the
# second holds the command token (e.g. "implement", "upgrade").
# `upgrade` is matched in the QUALIFIED form only, and that is not an oversight.
# Claude Code ships its own built-in /upgrade, and the built-in wins: a bare
# `/upgrade` never reaches this plugin, so preloading for it would inject a repo
# scan into a run that is not ours. `/implement` and `/vuln` have no built-in of
# the same name, so both forms reach us and both are matched. Group 2 holds the
# command token in either branch -- keep that true if you edit these.
if [[ "$prompt" =~ ^/(dev-workflows:)?(implement|vuln)([[:space:]]+|$) ]]; then
    :
elif [[ "$prompt" =~ ^/(dev-workflows:)(upgrade)([[:space:]]+|$) ]]; then
    :
else
    exit 0
fi
cmd="${BASH_REMATCH[2]}"

# Skip the leading flags, then require an argument, so a bare `/implement` or
# `/implement --help` doesn't inject noise on every misfire. A command strips
# a run flag that stands before its argument (workflows-core:run-flags §3), and
# its own flags may come first too, so the argument is the first token after
# the leading run of tokens opening with `-`. A bare `--enforce-model` takes the
# token after it as its value (the pair form, run-flags §1), so that token is
# skipped with it. A command's own flag that takes a separate value
# (`/vuln --allow-install-scripts <names>`) leaves its value as the argument,
# which is still an argument; a flag of that kind on `/implement`, whose
# address test below reads `args`, would need the pair treatment too.
# The same block stands in docs-workflows' and product-workflows' hooks.
args="${prompt:${#BASH_REMATCH[0]}}"
while :; do
    args="${args#"${args%%[![:space:]]*}"}"
    if [[ "$args" =~ ^--enforce-model[[:space:]]+[^[:space:]]+ || "$args" =~ ^-[^[:space:]]* ]]; then
        args="${args:${#BASH_REMATCH[0]}}"
    else
        break
    fi
done
[[ -n "$args" ]] || exit 0

# --- helpers -------------------------------------------------------------
emit_model_routing() {
    echo "Model routing: classify task as SIMPLE / MODERATE / SIGNIFICANT / HIGH-RISK before planning."
    echo "  SIGNIFICANT / HIGH-RISK -> code-review (Opus) BEFORE running tests, and in"
    echo "  /implement and /upgrade a plan with risk-planner (Opus) first; /implement also"
    echo "  sends MODERATE work to code-review. Invoke each by subagent_type — Agent(subagent_type:"
    echo "  dev-workflows:risk-planner) and Agent(subagent_type: dev-workflows:code-review)"
    echo "  — each frontmatter-pinned to Opus, so add no model: override unless"
    echo "  --enforce-model is set."
    echo "  Full rules: invoke the workflows-core:model-routing skill, which loads"
    echo "  workflows-core:model-routing/classification from the companion plugin."
}

# The status and the last commits, by git-read.py's inert read (workflows-core:read-only-repos
# section 9; the copy in this plugin's scripts/): a plain `git status` or `git log` runs the
# programs the repository's own configuration names. One python3 makes both reads, since each
# call of git-read.py as a command starts its own. The status is the module's changes(), printed
# as `git status --short` prints it by default, save that a name in another script stands as it is
# and a submodule changed inside has an M. A read that is not made says so: nothing under
# `Status:` means that nothing changed.
emit_git_reads() {
    python3 -I -X utf8 -c '
import importlib.util, json, os, subprocess, sys

def name(path, base):
    path = os.path.relpath("/" + path, "/" + base) + ("/" if path.endswith("/") else "")
    plain = path.isprintable()
    return path if plain and not set(path) & set(" \"\\") else json.dumps(path, ensure_ascii=not plain)

sys.stdout.reconfigure(errors="backslashreplace")
print("Status:")
try:
    spec = importlib.util.spec_from_file_location("git_read", sys.argv[1])
    gr = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gr)
    read = gr.inert(".")
except Exception as e:
    print("(not read: %s)\nRecent commits:\n(not read)" % e)
    sys.exit()
try:
    changed, doubt = gr.changes(read)
    base = os.fsdecode(gr.run(read, "rev-parse", "--show-prefix", stdout=subprocess.PIPE).stdout).rstrip("\n")
    # changes() puts a submodule changed inside last: in git order, it is among the tracked paths, by its name.
    for xy, paths in sorted(changed, key=lambda entry: (entry[0] == "??", entry[1][0]))[:20]:
        note = "  (%s)" % gr.FILTERED if paths[0] in doubt else ""
        print(xy, " -> ".join(name(p, base) for p in reversed(paths)) + note)
except Exception as e:
    print("(not read: %s)" % e)
print("Recent commits:", flush=True)
log = gr.run(read, "log", "--oneline", "-5", stderr=subprocess.PIPE)
if log.returncode:
    print("(not read: %s)" % (os.fsdecode(log.stderr).strip().split("\n")[-1] or "exit %d" % log.returncode))
' "$(dirname -- "${BASH_SOURCE[0]}")/../scripts/git-read.py" 2>/dev/null \
        || echo "(the status and the recent commits were not read in full)"
}

emit_git_full() {
    if git rev-parse --git-dir > /dev/null 2>&1; then
        echo "Branch: $(git branch --show-current 2>/dev/null || echo 'unknown')"
        emit_git_reads
    else
        echo "(not a git repository)"
    fi
}

emit_git_branch_if_repo() {
    if git rev-parse --git-dir > /dev/null 2>&1; then
        echo "Branch: $(git branch --show-current 2>/dev/null || echo 'unknown')"
    fi
}

emit_dir_listing_if_small() {
    local entry_count
    entry_count=$(ls -1 2>/dev/null | wc -l | tr -d ' ')
    if [[ "$entry_count" -le 30 ]]; then
        echo "Directory:"
        ls -1 2>/dev/null | head -20
    fi
}

emit_specs_context() {
    echo "=== Auto-injected project context (specs workflow) ==="
    if [[ -n "${SPECS_PATH:-}" ]]; then
        echo "SPECS_PATH: $SPECS_PATH"
    else
        echo "SPECS_PATH: (not set — a command that needs it asks for it)"
    fi
    emit_git_branch_if_repo
}

# --- per-command routing (spec §3 table) ---------------------------------
case "$cmd" in
    implement|vuln|upgrade)
        # Full — code / security / upgrade benefit from full git context + model-routing.
        echo "=== Auto-injected project context ==="
        emit_model_routing
        emit_git_full
        emit_dir_listing_if_small
        # /implement <address> is keyed — it resolves its own argument via
        # resolve-address; also preload specs context here.
        # A hook cannot load a reference, so this test is a deliberately loose
        # "looks like an address": a superset of workflows-core:addressing §1's
        # key grammar (A-1, ACME_X-90, ACME-1-2-3) that also takes a typed folder
        # name (PRD-ACME-77-slug). The command itself validates the address.
        if [[ "$cmd" == "implement" && "$args" =~ ^[A-Z][A-Z0-9_-]*-[0-9] ]]; then
            emit_specs_context
        fi
        ;;
    *)
        # Unreachable given the regex; exit silently if the regex is ever widened.
        exit 0
        ;;
esac

exit 0
