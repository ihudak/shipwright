# The status line's identity line — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a new first line to `workflows-core`'s status line. It names the Shipwright edition and version, says whether the installed copy is behind, and shows the machine, the container (with its name, engine version, mode, CPUs and memory) and the Claude account. The `ai-containers` launcher passes the container facts in.

**Architecture:** This is the design's approach A. At every session start, the `statusline-refresh` hook writes a small record, `~/.claude/dev-workflows/statusline-identity`, holding the edition, the plugin's version and date, and the installed copy's. The status line reads that record, its environment, the cgroup limit files and the Claude config file, and draws the line. The launcher adds three `-e` variables to `docker run`.

**Tech Stack:** bash, compatible with 3.2 (the stock macOS bash runs both the status line and the hook); `jq` in the status line only; coreutils; bash selftests run by GitHub Actions; the `ai-containers` hermetic test suite.

**Spec:** `docs/superpowers/specs/2026-12-11-statusline-identity-line-design.md`, approved 2026-12-12. Its section numbers (§n) and decision ids (M1–M9, L1–L10) are cited below. Read it with this plan.

## Global Constraints

- **Record:** `~/.claude/dev-workflows/statusline-identity`, one `key=value` per line, keys in this order: `edition`, `plugin_version`, `plugin_date`, `installed_edition`, `installed_version`, `installed_date`. The status line reads it line by line and never `source`s or `eval`s it.
- **Hook contract:**
  - It prints nothing, always exits 0 and needs no `jq`.
  - It reads no new environment variable. `scripts/check-docs.sh` check 5 scans `hooks/` and `commands/` for `$NAME` with three or more upper-case characters. In those files, write `~` (never `$HOME`), keep locals lower-case, and name no variable but `${CLAUDE_PLUGIN_ROOT}`.
  - It keeps from each value only `[A-Za-z0-9 ._+-]`, at most 40 characters.
  - It writes the record atomically: a temporary file in the same directory, then `mv`.
- **Edition:** the first line of `plugins/workflows-core/edition`, which holds `Shipwright`. The label is `Shipwright` where the file is missing, or empty once cleaned. The example fork is `Shipwright-ACME`, everywhere.
- **Version shown:** `workflows-core`'s, with its release date. This release is `workflows-core` **1.111.0**.
- **No render waits:**
  - no network call and no new `git` call;
  - one `jq` over the Claude config file: `$CLAUDE_CONFIG_DIR/.claude.json` where that variable is set, else `~/.claude.json`.
- **Every drawn identity value is cleaned of control characters and backslashes.** The script prints its whole output with `printf '%b'`, so a literal `\033` in a value would become an escape.
- **Every field drops out when its source is absent, and its separator goes with it** (L3). Segments are joined with the script's `PIPE`.
- **The four existing lines are unchanged.** The identity line is drawn above them.
- **Mode marks** (L4), in the script's palette:
  - `🔒restricted` in green, `rgb 0 200 80`;
  - `🔍discovery` in yellow, `rgb 220 200 0`;
  - `🌐open` in red, `rgb 220 40 20`;
  - any other value plain, `$(dim)$(rgb 140 140 140)`.
  The behind marker is yellow, `rgb 220 200 0`.
- **Engine version** (L5): `vX.Y.Z-N-g<hex>` is drawn as `vX.Y.Z+N`; `unknown` drops out; anything else is drawn as given.
- **Container name** (M5): one trailing `-ai-container` is stripped, and the PID is kept.
- **Account** (L6):
  - It shows `displayName`, never the email.
  - The plan comes from `planDisplayName`, else from `organizationType`: `claude_pro`→`Pro`, `claude_max`→`Max`, `claude_team`→`Team`, `claude_enterprise`→`Enterprise`, and any other value as given.
  - A route variable overrides the profile, checked in this order: `CLAUDE_CODE_USE_BEDROCK`→`👤 Bedrock`, `CLAUDE_CODE_USE_VERTEX`→`👤 Vertex`, `CLAUDE_CODE_USE_FOUNDRY`→`👤 Foundry`, then `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN`→`👤 API key`.
  - The three `CLAUDE_CODE_USE_*` count as set when they are non-empty and neither `0` nor `false`. The two keys count as set when non-empty.
  - The providers come first because Claude Code routes to a provider whatever key is set.
- **Detection** (L7): it is an AI-Container where `AI_CONTAINER_NAME` or `DEV_CONTAINER_MODE` is non-empty; another container where `/.dockerenv` or `/run/.containerenv` exists; otherwise the host, drawn with `(host)`. Container fields are never drawn on the host.
- **Machine** (L8):
  - On the host: `AI_MACHINE_NAME`, else `hostname -s`, else `uname -n`, each cut at its first dot.
  - In any container: `AI_MACHINE_NAME`, or the segment drops out.
- **The test seam:** `WORKFLOWS_STATUSLINE_TEST_ROOT`, empty by default, is prefixed to `/.dockerenv`, `/run/.containerenv` and `/sys/fs/cgroup`. It is named in a script comment only. It is not user-facing, and check 5 does not scan `scripts/`.
- **bash 3.2 rules:**
  - no associative arrays, `${v,,}`, `mapfile` or `printf -v` into an array;
  - put a `[[ =~ ]]` pattern in a variable;
  - force base 10 on any number with a leading zero (`$((10#$x))`).
- **Docs pages:**
  - no `§` (check 25);
  - no decision id such as `D12` (check 25);
  - no `workflows-core:<reference>` (check 25);
  - no lower-case `shipwright` under `plugins/*/docs/` outside `getting-started.md` (check 10; it matches case-sensitively, so `Shipwright` passes);
  - no table cell over 200 characters (check 6);
  - no link out of the plugin's directory (check 27).
- **Names:** never the organisation any fork is built for, anywhere (checks 14 and 19). No email, token or real hostname in any committed file.
- **Git:**
  - Shipwright work happens in `/home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity` on `feat/statusline-identity`.
  - `ai-containers` work happens in its own worktree on a new branch from `origin/main`. Never touch `test/gap2-four-small`, or the main checkout where another agent works.
  - Run `git branch --show-current` before every commit.
  - Never run a bare `git stash`.
  - Each commit message ends with the attribution lines the session's system reminder gives.
  - Nothing is pushed until the user says so.

## Review Focus

1. **The selftest run inside the maintainer's own AI-Container.** `DEV_CONTAINER_MODE`, the `AI_*` variables and the real cgroup limits in the parent environment must not leak into a case: a host case still reads `(host)`. Task 3 adds a check that runs the host case with those variables exported in the selftest's own environment.
2. **A Claude config file in an unexpected shape.** Examples: not JSON, or `oauthAccount` given as a string. The account segment drops out and nothing reaches stderr. Task 2 tests both.
3. **A record edited by hand or written by a later version.** Unknown keys are ignored, a line without `=` too, and a CRLF's `\r` is stripped. Nothing is executed, and no escape reaches the terminal. Task 2's junk-record case.
4. **A host without `hostname`**, as in a minimal image. The script falls back to `uname -n`; with neither, the segment drops out silently. Task 3.
5. **Garbage cgroup files.** Examples: `cpu.max` holding `abc`, a period of `0`, an empty `memory.max`. The limits drop out, with no stderr and no division error. Task 3.

---

## File structure

| Repo | File | Change | Responsibility |
|---|---|---|---|
| shipwright | `plugins/workflows-core/edition` | create | the edition label (L1) |
| shipwright | `plugins/workflows-core/hooks/statusline-refresh.sh` | modify | writes the record after its refresh (§5) |
| shipwright | `scripts/selftests/statusline_refresh_selftest.sh` | create | the hook's selftest |
| shipwright | `plugins/workflows-core/scripts/statusline-command.sh` | modify | draws the identity line |
| shipwright | `scripts/selftests/statusline_selftest.sh` | modify | the identity line's cases |
| shipwright | `.github/workflows/validate-catalog.yml` | modify | runs the hook selftest; renames the status line step |
| shipwright | `plugins/workflows-core/commands/statusline.md` | modify | Phase 3 runs the hook once; the description |
| shipwright | `plugins/workflows-core/docs/commands/statusline.md` | modify | the *Identity line* section and related sentences |
| shipwright | `plugins/workflows-core/docs/reference/hooks.md` | modify | the hook's entry names the record |
| shipwright | `plugins/workflows-core/docs/getting-started.md`, `README.md` (root) | modify | the status line's contents list |
| shipwright | `plugins/workflows-core/CHANGELOG.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | modify | release 1.111.0 |
| shipwright | `.claude/rules/plugin-updates-coupling.md`, `.claude/rules/specs-git-selftest.md` | modify | the coupling bullet; the rules note naming the new selftest |
| shipwright | `CONTRIBUTING.md` (root, new), `README.md` (root) | create / modify | the forking guide and its link |
| ai-containers | `sandbox.sh`, `sandbox-common.sh` | modify | three launcher variables; `AI_MACHINE_NAME` machine-only |
| ai-containers | `tests/test-identity-env.sh` (new), `tests/test-env-file.sh`, `tests/test-sandbox-env.sh` | create / modify | the launcher's tests |
| ai-containers | `AGENTS.md`, `docs/configuration.md`, `CHANGELOG.md` | modify | documentation and the Unreleased entry |

Five other plugins' `getting-started.md` pages list the status line's contents as "session identity, git state, …". That list stays true as a subset, so those pages are left alone. Editing them would force releases of four other plugins for no change in what they ship.

---

### Task 1: The edition file and the hook's identity record

**Files:**
- Create: `plugins/workflows-core/edition`
- Modify: `plugins/workflows-core/hooks/statusline-refresh.sh` (end of file; header comment)
- Create: `scripts/selftests/statusline_refresh_selftest.sh`
- Modify: `.github/workflows/validate-catalog.yml` (a new step right after *Self-test the status line's plan usage*)

**Interfaces:**
- Produces: the record (Global Constraints), and `plugins/workflows-core/edition`. Task 2 reads the record, and Task 4 runs the hook from `/workflows-core:statusline`.

- [ ] **Step 1: Read the hook with the Read tool.** That loads `.claude/rules/workflows-core.md`. Then create `plugins/workflows-core/edition` holding the single line `Shipwright`.

- [ ] **Step 2: Write the failing selftest `scripts/selftests/statusline_refresh_selftest.sh`**

The layout follows `scripts/selftests/statusline_selftest.sh`: a header comment, `set -u`, `pass`/`fail` counters, a `check <name> <command>` helper, and a summary line `statusline refresh selftest: N passed, M failed`, with exit 0 only when M is 0.

- **The PATH.** Every run uses `env -i PATH="$work/bin" HOME="$h" [CLAUDE_PLUGIN_ROOT="$root"] bash "$HOOK"`. `$work/bin` holds symlinks to the tools the hook uses (`bash sed grep awk head cut tr cmp cp mv rm chmod cat mkdir shasum sha256sum`, each one where `command -v` finds it) and nothing else, so `jq` is never on that PATH.
- **The fixtures.** `plugin <root> <version> <changelog-heading-line|-> <edition-line|-|none>` writes:
  - `<root>/scripts/statusline-command.sh` (any content);
  - `<root>/.claude-plugin/plugin.json` holding `"version": "<version>"` among other keys, over several lines as the real file is;
  - `<root>/CHANGELOG.md` holding the heading line, if one is given, between other headings;
  - `<root>/edition`: `none` writes no file, and `-` writes an empty one.
- **The homes.** `home <root> <same|other|stale-recorded>` puts `$h/.claude/dev-workflows/statusline-command.sh` in place:
  - `same`: a copy of the shipped script;
  - `other`: different content, with no fingerprint;
  - `stale-recorded`: different content, with its SHA-256 in `statusline-command.sh.sha256`, so the hook's refresh replaces it.

Cases. Each runs the hook, then captures `OUT` (stdout and stderr together), `RC`, and `SIDE` (the record's content, or empty where there is none):

```bash
v=9.8.7; d=2026-01-02; H="## [$v] — $d"
cur=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02\ninstalled_edition=Shipwright\ninstalled_version=9.8.7\ninstalled_date=2026-01-02'
seed=$'edition=Shipwright\nplugin_version=1.0.0\nplugin_date=2025-12-31\ninstalled_edition=Shipwright\ninstalled_version=1.0.0\ninstalled_date=2025-12-31'
exp3=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02\ninstalled_edition=Shipwright\ninstalled_version=1.0.0\ninstalled_date=2025-12-31'
exp4=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02'

# h1 same, heading H, edition "Shipwright"
check "h1 an unedited install writes all six keys, in order"  '[ "$SIDE" = "$cur" ]'
# every case, once more at the end over all runs:
check "h2 the hook printed nothing and exited 0 on every run" '[ -z "$ALL_OUT" ] && [ "$ALL_RC" = 0 ]'
# h3 other, the record seeded with $seed
check "h3 a hand-edited copy keeps the installed_* the record held" '[ "$SIDE" = "$exp3" ]'
# h4 other, no record before
check "h4 a hand-edited copy with no earlier record gets no installed_*" '[ "$SIDE" = "$exp4" ]'
# h5 stale-recorded
check "h5 a copy the refresh replaced is recorded as installed" '[ "$SIDE" = "$cur" ] && cmp -s "$root/scripts/statusline-command.sh" "$h/.claude/dev-workflows/statusline-command.sh"'
# h6 heading "## [9.8.7] — Unreleased"
check "h6 an Unreleased heading reads as unreleased"           'grep -qx "plugin_date=unreleased" <<<"$SIDE"'
# h7 heading for 9.8.6 only
check "h7 no heading for the version reads as unreleased"      'grep -qx "plugin_date=unreleased" <<<"$SIDE"'
# h8 heading "## [9.8.70] — 2026-03-04" only
check "h8 9.8.70's heading is not 9.8.7's"                     'grep -qx "plugin_date=unreleased" <<<"$SIDE"'
# h9 edition none, then edition "-" (empty)
check "h9 no edition file, or an empty one, reads as Shipwright" 'grep -qx "edition=Shipwright" <<<"$SIDE"'
# h10 edition "Shipwright-ACME"
check "h10 a fork's edition file names the fork"               'grep -qx "edition=Shipwright-ACME" <<<"$SIDE" && grep -qx "installed_edition=Shipwright-ACME" <<<"$SIDE"'
# h11 edition line: Ship ESC [31m ; wright / followed by 50 x
check "h11 every value keeps only [A-Za-z0-9 ._+-], at most 40 characters" \
  '! grep -qvE "^[a-z_]+=[A-Za-z0-9 ._+-]{0,40}$" <<<"$SIDE"'
# h12 same, but no CLAUDE_PLUGIN_ROOT in the environment
check "h12 no CLAUDE_PLUGIN_ROOT writes no record"             '[ ! -e "$h/.claude/dev-workflows/statusline-identity" ]'
# h13 no installed script at all
check "h13 no installed status line writes no record"          '[ ! -e "$h/.claude/dev-workflows/statusline-identity" ]'
check "h14 jq is not on the PATH every run used"               '[ ! -e "$work/bin/jq" ]'
# h15 (skipped, and said so, when id -u is 0): seed the record, chmod a-w the directory, run, chmod u+w
check "h15 a write that fails leaves the earlier record"       '[ "$SIDE" = "$seed" ]'
```

- [ ] **Step 3: Run it and see it fail**

Run: `bash scripts/selftests/statusline_refresh_selftest.sh`
Expected: FAIL on h1 and h3 to h11. h2 and h12 to h15 pass, because today the hook prints nothing and writes no record, which also leaves h15's seed standing; h15 starts guarding something only once the hook writes.

- [ ] **Step 4: Implement `identity()` in `plugins/workflows-core/hooks/statusline-refresh.sh`**

The script's last lines become `refresh >/dev/null 2>&1`, `identity >/dev/null 2>&1`, `exit 0`. `identity` runs after `refresh`, so `cmp` sees any copy the refresh just put in place. Its guard is `refresh`'s own: `CLAUDE_PLUGIN_ROOT` set, `$src` non-empty, `$inst` present. The record path is `side="$dir/statusline-identity"`.

- **`clean()`:** `LC_ALL=C tr -cd 'A-Za-z0-9 ._+-' | cut -c1-40` over the value.
- **The version:** the first `"version": "…"` in `.claude-plugin/plugin.json`, read with `sed -n`.
- **The date:** the first line of `CHANGELOG.md` that starts with the exact text `## [<version>] `, bracket and space included, so `9.8.70` is not `9.8.7`. Take its last whitespace-separated field (awk `$NF`) where it matches `^[0-9]{4}-[0-9]{2}-[0-9]{2}$`, else `unreleased`. Where `plugin.json` yields no version, write `plugin_version` and `plugin_date` empty.
- **The edition:** `head -n 1` of `edition`, cleaned, and `Shipwright` where the result is empty.
- **`installed_*`:** where `cmp -s "$src" "$inst"`, write the edition and `plugin_*` values. Otherwise carry each `installed_*` line the old record held, cleaned again, and write none it did not hold.
- **The write:** all lines to `"$side.tmp.$$"`, then `mv -f` over `$side`, then `rm -f` the temporary file.

Add one sentence to the header comment saying the hook also writes the identity record the status line's first line reads.

- [ ] **Step 5: Run it and see it pass**

Run: `bash scripts/selftests/statusline_refresh_selftest.sh`
Expected: `statusline refresh selftest: N passed, 0 failed`, exit 0. Running as root skips h15, and the output says so.

- [ ] **Step 6: Add the CI step.** Read `.github/workflows/validate-catalog.yml` with the Read tool, which loads the gates rules. Right after the step `Self-test the status line's plan usage`, add a step `Self-test the status line refresh hook`. Its comment names the failure modes: a record never written, a hand-edited copy marked as current, a value carrying an escape into the terminal, and a hook that needs `jq`. It runs `bash scripts/selftests/statusline_refresh_selftest.sh`.

- [ ] **Step 7: Commit**

```bash
git -C /home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity branch --show-current   # expect feat/statusline-identity
git add plugins/workflows-core/edition plugins/workflows-core/hooks/statusline-refresh.sh \
        scripts/selftests/statusline_refresh_selftest.sh .github/workflows/validate-catalog.yml
git commit -m "feat(workflows-core): the refresh hook writes the status line's identity record"
```

---

### Task 2: The identity line: edition, version and account

**Files:**
- Modify: `plugins/workflows-core/scripts/statusline-command.sh`: the header comment (lines 1–8); a new `IDENTITY LINE` section just above `# ══ LINE 1`; and the output block (from line 615)
- Modify: `scripts/selftests/statusline_selftest.sh`: the header comment; a `render_id` helper; the cases
- Modify: `.github/workflows/validate-catalog.yml`: rename the step to `Self-test the status line`, and add the identity line's failure modes to its comment

**Interfaces:**
- Consumes: the record from Task 1.
- Produces, in the script:
  - `_id_clean <value>`: prints the value with every `[[:cntrl:]]` character and every `\` removed;
  - `_id_older <a> <b>`: returns 0 when both match `^[0-9]+(\.[0-9]+)*$` and `a` is older than `b`, field by field, a missing field counting as 0; 1 otherwise;
  - four segment variables, `_id_edition_seg`, `_id_machine_seg`, `_id_container_seg` and `_id_account_seg`, joined in that order into `id_line` with ` ${PIPE} `, skipping empty ones. Task 3 fills the middle two.
- Produces, in the selftest: `render_id <setup|none> [VAR=value ...]`. Task 3 uses it.

- [ ] **Step 1: Read `plugins/workflows-core/scripts/statusline-command.sh` with the Read tool** (`.claude/rules/specs-git-selftest.md` says to do so before editing its selftest).

- [ ] **Step 2: Write the failing cases in `scripts/selftests/statusline_selftest.sh`**

The helper goes after the existing `render`. It unsets every identity and route variable, so the developer's own never reach a case, and it points the seam at an empty fixture root:

```bash
ID_VARS="AI_CONTAINER_NAME AI_CONTAINER_VERSION AI_MACHINE_NAME DEV_CONTAINER_MODE ANTHROPIC_API_KEY
  ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX CLAUDE_CODE_USE_FOUNDRY
  CLAUDE_CONFIG_DIR WORKFLOWS_STATUSLINE_PLAN_USAGE WORKFLOWS_STATUSLINE_TEST_ROOT"
mkdir -p "$work/idbin"; printf '#!/bin/sh\necho testbox.lan\n' > "$work/idbin/hostname"; chmod +x "$work/idbin/hostname"
# render_id <setup|none> [VAR=value ...]: RAW = the FIRST line as drawn, OUT = it without colour
# codes, ERR = stderr. <setup> is called with the case's HOME and fixture root.
render_id() {
  local setup="$1" h r u="" v; shift
  h=$(mktemp -d "$work/idhome.XXXXXX"); r=$(mktemp -d "$work/idroot.XXXXXX")
  [ "$setup" = none ] || "$setup" "$h" "$r"
  for v in $ID_VARS; do u="$u -u $v"; done
  RAW=$(printf '%s' "$PLAIN" | env $u PATH="$work/idbin:$work/bin:$PATH" HOME="$h" \
        WORKFLOWS_STATUSLINE_TEST_ROOT="$r" "$@" bash "$SCRIPT" 2>"$h/stderr" | head -n 1)
  OUT=$(printf '%s' "$RAW" | sed "s/${esc}\[[0-9;]*m//g"); ERR=$(cat "$h/stderr"); rm -rf "$h" "$r"
}
side() { local h="$1"; shift; mkdir -p "$h/.claude/dev-workflows"; printf '%s\n' "$@" > "$h/.claude/dev-workflows/statusline-identity"; }
prof() { printf '%s' "$2" > "$1/.claude.json"; }
```

The setups and cases. Each setup is a one-line function. `R` below abbreviates the six-key record. Every `render_id` is followed by `check "… nothing on stderr" '[ -z "$ERR" ]'`; that is written once here, not per case.

```bash
# s_current: R(Shipwright 1.111.0 2026-12-12 / Shipwright 1.111.0 2026-12-12)
check "id: a current copy draws edition, version and date"  'has "^⚓ Shipwright 1\.111\.0 \(2026-12-12\)"'
check "id: a current copy draws no behind marker"           '! has "available"'
# s_behind: installed 1.105.0 2026-11-20, plugin 1.111.0
check "id: a copy behind draws its version and the newer one" 'has "^⚓ Shipwright 1\.105\.0 ⚠ 1\.111\.0 available"'
check "id: a copy behind draws no date"                     '! has "2026-11-20"'
# s_fieldwise: installed 1.9.0, plugin 1.10.0
check "id: versions compare field by field"                 'has "1\.9\.0 ⚠ 1\.10\.0 available"'
# s_ahead: installed 1.10.0, plugin 1.9.0;  s_zero: installed 1.08.0, plugin 1.10.0
check "id: a copy newer than the plugin draws no marker"    '! has "available"'
check "id: a field with a leading zero compares in base 10" 'has "1\.08\.0 ⚠ 1\.10\.0 available"'
# s_noinstalled: edition and plugin_* only
check "id: no installed_version draws the marker after the edition" 'has "^⚓ Shipwright ⚠ 1\.111\.0 available"'
# s_otheredition: edition Shipwright, plugin 1.111.0; installed_edition Shipwright-ACME 1.42.0 2026-12-01
check "id: another edition's copy draws no marker"          '! has "available"'
# s_fork: R(Shipwright-ACME 1.42.0 2026-12-01 / same)
check "id: a fork draws its own label"                      'has "^⚓ Shipwright-ACME 1\.42\.0 \(2026-12-01\)"'
# s_unreleased: installed_date=unreleased
check "id: a working-tree install draws (unreleased)"       'has "1\.111\.0 \(unreleased\)"'
# none
check "id: no record draws no edition"                      '! has "⚓"'
# s_junk: lines "garbage", "=x", "evil=\$(touch $work/pwned)", "edition=Ship<ESC>X<BEL>wright",
#         "plugin_version=1.111.0<CR>", "installed_version=1.0\\033", "installed_date=x"
check "id: a junk record runs nothing"                      '[ ! -e "$work/pwned" ]'
check "id: no control character reaches the terminal"       '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]"'
# p_full: {"oauthAccount":{"displayName":"Ada","planDisplayName":"Ultra","organizationType":"claude_max","emailAddress":"ada@example.com"}}
check "id: the account draws name and plan"                 'has "👤 Ada · Ultra$"'
check "id: the email is never drawn"                        '! has "example\.com"'
# p_orgonly (organizationType claude_max, no planDisplayName); p_ent (claude_enterprise); p_odd (claude_foo)
check "id: claude_max maps to Max"                          'has "👤 Ada · Max$"'
check "id: claude_enterprise maps to Enterprise"            'has "👤 Ada · Enterprise$"'
check "id: an unknown organizationType is drawn as given"   'has "👤 Ada · claude_foo$"'
# p_nameonly
check "id: a name with no plan draws no separator"          'has "👤 Ada$"'
# none; p_notjson ("{oops"); p_string ({"oauthAccount":"x"})
check "id: no usable profile draws no account"              '! has "👤"'
# p_cfgdir: profile "Ada" under $HOME; run with CLAUDE_CONFIG_DIR="$work/cfgdir", whose .claude.json
#           (profile "Bea") the selftest writes once, before this case
#           (render_id makes the fixture root only after the arguments are fixed)
check "id: CLAUDE_CONFIG_DIR's .claude.json is the one read" 'has "👤 Bea" && ! has "Ada"'
# p_full + ANTHROPIC_API_KEY=sk-ant-selftest; + ANTHROPIC_AUTH_TOKEN=tok-selftest
check "id: an API key overrides the profile"                'has "👤 API key$" && ! has "Ada|selftest"'
# p_full + CLAUDE_CODE_USE_BEDROCK=1 / CLAUDE_CODE_USE_VERTEX=1 / CLAUDE_CODE_USE_FOUNDRY=1
check "id: Bedrock, Vertex, Foundry override the profile"   'has "👤 Bedrock$"'   # and Vertex, Foundry, one check each
# p_full + CLAUDE_CODE_USE_BEDROCK=1 ANTHROPIC_API_KEY=sk-ant-selftest
check "id: a provider wins over a key"                      'has "👤 Bedrock$"'
# p_full + CLAUDE_CODE_USE_BEDROCK=0, then =false
check "id: a provider variable set to 0 or false is unset"  'has "👤 Ada · Ultra$"'
```

The account is always the line's last segment, since Task 3's segments go before it, so the `$` anchors hold after Task 3 too. Leave the existing plan-usage cases untouched: they read the output's last line, which is still the rate-limit line.

- [ ] **Step 3: Run it and see it fail**

Run: `bash scripts/selftests/statusline_selftest.sh`
Expected: every `id:` case FAILs, except those asserting an absence and the stderr checks. Every existing case still passes.

- [ ] **Step 4: Implement the edition and account segments**

- **The record:** `$HOME/.claude/dev-workflows/statusline-identity`, read with `while IFS='=' read -r k v`. Only the six known keys are assigned, each through `_id_clean`.
- **`_id_edition_seg`**, where `edition` is non-empty: `⚓ <edition>`, then one of:
  - **behind** (the marker shows): `installed_version` is empty and `plugin_version` is not; or `installed_edition` equals `edition` and `_id_older installed_version plugin_version`. Draw ` <installed_version>` where present, then ` ⚠ <plugin_version> available` in yellow, with no date.
  - **otherwise:** ` <installed_version>` where present, and ` (<installed_date>)` where that is present.

  Dropping the date when behind follows the approved sketch's fourth line (§2). It is the shorter form, and the marker already says the copy is old.
- **`_id_account_seg`:** the route variables first, in the Global Constraints' order. Otherwise run one `jq -r` over the config file, 2>/dev/null. It reads `.oauthAccount` only where that is an object, and returns `displayName`, `planDisplayName` and `organizationType`, each `tostring`'d, joined by `\u001f`. Map the plan, clean each part, and draw `👤 <name> · <plan>`, `👤 <name>` or `👤 <plan>`.
- **The output block:** `id_line` goes first. Every later line is appended with `\n` only where `output` is already non-empty, the way lines 2 to 4 are now.
- **The header comment:** add "Identity line (drawn first): edition and version, machine, container, account". Label the existing lines as the four below it.

- [ ] **Step 5: Run it and see it pass**

Run: `bash scripts/selftests/statusline_selftest.sh`
Expected: `statusline selftest: N passed, 0 failed`, exit 0.

- [ ] **Step 6: Rename the CI step** to `Self-test the status line`. Add the identity line's failure modes to its comment: a record sourced rather than read, a stale profile shown under an API key, and an escape reaching the terminal through `printf '%b'`.

- [ ] **Step 7: Commit**

```bash
git -C /home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity branch --show-current
git add plugins/workflows-core/scripts/statusline-command.sh scripts/selftests/statusline_selftest.sh .github/workflows/validate-catalog.yml
git commit -m "feat(workflows-core): the status line draws the edition, version and account first"
```

---

### Task 3: The identity line: machine and container

**Files:**
- Modify: `plugins/workflows-core/scripts/statusline-command.sh` (the `IDENTITY LINE` section)
- Modify: `scripts/selftests/statusline_selftest.sh`

**Interfaces:**
- Consumes: `_id_clean`, `_id_machine_seg`, `_id_container_seg` and `render_id` from Task 2.
- Produces: the finished line, which Task 4's docs describe.

- [ ] **Step 1: Write the failing cases.** Fixture helpers take the case's fixture root `$2`:
  - `cg2 <root> <cpu.max> <memory.max>` writes `sys/fs/cgroup/cpu.max` and `memory.max`;
  - `cg1 <root> <quota> <period> <limit>` writes `sys/fs/cgroup/cpu/cpu.cfs_quota_us`, `cpu.cfs_period_us` and `sys/fs/cgroup/memory/memory.limit_in_bytes`;
  - `dk` touches `.dockerenv`;
  - `pm` makes `run/.containerenv`.

  `$work/nohost` holds a `hostname` that exits 1 and a `uname` that prints `fallbox.lan`. `$work/nonames` holds a `hostname` and a `uname` that both exit 1.

```bash
AI="AI_CONTAINER_NAME=webshop-48213 AI_CONTAINER_VERSION=v0.11.0-2-g6cd7e62 AI_MACHINE_NAME=workstation"
# none
check "ct: the host draws its short hostname and (host)"     'has "🖥 testbox \(host\)" && ! has "📦"'
# none, AI_MACHINE_NAME=studio
check "ct: AI_MACHINE_NAME names the host"                   'has "🖥 studio \(host\)"'
# c_v2 (cg2 "400000 100000" 8589934592), $AI, DEV_CONTAINER_MODE=restricted
check "ct: an AI-Container draws every field"                'has "🖥 workstation \| 📦 webshop-48213 v0\.11\.0\+2 🔒restricted 4cpu 8g"'
check "ct: an AI-Container is never (host)"                  '! has "\(host\)"'
check "ct: restricted is green"                              'printf "%s" "$RAW" | grep -q "38;2;0;200;80m🔒restricted"'
# c_v2, DEV_CONTAINER_MODE=open / discovery / weird
check "ct: open is red"                                      'printf "%s" "$RAW" | grep -q "38;2;220;40;20m🌐open"'
check "ct: discovery draws its mark"                         'has "🔍discovery"'
check "ct: an unknown mode is drawn plain"                   'has " weird " && ! has "[🔒🔍🌐]weird"'
# c_v2, DEV_CONTAINER_MODE=open only (an older launcher)
check "ct: a mode alone draws a container with no name"      'has "📦 container 🌐open 4cpu 8g" && ! has "🖥"'
# none, AI_CONTAINER_NAME=bookstore-ai-container
check "ct: a trailing -ai-container is stripped"             'has "📦 bookstore( |$)"'
# none, AI_CONTAINER_NAME=x AI_CONTAINER_VERSION=v1.2.3 / unknown / custom-build
check "ct: a version at its tag is drawn as given"           'has "📦 x v1\.2\.3"'
check "ct: unknown drops out"                                'has "📦 x( |$)" && ! has "unknown"'
check "ct: any other version is drawn as given"              'has "📦 x custom-build"'
# c_dk (dk + cg2 "150000 100000" 1610612736), no variables
check "ct: another container draws container and its limits" 'has "📦 container 1\.5cpu 1\.5g" && ! has "🖥|\(host\)"'
# c_pm (pm), AI_MACHINE_NAME=ws
check "ct: a podman container is a container too"            'has "🖥 ws \| 📦 container"'
# c_v2nolimit (dk + cg2 "max 100000" max)
check "ct: no limit draws no limit"                          'has "📦 container$"'
# c_v1 (dk + cg1 150000 100000 536870912);  c_v1nolimit (dk + cg1 -1 100000 9223372036854771712)
check "ct: cgroup v1 limits are read"                        'has "📦 container 1\.5cpu 512m"'
check "ct: cgroup v1 no limit draws no limit"                'has "📦 container$"'
# c_garbage (dk + cg2 "abc 0" "")
check "ct: garbage limits drop out"                          'has "📦 container$"'
# c_hostcg (cg2 "400000 100000" 8589934592, no marker, no variables)
check "ct: the host never draws limits"                      '! has "cpu|📦"'
# none, PATH="$work/nohost:$work/bin:$PATH"
check "ct: no hostname falls back to uname -n"               'has "🖥 fallbox \(host\)"'
# none, PATH="$work/nonames:$work/bin:$PATH"
check "ct: neither hostname nor uname drops the machine"     '! has "🖥"'
# none, AI_MACHINE_NAME set to: "box", ESC, "X", BEL; then to the text box\033X (a literal backslash)
check "ct: a control character or backslash in a variable never reaches the terminal" '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]"'
# Review Focus 1: export DEV_CONTAINER_MODE=open AI_MACHINE_NAME=leak in the selftest's own
# environment, render_id none, then unset them again
check "ct: the developer's own container variables never reach a case" 'has "🖥 testbox \(host\)"'
```

Every case also checks `[ -z "$ERR" ]`.

- [ ] **Step 2: Run it and see it fail**

Run: `bash scripts/selftests/statusline_selftest.sh`
Expected: every `ct:` case FAILs, except the absence-only ones. Every earlier case passes.

- [ ] **Step 3: Implement the machine and container segments in the `IDENTITY LINE` section**

- **Detection:** per Global Constraints, with `_sl_root="${WORKFLOWS_STATUSLINE_TEST_ROOT:-}"` prefixed to the two markers and to `/sys/fs/cgroup`. Explain the variable in a one-line comment.
- **`_id_machine_seg`:** `🖥 <name>`, plus ` (host)` on the host. The name is cut at its first dot and cleaned. Every `hostname`/`uname` call is `2>/dev/null`.
- **`_id_container_seg`**, in any container: `📦 <name>` followed by each non-empty part, space-separated: engine version (L5), mode mark (L4), CPUs, memory.
  - The name is `AI_CONTAINER_NAME` with one trailing `-ai-container` removed, cleaned. Where it comes out empty, the name is the word `container`.
  - L5: match `^(v?[0-9]+(\.[0-9]+)*)-([0-9]+)-g[0-9a-f]+$` from a variable, and draw `\1+\3`.
- **CPUs:** v2 `cpu.max` `<quota> <period>`, else v1 `cpu/cpu.cfs_quota_us` ÷ `cpu/cpu.cfs_period_us`. One `awk` reads the two numbers and prints `printf "%.1f"` of quota ÷ period, without a trailing `.0`, followed by `cpu`. It prints nothing when either value is not a positive number, which covers `max` and `-1`.
- **Memory:** v2 `memory.max`, else v1 `memory/memory.limit_in_bytes`. One `awk` prints nothing for a value that is not a positive number, or is at least 1152921504606846976 (2^60). Otherwise, at or above 1073741824 it prints GiB as `%.1f` without a trailing `.0` plus `g`; else whole MiB plus `m`.
- **Reads:** every file read is guarded by `[ -r ]` and `2>/dev/null`.

- [ ] **Step 4: Run it and see it pass**

Run: `bash scripts/selftests/statusline_selftest.sh`
Expected: `0 failed`, exit 0.

- [ ] **Step 5: Render it once by hand.** Run `echo '{"session_id":"x","model":{"display_name":"Opus"},"workspace":{"current_dir":"/tmp"}}' | bash plugins/workflows-core/scripts/statusline-command.sh | head -n 1`. Look at the line in this terminal; it prints the local account's display name, and that is expected. Do not paste the output into any file.

- [ ] **Step 6: Commit**

```bash
git -C /home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity branch --show-current
git add plugins/workflows-core/scripts/statusline-command.sh scripts/selftests/statusline_selftest.sh
git commit -m "feat(workflows-core): the identity line draws the machine and the container"
```

---

### Task 4: The install step, the docs and the release

**Files:**
- Modify: `plugins/workflows-core/commands/statusline.md` (frontmatter `description`; Phase 3)
- Modify: `plugins/workflows-core/docs/commands/statusline.md` (*What it produces*, *Updates*, a new *Identity line* section before *Usage limits*, and *Usage limits*' first sentence)
- Modify: `plugins/workflows-core/docs/reference/hooks.md` (the `statusline-refresh` row and its detailed section)
- Modify: `plugins/workflows-core/docs/getting-started.md:89`, `README.md:117`
- Modify: `plugins/workflows-core/CHANGELOG.md`, `plugins/workflows-core/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
- Modify: `.claude/rules/plugin-updates-coupling.md`, `.claude/rules/specs-git-selftest.md`

**Interfaces:**
- Consumes: the hook from Task 1, and the line from Tasks 2 and 3, as documented facts.

- [ ] **Step 1: Read `plugins/workflows-core/commands/statusline.md`, `plugins/workflows-core/CHANGELOG.md` and `.claude-plugin/marketplace.json` with the Read tool.** That loads the `workflows-core` rules and all twelve coupling rules files.

- [ ] **Step 2: Phase 3 runs the hook once.**
  - Append a paragraph to Phase 3, after the fingerprint paragraph: "Then write the status line's identity record by running the plugin's `statusline-refresh` hook once: `CLAUDE_PLUGIN_ROOT="${CLAUDE_PLUGIN_ROOT}" bash "${CLAUDE_PLUGIN_ROOT}/hooks/statusline-refresh.sh"`. It prints nothing and always exits 0. It writes `~/.claude/dev-workflows/statusline-identity`, from which the status line's first line reads the edition and version. Where it writes nothing, the next session start writes it."
  - In the frontmatter `description`, change `(session identity, git, context bar, cost, tokens, rate limits)` to `(edition, machine, container and account; session identity, git, context bar, cost, tokens, rate limits)`.
  - Name no `$VARIABLE` in this file (check 5).

- [ ] **Step 3: The docs page `docs/commands/statusline.md`.** Add `## Identity line` after `## Updates`.
  - **What it is for:** telling sessions apart at a glance, the original from a fork and the host from a container (M1).
  - **A text sketch:** the four §2 lines in a fenced block, with `│` replaced by `|`.
  - **A table** `| Segment | Shows | From | Drops out when |`, one row each for: edition and version; behind marker; machine; container; account. Every cell stays at or under 200 characters.
  - **The variables:**
    - `AI_MACHINE_NAME` is set on the host, in the shell or in the AI-Containers launcher's machine-local `sandbox.local.env`. It is read on the host too.
    - `AI_CONTAINER_NAME`, `AI_CONTAINER_VERSION` and `DEV_CONTAINER_MODE` are set by the AI-Containers launcher.
    - The route variables are `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and the three `CLAUDE_CODE_USE_*`.
    - `CLAUDE_CONFIG_DIR` selects which `.claude.json` is read.
  - **The limit, stated plainly:** an `apiKeyHelper` setting and a gateway's base URL are not detected. There, the plan shown is the last claude.ai login's.
  - **Editions:** the label comes from the plugin's `edition` file. A fork sets its own, and the repository's contributing guide says how; name it in words, not as a link (check 27). One home draws one status line, the one from whichever edition last ran `/workflows-core:statusline`. The behind marker never compares two editions.
  - **Other sentences on the page:**
    - In *Updates*, add a sentence on the identity record the hook writes at each session start, and that a status line installed before 1.111.0 shows no edition until the first session start after the update.
    - In *What it produces*, add the record to what the command writes under `~/.claude/dev-workflows/`.
    - Change *Usage limits*' "The status line's fourth line" to "The status line's last line".

- [ ] **Step 4: `docs/reference/hooks.md`.** The `statusline-refresh` table row reads: "Replaces the status line `/workflows-core:statusline` installed with the script this plugin version ships, where the installed copy is unedited, and writes the identity record the status line's first line reads." Its detailed section (find it with `grep -n 'statusline-refresh' plugins/workflows-core/docs/reference/hooks.md`) gets a paragraph on the record:
  - its path and six keys;
  - when `installed_*` follows the shipped script;
  - that it reads `plugin.json`, `CHANGELOG.md` and `edition` without `jq`;
  - that it sanitises values.

- [ ] **Step 5: The two contents lists.** In `plugins/workflows-core/docs/getting-started.md:89` and `README.md:117`, add "edition, machine, container, account" to the list of what the status line shows.

- [ ] **Step 6: The release.**
  - **Versions:** set `plugin.json` and the `marketplace.json` entry to `1.111.0`.
  - **Changelog:** add `## [1.111.0] — <today, YYYY-MM-DD>` above `## [1.110.0]`, with `### Added` bullets for: the identity line and its segments; the hook's record; the `edition` file; Phase 3 running the hook. One sentence says the container name, engine version and machine fields need an AI-Containers launcher that passes them, and that without one an AI-Container still draws its mode and limits.
  - **Coupling:** in `.claude/rules/plugin-updates-coupling.md`, add a bullet: "**Update `workflows-core` to 1.111.0 alone**: no dependent changes …". It says nothing in the family reads the record or the `edition` file but this plugin's own script and hook, and repeats the launcher sentence. Check the file stays under 20,000 characters (`wc -c`).
  - **Selftest rules:** in `.claude/rules/specs-git-selftest.md`, the paragraph naming `statusline_selftest.sh` also names `scripts/selftests/statusline_refresh_selftest.sh` as the refresh hook's, run in CI as `bash scripts/selftests/statusline_refresh_selftest.sh`. Before editing it, Read `plugins/workflows-core/hooks/statusline-refresh.sh`.

- [ ] **Step 7: The claim sweep** (`.claude/rules/claim-sweep.md`). Count each of these before and after the edits. Read every hit's paragraph and confirm it is true of the shipped behaviour.
  - `grep -rn 'statusline-refresh' plugins README.md CLAUDE.md .claude/rules docs/maintainers | grep -v CHANGELOG`;
  - `grep -rn 'fourth line\|four lines' plugins README.md CLAUDE.md .claude/rules docs/maintainers | grep -v CHANGELOG`. Expect 0 hits after the edit.
  - `grep -rn 'only change the command makes\|writes only under' plugins/workflows-core`. Expect both still true: the record is under `~/.claude/`.

- [ ] **Step 8: Run the docs gates**

Run: `./scripts/check-docs.sh --root . && python3 scripts/validate-catalog.py && ./scripts/check-id-grammar.sh --root . && ./scripts/check-id-grammar.sh --baseline; echo "EXIT=$?"`
Expected: `EXIT=0`, and `PASS: docs are consistent` among the output.

- [ ] **Step 9: Commit**

```bash
git -C /home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity branch --show-current
git add plugins/workflows-core README.md .claude-plugin/marketplace.json .claude/rules/plugin-updates-coupling.md .claude/rules/specs-git-selftest.md
git commit -m "release: workflows-core 1.111.0 — the status line's identity line"
```

---

### Task 5: The forking guide

**Files:**
- Create: `CONTRIBUTING.md` (repository root)
- Modify: `README.md` (root): a one-line pointer under `## Adding new plugins`

- [ ] **Step 1: Write `CONTRIBUTING.md`.** It has a one-line introduction, then a section `## Forking Shipwright for an organisation` that says:
  - **What to change:** set `plugins/workflows-core/edition` to the fork's own label, such as `Shipwright-ACME`. It changes the first segment of the status line's first line, and nothing else reads it.
  - **A fork that merges or rebases upstream** has nothing more to do, since upstream never edits that file after creating it.
  - **A fork that ports by copying plugin trees across** keeps its own `edition` on every port, as it keeps its own `plugin.json` and `CHANGELOG.md`. Copied over, the label reads `Shipwright` and the fork passes for the original.
  - **One home draws one status line:** the one from whichever edition last ran `/workflows-core:statusline`. To see the original and a fork side by side, run them in separate AI-Container groups (`AI_CONTAINER_GROUP`) or separate homes. The behind marker never compares two editions' versions.

  Name no company: `ACME` is the only example.

- [ ] **Step 2: Link it.** Under `## Adding new plugins` in the root `README.md`, add a line: "Forking the marketplace for an organisation? See [CONTRIBUTING.md](CONTRIBUTING.md)."

- [ ] **Step 3: Check the names and the gates**

Run: `./scripts/check-docs.sh --root .; echo "EXIT=$?"`
Expected: `EXIT=0`. Check 14 and check 19 read `CONTRIBUTING.md`, which is the organisation-name scan.

- [ ] **Step 4: Commit**

```bash
git -C /home/ihudak/dev/ai-tools/shipwright/.worktrees/statusline-identity branch --show-current
git add CONTRIBUTING.md README.md
git commit -m "docs: a forking guide, and the edition label a fork sets"
```

---

### Task 6: ai-containers: the launcher passes the three variables

Independent of Tasks 1–5. It can run before them or alongside.

**Files**, all in the `ai-containers` worktree:
- Modify: `sandbox.sh`: just before `local launcher_env=(` (about line 9724 on `origin/main` 78f2b2b3), and inside that array
- Modify: `sandbox-common.sh`: `env_key_machine_only()`
- Create: `tests/test-identity-env.sh`
- Modify: `tests/test-env-file.sh`: an E-case beside E5's `GIT_USER_INITIALS`, and `AI_MACHINE_NAME` in its `unset` line
- Modify: `tests/test-sandbox-env.sh`: a case beside the `GIT_USER_INITIALS` local-only one
- Modify: `AGENTS.md`: a row in *Key env vars for `sandbox.sh`* after `GIT_USER_INITIALS`, and the two launcher-set names beside `HOST_WORKSPACE_DIR` wherever AGENTS.md or `docs/` lists what the launcher sets in the container (`git grep -n HOST_WORKSPACE_DIR -- AGENTS.md docs`)
- Modify: `docs/configuration.md`: a row after `GIT_USER_INITIALS`
- Modify: `CHANGELOG.md`: a bullet under `## Unreleased` → `### Added`

**Interfaces:**
- Produces, inside the container: `AI_CONTAINER_NAME`, `AI_CONTAINER_VERSION` and `AI_MACHINE_NAME` (design §6), which Task 3 reads.

- [ ] **Step 1: Make the worktree.** It goes outside the other agent's checkout, so their `git status` never shows it.

```bash
git -C /home/ihudak/dev/ai-tools/ai-containers fetch origin main
git -C /home/ihudak/dev/ai-tools/ai-containers worktree add -b feat/statusline-identity-env \
    /home/ihudak/dev/ai-tools/ai-containers-worktrees/statusline-identity-env origin/main
cd /home/ihudak/dev/ai-tools/ai-containers-worktrees/statusline-identity-env
```

- [ ] **Step 2: Write the failing test `tests/test-identity-env.sh`**, built on `tests/test-container-name.sh`'s scaffold: the same `unset` line plus `AI_MACHINE_NAME`, a fake `docker` capturing the run arguments, and the `name_for` launch. Add a fake `hostname` in `$TMP/bin` that prints `testbox.lan`. Cases:

```bash
has_arg() { grep -qxF -- "$1" "$CAPTURE"; }
n="$(name_for myproj)"
has_arg "AI_CONTAINER_NAME=$n"           && pass "AI_CONTAINER_NAME is the --name ($n)"     || fail "AI_CONTAINER_NAME is the --name"
has_arg "AI_MACHINE_NAME=testbox"        && pass "no AI_MACHINE_NAME passes the short hostname" || fail "AI_MACHINE_NAME defaults to the short hostname"
want="$( source "$ENGINE/version.sh"; version_engine "$ENGINE" 2>/dev/null )"
has_arg "AI_CONTAINER_VERSION=$want"     && pass "AI_CONTAINER_VERSION is what --version reports ($want)" || fail "AI_CONTAINER_VERSION ($want)"
AI_MACHINE_NAME=studio name_for myproj >/dev/null
has_arg "AI_MACHINE_NAME=studio"         && pass "the host's AI_MACHINE_NAME wins"           || fail "the host's AI_MACHINE_NAME wins"
CONTAINER_NAME=chosen name_for myproj >/dev/null
has_arg "AI_CONTAINER_NAME=chosen"       && pass "a chosen CONTAINER_NAME is passed"         || fail "a chosen CONTAINER_NAME is passed"
```

It ends as its siblings do: a `fails` count and `exit $(( fails > 0 ))`.

- [ ] **Step 3: Add the filter and env-file cases.**
  - In `tests/test-env-file.sh`, a `container.env` holding `AI_CONTAINER_NAME=spoof`, `AI_CONTAINER_VERSION=spoof` and `AI_MACHINE_NAME=spoof`: each is warned "the launcher sets <NAME> itself", and the docker arguments carry the launcher's values, never `spoof`.
  - In `tests/test-sandbox-env.sh`, mirroring the `GIT_USER_INITIALS` case at about line 244: `AI_MACHINE_NAME` is taken from `sandbox.local.env` and never from `sandbox.env`.

- [ ] **Step 4: Run them and see them fail**

Run: `./tests/run-all.sh identity-env; ./tests/run-all.sh env-file; ./tests/run-all.sh sandbox-env`
Expected: FAIL lines on the new cases, and none elsewhere.

- [ ] **Step 5: Implement**
  - **`sandbox-common.sh`:** add `AI_MACHINE_NAME` to `env_key_machine_only`'s case list, and name it in the comment above, beside `GIT_USER_INITIALS`.
  - **`sandbox.sh`, before `launcher_env`:**
    - `machine_name="${AI_MACHINE_NAME:-}"`. Where it is empty, use `hostname -s 2>/dev/null || uname -n 2>/dev/null`, cut at its first dot.
    - `engine_version` is `version_engine` over the directory that `./sandbox.sh --version` hands `version_report` (`script_dir`, at about line 9849). Confirm it is in scope at this point, else derive it the same way. Call it with `2>/dev/null`, and use `unknown` where it fails.
  - **`launcher_env`:** add `-e AI_CONTAINER_NAME="$container_name"`, `-e AI_CONTAINER_VERSION="$engine_version"` and `-e AI_MACHINE_NAME="$machine_name"`, with a two-line comment naming the status line that reads them.

  `container_env_filter` refuses the three names from `container.env` with no further edit.

- [ ] **Step 6: Document**
  - **`AGENTS.md`'s table row:** `| \`AI_MACHINE_NAME\` | This machine's name, shown by the AI workflow plugins' status line inside the container. Machine-only: from \`sandbox.local.env\` or the shell, never \`sandbox.env\`. | the host's short hostname | forwarded |`. The same row goes in `docs/configuration.md`.
  - **The launcher-set names:** name `AI_CONTAINER_NAME` (the `--name`) and `AI_CONTAINER_VERSION` (the engine version `--version` reports) beside `HOST_WORKSPACE_DIR`, wherever those docs list it.
  - **`CHANGELOG.md`:** under `## Unreleased` → `### Added`, one bullet naming the three variables and what reads them.

- [ ] **Step 7: Run the tests and the repository's own checks**

Run, each on its own line: `./tests/run-all.sh identity-env`, `./tests/run-all.sh env-file`, `./tests/run-all.sh sandbox-env`, `./tests/run-all.sh container-name`, `./tests/run-all.sh docs`, `./tests/run-all.sh code-references`, `./tests/run-all.sh bash-dialect-lint`. If `shellcheck` is installed, also run `shellcheck sandbox.sh sandbox-common.sh tests/test-identity-env.sh`.
Expected: each exits 0 and prints no `FAIL:` line.

- [ ] **Step 8: Commit** in the ai-containers worktree:

```bash
git branch --show-current     # expect feat/statusline-identity-env
git add sandbox.sh sandbox-common.sh tests/test-identity-env.sh tests/test-env-file.sh tests/test-sandbox-env.sh AGENTS.md docs/configuration.md CHANGELOG.md
git commit -m "feat: pass AI_CONTAINER_NAME, AI_CONTAINER_VERSION and AI_MACHINE_NAME to the container"
```

---

### Task 7: The whole branch, verified

- [ ] **Step 1: Run every CI gate as one chain** in the shipwright worktree. Build the chain from `.github/workflows/validate-catalog.yml`'s `run:` steps in order (`grep -n 'run:' .github/workflows/validate-catalog.yml`), joined with `&&`, with `ASSERT_PUBLISHED` unset. End it with `; echo "EXIT=$?"`.
Expected: `EXIT=0`. The two status line selftests are among the steps.

- [ ] **Step 2: Validate the plugin.** Run: `claude plugin validate plugins/workflows-core`. Expected: no error.

- [ ] **Step 3: Exercise the hook end to end on a throwaway home**, from the worktree's root:

```bash
h=$(mktemp -d); mkdir -p "$h/.claude/dev-workflows"
cp plugins/workflows-core/scripts/statusline-command.sh "$h/.claude/dev-workflows/"
HOME="$h" CLAUDE_PLUGIN_ROOT="$PWD/plugins/workflows-core" bash plugins/workflows-core/hooks/statusline-refresh.sh
cat "$h/.claude/dev-workflows/statusline-identity"; rm -rf "$h"
```

Expected: six lines, with `edition=Shipwright` and `plugin_version=1.111.0`, and `plugin_date` set to the CHANGELOG's date.

- [ ] **Step 4: Report, then offer the finish.** Tell the user:
  - the two branches, `feat/statusline-identity` in shipwright and `feat/statusline-identity-env` in ai-containers, with their commits;
  - every gate's result.

  Then follow superpowers:finishing-a-development-branch. Push and pull requests wait for the user's word, and each repository gets its own.
