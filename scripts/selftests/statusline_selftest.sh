#!/usr/bin/env bash
# Self-test of the status line (workflows-core's statusline-command.sh): the opt-in
# WORKFLOWS_STATUSLINE_PLAN_USAGE=1 line drawn from a cached reply of the account's usage
# endpoint, and the identity line drawn first (edition and version, machine, container,
# account), from the record the refresh hook writes, the environment, stubbed cgroup and
# marker files, and the Claude config file. The identity cases run under render_id, which
# unsets every identity and route variable so the developer's own never reach a case; one
# renders with a PATH of symlinks that holds no jq.
#
# Each case renders the shipped script with a HOME of its own that holds only the cache
# and a fresh fetch stamp. The stamp is what keeps the script from fetching: it fetches at
# most once every five minutes, timed by it. So that a script whose throttle regressed
# still reads no credential and reaches no network, `curl` and `security` are stubs on
# PATH that fail and leave a mark, and the last case checks no case left one. Every reset
# time is computed from the clock, two days ahead. It lives outside the plugin, so it
# never ships in a user's plugin cache. Needs bash, jq and python3.
#
# Usage: bash scripts/selftests/statusline_selftest.sh   — exit 0 when every case passes.
set -u
unset WATCHBILL_TEST_HOME

here=$(cd "$(dirname "$0")" && pwd)
SCRIPT="$here/../../plugins/workflows-core/scripts/statusline-command.sh"
[ -f "$SCRIPT" ] || { echo "statusline selftest: no script at $SCRIPT" >&2; exit 2; }
for tool in jq python3; do
  command -v "$tool" >/dev/null 2>&1 || { echo "statusline selftest: needs $tool" >&2; exit 2; }
done

work=$(mktemp -d "${TMPDIR:-/tmp}/statusline-selftest.XXXXXX")
trap 'rm -rf "$work"' EXIT
esc=$(printf '\033')
pass=0
fail=0

mkdir -p "$work/bin"
for stub in curl security; do
  printf '#!/bin/sh\ntouch "%s/called-%s"\nexit 1\n' "$work" "$stub" > "$work/bin/$stub"
  chmod +x "$work/bin/$stub"
done

reset_iso=$(python3 -c 'import datetime as d; print((d.datetime.now(d.timezone.utc) + d.timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S.794445+00:00"))')
reset_epoch=$(python3 -c 'import time; print(int(time.time()) + 2 * 86400)')

# The fields the script reads, in the shapes one account's reply carried on
# 2026-11-14: its Fable limit only in `limits`, as a weekly_scoped entry.
jq -n --arg r "$reset_iso" '{
  five_hour: null,
  seven_day: {utilization: 35.0, resets_at: $r},
  seven_day_opus: null,
  seven_day_sonnet: null,
  some_internal_name: null,
  extra_usage: {is_enabled: false, monthly_limit: null, used_credits: null},
  limits: [
    {kind: "weekly_all", group: "weekly", percent: 35, resets_at: $r, scope: null, is_active: true},
    {kind: "weekly_scoped", group: "weekly", percent: 25, resets_at: $r,
     scope: {model: {id: null, display_name: "Fable"}, surface: null}, is_active: false}
  ]
}' > "$work/account.json"
jq --arg r "$reset_iso" '. + {seven_day_fable: {utilization: 40.0, resets_at: $r}}' \
  "$work/account.json" > "$work/both.json"
jq --arg r "$reset_iso" '. + {seven_day_claude_opus: {utilization: 40.0, resets_at: $r}}
  | .limits += [{kind: "weekly_scoped", percent: 25, resets_at: $r,
                 scope: {model: {display_name: "Claude Opus"}, surface: null}}]' \
  "$work/account.json" > "$work/alike.json"
jq --argjson e "$reset_epoch" '.limits += [
    {kind: "weekly_scoped", percent: 5, scope: "weird"},
    {kind: "weekly_scoped", percent: 7, scope: {model: null, surface: "cowork"}},
    {kind: "weekly_scoped", percent: 8, scope: {model: {display_name: "Sonnet"}, surface: "cowork"}},
    {kind: "session_scoped", percent: 9, scope: {model: {display_name: "Opus"}}},
    {kind: "weekly_scoped", percent: null, scope: {model: {display_name: "Haiku"}}},
    {kind: "weekly_scoped", percent: 4, scope: {model: "Fable"}},
    {kind: "weekly_scoped", percent: 6, scope: {model: {display_name: ""}}},
    {kind: "weekly_scoped", percent: 6, scope: {model: {display_name: "!!"}}},
    {kind: "weekly_scoped", percent: 12, resets_at: ($e + 0.794), scope: {model: {display_name: "Test Model"}}},
    {kind: "weekly_scoped", percent: 3, scope: {model: {display_name: "Ópus"}}},
    "junk"]' "$work/account.json" > "$work/odd.json"
jq '.limits = "notalist"' "$work/account.json" > "$work/notlist.json"
jq '.extra_usage = {is_enabled: true, monthly_limit: 100000, used_credits: 42554,
                    utilization: null, currency: "USD", decimal_places: 2}' \
  "$work/account.json" > "$work/budget.json"
jq '.extra_usage = {is_enabled: true, monthly_limit: 100000, used_credits: "42554",
                    currency: "USD", decimal_places: 2}' \
  "$work/account.json" > "$work/budgetbad.json"

PLAIN='{"session_id":"selftest","model":{"display_name":"Opus"},"workspace":{"current_dir":"/nonexistent"}}'
WITH7D=$(jq -cn --argjson e "$reset_epoch" '{session_id: "selftest", model: {display_name: "Opus"},
  workspace: {current_dir: "/nonexistent"}, rate_limits: {seven_day: {used_percentage: 35, resets_at: $e}}}')

# render <cache> <stdin-json> [age-seconds]: OUT = the last line, colours stripped; ERR = stderr
render() {
  local h
  h=$(mktemp -d "$work/home.XXXXXX")
  mkdir -p "$h/.claude/dev-workflows"
  cp "$1" "$h/.claude/dev-workflows/plan-usage.json"
  touch "$h/.claude/dev-workflows/plan-usage.attempt"
  if [ -n "${3:-}" ]; then
    python3 -c 'import os, sys, time; t = time.time() - int(sys.argv[2]); os.utime(sys.argv[1], (t, t))' \
      "$h/.claude/dev-workflows/plan-usage.json" "$3"
  fi
  OUT=$(printf '%s' "$2" | env -u CLAUDE_CONFIG_DIR PATH="$work/bin:$PATH" HOME="$h" \
        WORKFLOWS_STATUSLINE_PLAN_USAGE=1 bash "$SCRIPT" 2>"$h/stderr" \
        | sed "s/${esc}\[[0-9;]*m//g" | tail -n 1)
  ERR=$(cat "$h/stderr")
  rm -rf "$h"
}

check() { # check <name> <command over $OUT and $ERR>
  if eval "$2"; then
    pass=$((pass + 1)); echo "ok   $1"
  else
    fail=$((fail + 1)); echo "FAIL $1"; echo "     line:   $OUT"
    [ -n "$ERR" ] && echo "     stderr: $(printf '%s' "$ERR" | head -c 300)"
  fi
}
# has <ERE>: what the line draws, with its sign, label or unit: the line of render_raw holds this machine's name and system too,
# and a name such as cw711-71c292f1 or pipelines-2 holds bare digits and words.
has() { printf '%s' "$OUT" | grep -qE "$1"; }
count() { printf '%s' "$OUT" | grep -oE "$1" | wc -l | tr -d ' '; }

# A bare 7d bar: "7d" not preceded by a dash, so 7d-fable is not one.
BARE7D='(^|[^-])7d [^ ]+ [0-9]+%'

render "$work/account.json" "$PLAIN"
check "a cached reply renders with nothing on stderr (GNU stat reads -f as file-system status)" '[ -z "$ERR" ]'
check "the weekly window is drawn"                         'has "(^|[^-])7d [^ ]+ 35%"'
check "a limit listed only in limits is drawn as 7d-fable" 'has "7d-fable [^ ]+ 25%"'
check "its reset is drawn"                                 'has "7d-fable [^|]*resets"'

# a reset a day or more away is drawn in days, a nearer one in hours; five minutes spare for a slow run
resets_in() { jq -cn --argjson e "$(( $(date +%s) + $1 * 3600 + 300 ))" '{session_id: "selftest", model: {display_name: "Opus"},
  workspace: {current_dir: "/nonexistent"}, rate_limits: {seven_day: {used_percentage: 35, resets_at: $e}}}'; }
for want in "98 4d2h" "30 1d6h" "24 1d0h" "23 23h[0-5]m"; do
  render "$work/account.json" "$(resets_in "${want% *}")"
  check "a reset ${want% *} hours away reads ${want#* }"    'has "resets ${want#* }"'
done

render "$work/account.json" "$WITH7D"
check "a 7d window Claude Code passed is not drawn twice"  '[ "$(count "$BARE7D")" = 1 ]'
check "7d-fable is drawn beside it"                        'has "7d-fable"'

render "$work/both.json" "$PLAIN"
check "a window sent in both forms is drawn once"          '[ "$(count "7d-fable")" = 1 ]'
check "the seven_day_* field is the one drawn"             'has "7d-fable [^ ]+ 40%"'

render "$work/alike.json" "$PLAIN"
check "a field and an entry spelt alike (claude_opus, Claude Opus) are one window" \
      '[ "$(count "7d-claude-opus")" = 1 ] && has "7d-claude-opus [^ ]+ 40%"'

render "$work/odd.json" "$PLAIN"
check "malformed limits entries put nothing on stderr"     '[ -z "$ERR" ]'
check "malformed limits entries leave the rest drawn"      'has "7d-fable [^ ]+ 25%" && has "$BARE7D"'
check "an unknown kind, a surface scope, no model, no percent or no name is not drawn" \
      '! has "cowork|weird|-opus|7d-sonnet|7d-haiku|7d- "'
check "a numeric reset with a fraction is drawn"           'has "7d-test-model [^|]*resets"'
check "a name outside ASCII keeps its letters"             'has "7d-Ópus "'

render "$work/notlist.json" "$PLAIN"
check "limits that is no list leaves the rest drawn"       'has "$BARE7D"'

render "$work/budget.json" "$PLAIN"
check "a monthly budget draws its usage bar"               'has "usage [^ ]+ 43% [$]425[.]54 / [$]1000[.]00 monthly"'

render "$work/budgetbad.json" "$PLAIN"
check "a malformed budget leaves the other bars drawn"     'has "7d-fable" && has "$BARE7D"'

render "$work/account.json" "$PLAIN" 4000
check "a cache over an hour old is not drawn"              '! has "7d"'

# ── the identity line ────────────────────────────────────────────────────────
ID_VARS="AI_CONTAINER_NAME AI_CONTAINER_VERSION AI_MACHINE_NAME DEV_CONTAINER_MODE ANTHROPIC_API_KEY
  ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX CLAUDE_CODE_USE_FOUNDRY
  CLAUDE_CONFIG_DIR WORKFLOWS_STATUSLINE_PLAN_USAGE WORKFLOWS_STATUSLINE_TEST_ROOT"
mkdir -p "$work/idbin"; printf '#!/bin/sh\necho testbox.lan\n' > "$work/idbin/hostname"; chmod +x "$work/idbin/hostname"
# uname fails by default, so a case draws no platform unless it gives one
printf '#!/bin/sh\nexit 1\n' > "$work/idbin/uname"; chmod +x "$work/idbin/uname"
# render_id <setup|none> [VAR=value ...]: RAW = the FIRST line as drawn, OUT = it without colour
# codes, ERR = stderr. <setup> is called with the case's HOME and fixture root.
render_id() {
  local setup="$1" h r u="" v; shift
  h=$(mktemp -d "$work/idhome.XXXXXX"); r=$(mktemp -d "$work/idroot.XXXXXX")
  [ "$setup" = none ] || "$setup" "$h" "$r"
  for v in $ID_VARS; do u="$u -u $v"; done
  RAW=$(printf '%s' "$PLAIN" | env $u PATH="$work/idbin:$work/bin:$PATH" HOME="$h" \
        WORKFLOWS_STATUSLINE_TEST_ROOT="$r" "$@" bash "$SCRIPT" 2>"$h/stderr" | sed -n 1p)
  OUT=$(printf '%s' "$RAW" | sed "s/${esc}\[[0-9;]*m//g"); ERR=$(cat "$h/stderr"); rm -rf "$h" "$r"
}
# idr: render_id, then the stderr check every identity case carries
idr() { render_id "$@"; check "id: nothing on stderr ($1)" '[ -z "$ERR" ]'; }
side() { local h="$1"; shift; mkdir -p "$h/.claude/dev-workflows"; printf '%s\n' "$@" > "$h/.claude/dev-workflows/statusline-identity"; }
prof() { printf '%s' "$2" > "$1/.claude.json"; }
# rec <home> <edition> <plugin_version> <plugin_date> <installed_edition> <installed_version> <installed_date>
rec() { side "$1" "edition=$2" "plugin_version=$3" "plugin_date=$4" "installed_edition=$5" "installed_version=$6" "installed_date=$7"; }
s_current()      { rec "$1" Shipwright 1.111.0 2026-12-12 Shipwright 1.111.0 2026-12-12; }
s_behind()       { rec "$1" Shipwright 1.111.0 2026-12-12 Shipwright 1.105.0 2026-11-20; }
s_fieldwise()    { rec "$1" Shipwright 1.10.0 2026-12-12 Shipwright 1.9.0 2026-11-20; }
s_ahead()        { rec "$1" Shipwright 1.9.0 2026-12-12 Shipwright 1.10.0 2026-11-20; }
s_zero()         { rec "$1" Shipwright 1.10.0 2026-12-12 Shipwright 1.08.0 2026-11-20; }
s_noinstalled()  { side "$1" edition=Shipwright plugin_version=1.111.0 plugin_date=2026-12-12; }
s_otheredition() { rec "$1" Shipwright 1.111.0 2026-12-12 Shipwright-ACME 1.42.0 2026-12-01; }
s_otheredition_nodate() { rec "$1" Shipwright 1.111.0 "" Shipwright-ACME 1.42.0 2026-12-01; }
s_rc()           { rec "$1" Shipwright 1.111.0 2026-12-12 Shipwright 1.2.3-rc1 2026-11-20; }
# a UTF-8 C1 control (U+009B, CSI: bytes C2 9B) inside a value, beside an é that must survive
s_c1()           { side "$1" $'edition=Ship\xc2\x9b31mwright\xc3\xa9' plugin_version=1.111.0 plugin_date=2026-12-12; }
s_fork()         { rec "$1" Shipwright-ACME 1.42.0 2026-12-01 Shipwright-ACME 1.42.0 2026-12-01; }
s_unreleased()   { rec "$1" Shipwright 1.111.0 2026-12-12 Shipwright 1.111.0 unreleased; }
s_junk() {
  side "$1" garbage "=x" "evil=\$(touch $work/pwned)" $'edition=Ship\033X\007wright' \
    $'plugin_version=1.111.0\r' 'installed_version=1.0\033' installed_date=x
}
p_full()     { prof "$1" '{"oauthAccount":{"displayName":"Ada","planDisplayName":"Ultra","organizationType":"claude_max","emailAddress":"ada@example.com"}}'; }
p_orgonly()  { prof "$1" '{"oauthAccount":{"displayName":"Ada","organizationType":"claude_max"}}'; }
p_ent()      { prof "$1" '{"oauthAccount":{"displayName":"Ada","organizationType":"claude_enterprise"}}'; }
p_odd()      { prof "$1" '{"oauthAccount":{"displayName":"Ada","organizationType":"claude_foo"}}'; }
p_nameonly() { prof "$1" '{"oauthAccount":{"displayName":"Ada"}}'; }
p_notjson()  { prof "$1" '{oops'; }
p_string()   { prof "$1" '{"oauthAccount":"x"}'; }
p_ctl()      { prof "$1" '{"oauthAccount":{"displayName":"A\u001fd\na","planDisplayName":"Ul\u0007tr\u009ba"}}'; }
mkdir -p "$work/cfgdir"
printf '%s' '{"oauthAccount":{"displayName":"Bea"}}' > "$work/cfgdir/.claude.json"

cg2() { mkdir -p "$1/sys/fs/cgroup"; printf '%s\n' "$2" > "$1/sys/fs/cgroup/cpu.max"; printf '%s\n' "$3" > "$1/sys/fs/cgroup/memory.max"; }
cg1() { mkdir -p "$1/sys/fs/cgroup/cpu" "$1/sys/fs/cgroup/memory"; printf '%s\n' "$2" > "$1/sys/fs/cgroup/cpu/cpu.cfs_quota_us"
  printf '%s\n' "$3" > "$1/sys/fs/cgroup/cpu/cpu.cfs_period_us"; printf '%s\n' "$4" > "$1/sys/fs/cgroup/memory/memory.limit_in_bytes"; }
dk() { : > "$1/.dockerenv"; }
pm() { mkdir -p "$1/run"; : > "$1/run/.containerenv"; }
c_v2()        { cg2 "$2" "400000 100000" 8589934592; }
c_dk()        { dk "$2"; cg2 "$2" "150000 100000" 1610612736; }
c_pm()        { pm "$2"; }
c_v2nolimit() { dk "$2"; cg2 "$2" "max 100000" max; }
c_v1()        { dk "$2"; cg1 "$2" 150000 100000 536870912; }
c_v1nolimit() { dk "$2"; cg1 "$2" -1 100000 9223372036854771712; }
c_garbage()   { dk "$2"; cg2 "$2" "abc 0" ""; }
c_period0()   { dk "$2"; cg2 "$2" "100000 0" ""; }
c_hostcg()    { cg2 "$2" "400000 100000" 8589934592; }
mkdir -p "$work/nohost" "$work/nonames"
printf '#!/bin/sh\nexit 1\n' > "$work/nohost/hostname"; printf '#!/bin/sh\necho fallbox.lan\n' > "$work/nohost/uname"
printf '#!/bin/sh\nexit 1\n' > "$work/nonames/hostname"; cp "$work/nonames/hostname" "$work/nonames/uname"
chmod +x "$work/nohost"/* "$work/nonames"/*

idr s_current
check "id: a current copy draws edition, version and date"  'has "^⚓ Shipwright 1\.111\.0 \(2026-12-12\)"'
check "id: a current copy draws no behind marker"           '! has "available"'
idr s_behind
check "id: a copy behind draws its version and the newer one" 'has "^⚓ Shipwright 1\.105\.0 ⚠ 1\.111\.0 available"'
check "id: a copy behind draws no date"                     '! has "2026-11-20"'
check "id: the behind marker is yellow"                     'printf "%s" "$RAW" | grep -q "${esc}\[38;2;220;200;0m⚠"'
idr s_fieldwise
check "id: versions compare field by field"                 'has "1\.9\.0 ⚠ 1\.10\.0 available"'
idr s_ahead
check "id: a copy newer than the plugin draws no marker"    '! has "available"'
idr s_zero
check "id: a field with a leading zero compares in base 10" 'has "1\.08\.0 ⚠ 1\.10\.0 available"'
idr s_noinstalled
check "id: no installed_version draws the marker after the edition" 'has "^⚓ Shipwright ⚠ 1\.111\.0 available"'
idr s_otheredition
check "id: another edition's copy draws no marker"          '! has "available"'
check "id: another edition's copy draws this edition's own version and date" 'has "^⚓ Shipwright 1\.111\.0 \(2026-12-12\)" && ! has "1\.42\.0|2026-12-01"'
idr s_otheredition_nodate
check "id: another edition's copy and no plugin date draw the version alone" 'has "^⚓ Shipwright 1\.111\.0 \| 🖥" && ! has "available"'
idr s_rc
check "id: a version that is not dotted numbers draws no marker" '! has "available" && has "^⚓ Shipwright 1\.2\.3-rc1 \(2026-11-20\)"'
idr s_fork
check "id: a fork draws its own label"                      'has "^⚓ Shipwright-ACME 1\.42\.0 \(2026-12-01\)"'
idr s_unreleased
check "id: a working-tree install draws (unreleased)"       'has "1\.111\.0 \(unreleased\)"'
idr none
check "id: no record draws no edition"                      '! has "⚓"'
check "id: nothing at all draws no identity line"           '[ -z "$OUT" ] || ! has "⚓|👤"'
idr s_junk
check "id: a junk record runs nothing"                      '[ ! -e "$work/pwned" ]'
check "id: no control character reaches the terminal"       '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]"'
check "id: a backslash is removed from a drawn value"       '! has "\\\\"'
check "id: a hand-edited edition is cleaned and drawn"      'has "^⚓ ShipXwright"'
# noc1: the bytes of U+009B (CSI) are nowhere in the drawn line; EACUTE is é, written as bytes
noc1() { ! printf '%s' "$OUT" | LC_ALL=C grep -q $'\xc2\x9b'; }
EACUTE=$'\xc3\xa9'
idr s_c1
check "id: a C1 control in a record value never reaches the terminal" 'noc1'
check "id: an é in a record value survives the cleaning"     'has "^⚓ Ship31mwright${EACUTE} "'

idr p_full
check "id: the account draws name and plan"                 'has "👤 Ada · Ultra$"'
check "id: the email is never drawn"                        '! has "example\.com"'
idr p_orgonly
check "id: claude_max maps to Max"                          'has "👤 Ada · Max$"'
idr p_ent
check "id: claude_enterprise maps to Enterprise"            'has "👤 Ada · Enterprise$"'
idr p_odd
check "id: an unknown organizationType is drawn as given"   'has "👤 Ada · claude_foo$"'
idr p_nameonly
check "id: a name with no plan draws no separator"          'has "👤 Ada$"'
idr none
check "id: no profile draws no account"                     '! has "👤"'
idr p_notjson
check "id: a profile that is not JSON draws no account"     '! has "👤"'
idr p_string
check "id: an oauthAccount that is a string draws no account" '! has "👤"'
idr p_ctl
check "id: a separator, line feed or C1 control inside a name shifts and cuts no field" 'has "👤 Ada · Ultra$" && noc1'
idr p_full CLAUDE_CONFIG_DIR="$work/cfgdir"
check "id: CLAUDE_CONFIG_DIR's .claude.json is the one read" 'has "👤 Bea" && ! has "Ada"'
idr p_full ANTHROPIC_API_KEY=sk-ant-selftest
check "id: an API key overrides the profile"                'has "👤 API key$" && ! has "Ada|selftest"'
idr p_full ANTHROPIC_AUTH_TOKEN=tok-selftest
check "id: an auth token overrides the profile"             'has "👤 API key$" && ! has "Ada|selftest"'
idr p_full CLAUDE_CODE_USE_BEDROCK=1
check "id: Bedrock overrides the profile"                   'has "👤 Bedrock$"'
idr p_full CLAUDE_CODE_USE_VERTEX=1
check "id: Vertex overrides the profile"                    'has "👤 Vertex$"'
idr p_full CLAUDE_CODE_USE_FOUNDRY=1
check "id: Foundry overrides the profile"                   'has "👤 Foundry$"'
idr p_full CLAUDE_CODE_USE_BEDROCK=1 ANTHROPIC_API_KEY=sk-ant-selftest
check "id: a provider wins over a key"                      'has "👤 Bedrock$"'
idr p_full CLAUDE_CODE_USE_BEDROCK=0
check "id: a provider variable set to 0 is unset"           'has "👤 Ada · Ultra$"'
idr p_full CLAUDE_CODE_USE_BEDROCK=false
check "id: a provider variable set to false is unset"       'has "👤 Ada · Ultra$"'

AI="AI_CONTAINER_NAME=webshop-48213 AI_CONTAINER_VERSION=v0.11.0-2-g6cd7e62 AI_MACHINE_NAME=workstation"
idr none
check "ct: the host draws its short hostname and (host)"     'has "🖥️ testbox \(host\)" && ! has "📦"'
idr none AI_MACHINE_NAME=studio
check "ct: AI_MACHINE_NAME names the host"                   'has "🖥️ studio \(host\)"'
idr c_v2 $AI DEV_CONTAINER_MODE=restricted
check "ct: an AI-Container draws every field"                'has "🖥️ workstation \| 📦 webshop-48213 v0\.11\.0\+2 🔒 restricted 4cpu 8g"'
check "ct: an AI-Container is never (host)"                  '! has "\(host\)"'
check "ct: restricted is green"                              'printf "%s" "$RAW" | grep -q "38;2;0;200;80m🔒 restricted"'
idr c_v2 DEV_CONTAINER_MODE=open
check "ct: open is red"                                      'printf "%s" "$RAW" | grep -q "38;2;220;40;20m🌐 open"'
idr c_v2 DEV_CONTAINER_MODE=discovery
check "ct: discovery draws its mark"                         'has "🔍 discovery"'
idr c_v2 DEV_CONTAINER_MODE=weird
check "ct: an unknown mode is drawn plain"                   'has " weird " && ! has "[🔒🔍🌐] weird"'
idr c_v2 DEV_CONTAINER_MODE=open
check "ct: a mode alone draws a container with no name"      'has "📦 container 🌐 open 4cpu 8g" && ! has "🖥"'
idr none AI_CONTAINER_NAME=bookstore-ai-container
check "ct: a trailing -ai-container is stripped"             'has "📦 bookstore( |$)"'
idr none AI_CONTAINER_NAME=x AI_CONTAINER_VERSION=v1.2.3
check "ct: a version at its tag is drawn as given"           'has "📦 x v1\.2\.3"'
idr none AI_CONTAINER_NAME=x AI_CONTAINER_VERSION=unknown
check "ct: unknown drops out"                                'has "📦 x( |$)" && ! has "unknown"'
idr none AI_CONTAINER_NAME=x AI_CONTAINER_VERSION=custom-build
check "ct: any other version is drawn as given"              'has "📦 x custom-build"'
idr c_dk
check "ct: another container draws container and its limits" 'has "📦 container 1\.5cpu 1\.5g" && ! has "🖥|\(host\)"'
idr c_pm AI_MACHINE_NAME=ws
check "ct: a podman container is a container too"            'has "🖥️ ws \| 📦 container"'
idr c_v2nolimit
check "ct: no limit draws no limit"                          'has "📦 container$"'
idr c_v1
check "ct: cgroup v1 limits are read"                        'has "📦 container 1\.5cpu 512m"'
idr c_v1nolimit
check "ct: cgroup v1 no limit draws no limit"                'has "📦 container$"'
idr c_garbage
check "ct: garbage limits drop out"                          'has "📦 container$"'
idr c_period0
check "ct: a cgroup period of 0 with a valid quota draws no cpu" 'has "📦 container$" && ! has "cpu"'
idr c_hostcg
check "ct: the host never draws limits"                      '! has "cpu|📦"'
idr none PATH="$work/nohost:$work/bin:$PATH"
check "ct: no hostname falls back to uname -n"               'has "🖥️ fallbox \(host\)"'
idr none PATH="$work/nonames:$work/bin:$PATH"
check "ct: neither hostname nor uname drops the machine"     '! has "🖥"'
idr none AI_MACHINE_NAME=$'box\033X\007'
check "ct: a control character in a variable never reaches the terminal" '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]" && has "🖥️ boxX"'
idr none 'AI_MACHINE_NAME=box\033X'
check "ct: a backslash in a variable never reaches the terminal" '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]" && has "🖥️ box033X"'
idr none AI_MACHINE_NAME=$'box\xc2\x9b31m\xc3\xa9'
check "ct: a C1 control in a variable never reaches the terminal, and an é survives" 'noc1 && has "🖥️ box31m${EACUTE} \(host\)"'

# platform: the OS and architecture, after (host) on the host and at the container's end in one
mkdir -p "$work/plat" "$work/platodd"
printf '#!/bin/sh\ncase "$1" in -m) echo aarch64 ;; -s) echo Linux ;; *) exit 1 ;; esac\n' > "$work/plat/uname"
printf '#!/bin/sh\ncase "$1" in -m) echo "x86 64;x" ;; -s) echo "Weird OS!" ;; *) exit 1 ;; esac\n' > "$work/platodd/uname"
chmod +x "$work/plat/uname" "$work/platodd/uname"
f_mac() { mkdir -p "$2/System/Library/CoreServices"; printf '%s\n' '<dict>' '	<key>ProductName</key>' '	<string>macOS</string>' \
  '	<key>ProductVersion</key>' '	<string>15.4.1</string>' '</dict>' > "$2/System/Library/CoreServices/SystemVersion.plist"; }
f_deb() { mkdir -p "$2/etc"; printf '%s\n' 'PRETTY_NAME="Debian GNU/Linux 12 (bookworm)"' 'NAME="Debian GNU/Linux"' 'VERSION_ID="12"' > "$2/etc/os-release"; }
f_debdk() { f_deb "$@"; dk "$2"; }
f_evil() { mkdir -p "$2/etc"; printf '%s\n' $'NAME="Ev\033[31mil"' 'VERSION_ID="1;rm"' > "$2/etc/os-release"; }
idr f_mac PATH="$work/plat:$work/idbin:$work/bin:$PATH"
check "pl: the host draws its macOS version and arm64 after (host)" 'has "🖥️ testbox \(host\) · macOS 15\.4\.1 arm64$"'
idr f_debdk PATH="$work/plat:$work/idbin:$work/bin:$PATH" AI_MACHINE_NAME=ws
check "pl: a container draws its own OS at the container's end"  'has "🖥️ ws \| 📦 container · Debian 12 arm64$"'
idr none PATH="$work/plat:$work/idbin:$work/bin:$PATH"
check "pl: without an OS file uname -s names the OS"             'has "🖥️ testbox \(host\) · Linux arm64$"'
idr none PATH="$work/platodd:$work/idbin:$work/bin:$PATH"
check "pl: an OS or architecture of another shape drops out"     'has "🖥️ testbox \(host\)$"'
idr f_evil PATH="$work/plat:$work/idbin:$work/bin:$PATH"
check "pl: an os-release value of another shape drops out"       '! printf "%s" "$OUT" | grep -q "[[:cntrl:]]" && has "\(host\) · arm64$"'

# self-refresh: a registry newer than the identity record, naming another install path for this
# plugin, runs that install's refresh hook (a stub here, which logs the root it was run with)
mkdir -p "$work/newroot/hooks" "$work/oldroot" "$work/nohook"
printf '#!/bin/sh\nprintf "%%s\\n" "$CLAUDE_PLUGIN_ROOT" >> "%s/ran"\n' "$work" > "$work/newroot/hooks/statusline-refresh.sh"
# srec <home> <plugin_root|->: a current record, dated 2020 so the registry is newer
srec() { s_current "$1"; [ "$2" = - ] || printf 'plugin_root=%s\n' "$2" >> "$1/.claude/dev-workflows/statusline-identity"
  touch -t 202001010000 "$1/.claude/dev-workflows/statusline-identity"; }
sreg() { mkdir -p "$1/.claude/plugins"; printf '%s' "$2" > "$1/.claude/plugins/installed_plugins.json"; }
ent() { printf '{"scope":"%s","installPath":"%s"%s}' "$1" "$2" "${3:+,\"projectPath\":\"$3\"}"; }
one() { printf '{"version":2,"plugins":{"workflows-core@shipwright":[%s]}}' "$1"; }
sr_upd()      { srec "$1" "$work/oldroot"; sreg "$1" "$(one "$(ent user "$work/newroot")")"; }
sr_same()     { srec "$1" "$work/newroot"; sreg "$1" "$(one "$(ent user "$work/newroot")")"; }
sr_older()    { sreg "$1" "$(one "$(ent user "$work/newroot")")"; srec "$1" "$work/oldroot"
  touch -t 201901010000 "$1/.claude/plugins/installed_plugins.json"; }
sr_noroot()   { srec "$1" -; sreg "$1" "$(one "$(ent user "$work/newroot")")"; }
sr_two()      { srec "$1" "$work/oldroot"; sreg "$1" "{\"plugins\":{\"workflows-core@a\":[$(ent user "$work/newroot")],\"workflows-core@b\":[$(ent user "$work/newroot")]}}"; }
sr_twomatch() { srec "$1" "$work/oldroot"; sreg "$1" "{\"plugins\":{\"workflows-core@a\":[$(ent user "$work/oldroot")],\"workflows-core@b\":[$(ent user "$work/newroot")]}}"; }
sr_nohook()   { srec "$1" "$work/oldroot"; sreg "$1" "$(one "$(ent user "$work/nohook")")"; }
sr_bad()      { srec "$1" "$work/oldroot"; sreg "$1" '{oops'; }
sr_relative() { srec "$1" "$work/oldroot"; sreg "$1" "$(one "$(ent user "newroot")")"; }
sr_proj()     { srec "$1" "$work/oldroot"; sreg "$1" "$(one "$(ent project "$work/nohook" /elsewhere),$(ent user "$work/newroot")")"; }
ran() { [ "$(cat "$work/ran" 2>/dev/null)" = "$1" ]; }
for c in sr_upd sr_same sr_older sr_noroot sr_two sr_twomatch sr_nohook sr_bad sr_relative sr_proj; do
  rm -f "$work/ran"; idr "$c"; eval "R_$c=\$(cat \"\$work/ran\" 2>/dev/null)"
done
check "sr: an update runs the new install's refresh hook, once"     '[ "$R_sr_upd" = "$work/newroot" ]'
check "sr: the recorded root still installed runs nothing"           '[ -z "$R_sr_same" ]'
check "sr: a registry older than the record runs nothing"            '[ -z "$R_sr_older" ]'
check "sr: a record with no root, from before, runs the hook"        '[ "$R_sr_noroot" = "$work/newroot" ]'
check "sr: two workflows-core keys, neither the recorded root, run nothing" '[ -z "$R_sr_two" ]'
check "sr: of two keys, the one holding the recorded root resolves"  '[ -z "$R_sr_twomatch" ]'
check "sr: an install with no refresh hook runs nothing"             '[ -z "$R_sr_nohook" ]'
check "sr: a registry that does not parse runs nothing"              '[ -z "$R_sr_bad" ]'
check "sr: a relative install path runs nothing"                     '[ -z "$R_sr_relative" ]'
check "sr: another project's entry is passed over for the user one"  '[ "$R_sr_proj" = "$work/newroot" ]'
# A render stopped in a slow read has brought the next script by then: the hook runs before git does.
mkdir -p "$work/gitfirst"
printf '#!/bin/sh\n[ -e "%s/ran" ] && echo after >> "%s/order" || echo before >> "%s/order"\nexit 1\n' "$work" "$work" "$work" > "$work/gitfirst/git"; chmod +x "$work/gitfirst/git"
rm -f "$work/ran"; idr sr_upd PATH="$work/gitfirst:$work/idbin:$work/bin:$PATH"
check "sr: the new install's hook runs before the first git call"     '[ "$(sort -u "$work/order")" = after ]'

# jq absent: a PATH holding only symlinks to the tools the script runs, jq left out. The four
# lines below the identity line read every field with jq; the script stands a silent jq in
# for the missing one, so they drop out and nothing reaches stderr.
mkdir -p "$work/nojq"
for tool in bash cat basename dirname git grep awk sed seq date mkdir head tail cut tr wc stat touch mv rm uname; do
  p=$(command -v "$tool" 2>/dev/null); case "$p" in /*) ln -s "$p" "$work/nojq/$tool" ;; esac
done
s_nojq() { s_current "$1"; p_full "$1"; }
render_id s_nojq PATH="$work/idbin:$work/bin:$work/nojq"
check "ct: without jq the edition and machine still draw"     'has "^⚓ Shipwright 1\.111\.0 \(2026-12-12\) \| 🖥️ testbox \(host\)$"'
check "ct: without jq no account is drawn"                    '! has "👤"'
check "ct: without jq nothing reaches stderr"                 '[ ! -e "$work/nojq/jq" ] && [ -z "$ERR" ]'
render_id s_nojq PATH="$work/idbin:$work/bin:$work/nojq" ANTHROPIC_API_KEY=x
check "ct: without jq a route variable still draws the account" 'has "👤 API key$" && [ -z "$ERR" ]'
# more than a pipe holds, and SIGPIPE ignored as on GitHub's runner: whoever stops reading early is always met
_plain="$PLAIN"; PLAIN="{\"pad\":\"$(printf '%0200000d' 0)\"}"; trap '' PIPE
render_id s_nojq PATH="$work/idbin:$work/bin:$work/nojq"
check "ct: without jq a long input puts nothing on stderr"    '[ -z "$ERR" ]'
PLAIN="not json $PLAIN"; render_id s_current
check "ct: a long input that is no JSON puts no write error on stderr" 'case "$ERR" in *"write error"*|*"Broken pipe"*) false ;; esac'
trap - PIPE; PLAIN="$_plain"
rm -f "$work/ran"; render_id sr_upd PATH="$work/idbin:$work/bin:$work/nojq"
check "sr: without jq nothing runs, and nothing reaches stderr" '[ ! -e "$work/ran" ] && [ -z "$ERR" ]'
export DEV_CONTAINER_MODE=open AI_MACHINE_NAME=leak
idr none
unset DEV_CONTAINER_MODE AI_MACHINE_NAME
check "ct: the developer's own container variables never reach a case" 'has "🖥️ testbox \(host\)"'

# The status-line input is parsed by ONE jq process, not one per field (25 processes cost
# about 80 ms a render). A logging jq goes first on the PATH; it records one line per call,
# "file" where an argument is a regular file (the transcript, the account profile, a cache:
# calls that read a file, none of which this fixture has) and "stdin" otherwise, then execs
# the real jq. The input is parsed by the "stdin" calls, so exactly one must be logged.
real_jq=$(command -v jq)
mkdir -p "$work/logbin"
cat > "$work/logbin/jq" <<EOS
#!/bin/sh
k=stdin; for a in "\$@"; do [ -f "\$a" ] && k=file; done
echo "\$k" >> "$work/jq-calls"
exec "$real_jq" "\$@"
EOS
chmod +x "$work/logbin/jq"
FULLIN=$(jq -cn --argjson e "$reset_epoch" '{session_id: "s", session_name: "n", version: "1", model: {display_name: "Opus"},
  workspace: {current_dir: "/nonexistent", project_dir: "/nonexistent", added_dirs: ["/a b"]},
  context_window: {used_percentage: 4, total_input_tokens: 9}, effort: {level: "high"}, thinking: {enabled: true},
  cost: {total_cost_usd: 1.5}, rate_limits: {five_hour: {used_percentage: 9, resets_at: $e},
  spend_limit: {used_percentage: 3, used_usd: 1, limit_usd: 9, period: "monthly"}}}')
rm -f "$work/jq-calls"
h=$(mktemp -d "$work/home.XXXXXX")
OUT=$(printf '%s' "$FULLIN" | env -u CLAUDE_CONFIG_DIR PATH="$work/logbin:$work/bin:$PATH" HOME="$h" bash "$SCRIPT" 2>"$h/stderr" \
      | sed "s/${esc}\[[0-9;]*m//g"); ERR=$(cat "$h/stderr"); rm -rf "$h"
check "the status-line input is parsed by one jq process" '[ "$(grep -c "^stdin$" "$work/jq-calls")" = 1 ] && ! grep -q "^file$" "$work/jq-calls"'
check "and every field is still read from it"             'has "🤖 Opus" && has "effort:high" && has "[$]1 / [$]9 monthly"'

# No value is read for escapes, and none carries a control byte to the terminal: lines 1 to 4
# draw the input's values with their C0 and C1 controls taken out and print with printf '%s',
# so neither a backslash escape written as text nor a raw ESC sets the terminal's title.
# render_raw <stdin-json>: RAW = every line as drawn, ERR = stderr
render_raw() {
  local h; h=$(mktemp -d "$work/home.XXXXXX")
  RAW=$(printf '%s' "$1" | env -u CLAUDE_CONFIG_DIR PATH="$work/bin:$PATH" HOME="$h" bash "$SCRIPT" 2>"$h/stderr")
  ERR=$(cat "$h/stderr"); rm -rf "$h"; OUT=$(printf '%s' "$RAW" | sed "s/${esc}\[[0-9;]*m//g")
}
osc() { printf '%s' "$RAW" | LC_ALL=C grep -qa -e "${esc}]" -e "$(printf '\007')"; }
mkdir -p "$work/esc dir"
ESCIN=$(jq -cn --arg d "$work/esc dir" '{agent: {name: "\\033]0;x\\007 and \u001b]0;y\u0007"}, model: {display_name: "M\u001b]0;z\u0007"},
  workspace: {current_dir: ($d + "/\u001b]0;w\u0007")}, effort: {level: "\u009b2J"}}')
render_raw "$ESCIN"
check "esc: nothing on stderr"                                   '[ -z "$ERR" ]'
check "esc: no OSC or BEL byte reaches the terminal"             '! osc'
check "esc: a backslash escape written as text is drawn as text" 'has "\\\\033\]0;x\\\\007 and \]0;y"'
check "esc: the model and the folder lose their control bytes"   'has "M\]0;z" && has "/\]0;w"'
check "esc: a C1 control is taken out"                           '! printf "%s" "$RAW" | LC_ALL=C grep -qa "$(printf "\302\233")"'
check "esc: the lines are still drawn one per line"              '[ "$(printf "%s\n" "$RAW" | wc -l)" -ge 2 ]'
# One pass of the C1 strip joins the C2 before what it took out to the byte after it
# (C2 C2 85 85 leaves C2 85): both cleaners repeat until none is left. jq turns invalid
# UTF-8 into U+FFFD, so the input cannot carry it; a branch name, which git takes as
# bytes, can.
c1repo="$work/c1"
git init -q "$c1repo" && git -C "$c1repo" -c user.email=t@x -c user.name=t -c maintenance.auto=false commit -q --allow-empty -m i
if git -C "$c1repo" checkout -q -b "$(printf 'a\302\302\205\205b')" 2>/dev/null; then
  render_raw "$(jq -cn --arg d "$c1repo" '{workspace: {current_dir: $d}}')"
  check "esc: a C1 control a single pass would leave behind is taken out" '! printf "%s" "$RAW" | LC_ALL=C grep -qa "$(printf "\\302\\205")" && has "\(ab\)"'
else
  echo "note this git takes no such branch name: its case is not run"
fi
render_id none AI_MACHINE_NAME="$(printf 'm\302\302\205\205n')"
check "esc: the identity line takes out a C1 control a single pass would leave"  '! printf "%s" "$RAW" | LC_ALL=C grep -qa "$(printf "\\302\\205")" && has "🖥️ mn \(host\)"'

# The working folder's own .git/config runs nothing: its core.fsmonitor and its filter
# driver's clean command each name a program that leaves a mark, and the velocity is still
# drawn, a driver whose name holds "=" (which -c cannot name) among them. Every repository
# here is made and read under no global or system config, so the developer's own (a default
# branch, signing) changes nothing; one case gives a global config of its own.
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
gt() { git -c user.email=t@x -c user.name=t -c commit.gpgsign=false -c maintenance.auto=false "$@"; }
grepo="$work/hostile"
gt init -q -b main "$grepo" && gt -C "$grepo" commit -q --allow-empty -m i
printf 'a\n' > "$grepo/f.txt"; gt -C "$grepo" add f.txt
gt -C "$grepo" commit -q -m f
printf 'b\n' >> "$grepo/f.txt"
printf '#!/bin/sh\ntouch "%s/ran-filter"\ncat\n' "$work" > "$work/filter.sh"; chmod +x "$work/filter.sh"
printf '#!/bin/sh\ntouch "%s/ran-fsmon"\nexit 1\n' "$work" > "$work/fsmon.sh"; chmod +x "$work/fsmon.sh"
gt -C "$grepo" config core.fsmonitor "$work/fsmon.sh"
gt -C "$grepo" config filter.x.clean "$work/filter.sh"
mkdir -p "$grepo/.git/info"; printf '*.txt filter=x\n' > "$grepo/.git/info/attributes"
GITIN=$(jq -cn --arg d "$grepo" '{workspace: {current_dir: $d}}')
rm -f "$work"/ran-*; touch "$grepo/f.txt"
render_raw "$GITIN" </dev/null
check "git: the repository's fsmonitor and filter driver run nothing"        '! ls "$work"/ran-* >/dev/null 2>&1'
check "git: the branch and the velocity are still drawn"                    'has "\(main\)" && has "\+1 -0"'
# A git before 2.31 reads no GIT_CONFIG_COUNT, so the override never reaches it: a git on
# the PATH that drops every GIT_CONFIG_* variable stands in for one. The run first asks git for
# a value only the override holds, gets none, and makes no diff, though the last driver the
# config names has an empty clean, as if the override had reached it.
mkdir -p "$work/oldcfg"
printf '#!/bin/sh\nfor v in $(env | sed -n "s/^\\(GIT_CONFIG_[A-Z0-9_]*\\)=.*/\\1/p"); do case $v in GIT_CONFIG_GLOBAL|GIT_CONFIG_NOSYSTEM) ;; *) unset "$v" ;; esac; done\nexec "%s" "$@"\n' "$(command -v git)" > "$work/oldcfg/git"; chmod +x "$work/oldcfg/git"
rm -f "$work"/ran-*; touch "$grepo/f.txt"
PATH="$work/oldcfg:$PATH" render_raw "$GITIN" </dev/null
check "git: before 2.31, the filter driver runs nothing and no velocity is drawn" '! ls "$work"/ran-* >/dev/null 2>&1 && ! has "\+1 -0"'
gt -C "$grepo" config filter.zz.clean ""; rm -f "$work"/ran-*; touch "$grepo/f.txt"
PATH="$work/oldcfg:$PATH" render_raw "$GITIN" </dev/null
check "git: before 2.31, nor does it beside a driver whose clean is empty"  '! ls "$work"/ran-* >/dev/null 2>&1 && ! has "\+1 -0"'
# The operator's own driver, in global config (git-lfs's are), is overridden too: git-lfs
# runs commands the repository's own config names, so no driver runs here.
gcfg="$work/global.gitconfig"; grepo2="$work/own"
printf '[filter "own"]\n\tclean = %s\n' "$work/filter.sh" > "$gcfg"
gt init -q -b main "$grepo2" && printf 'a\n' > "$grepo2/f.txt" && gt -C "$grepo2" add f.txt && gt -C "$grepo2" commit -q -m i
printf 'b\n' >> "$grepo2/f.txt"; mkdir -p "$grepo2/.git/info"; printf '*.txt filter=own\n' > "$grepo2/.git/info/attributes"
rm -f "$work"/ran-*; touch "$grepo2/f.txt"
GIT_CONFIG_GLOBAL="$gcfg" render_raw "$(jq -cn --arg d "$grepo2" '{workspace: {current_dir: $d}}')" </dev/null
check "git: even the operator's own global filter driver runs nothing"      '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# A caller's own GIT_CONFIG_COUNT entries are kept, the overrides numbered after them, and a
# count written with a leading zero is read as decimal, never as octal.
rm -f "$work"/ran-*; touch "$grepo/f.txt"
GIT_CONFIG_COUNT=08 GIT_CONFIG_KEY_0=core.a0 GIT_CONFIG_VALUE_0=1 GIT_CONFIG_KEY_1=core.a1 GIT_CONFIG_VALUE_1=1 \
  GIT_CONFIG_KEY_2=core.a2 GIT_CONFIG_VALUE_2=1 GIT_CONFIG_KEY_3=core.a3 GIT_CONFIG_VALUE_3=1 \
  GIT_CONFIG_KEY_4=core.a4 GIT_CONFIG_VALUE_4=1 GIT_CONFIG_KEY_5=core.a5 GIT_CONFIG_VALUE_5=1 \
  GIT_CONFIG_KEY_6=core.a6 GIT_CONFIG_VALUE_6=1 GIT_CONFIG_KEY_7=core.a7 GIT_CONFIG_VALUE_7=1 \
  render_raw "$GITIN" </dev/null
check "git: a caller's count of 08 is kept and read as decimal"            '[ -z "$ERR" ] && ! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# GIT_CONFIG in the caller's environment moves `git config` alone to another file, so the drivers
# would be listed out of one configuration and the diff made under another.
rm -f "$work"/ran-*; touch "$grepo/f.txt"
GIT_CONFIG=/dev/null render_raw "$GITIN" </dev/null
check "git: with GIT_CONFIG set, the filter driver still runs nothing"      '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# GIT_CONFIG_PARAMETERS, which `git -c` hands to what it starts, is read after GIT_CONFIG_COUNT,
# so a driver set there would win over its override.
rm -f "$work"/ran-*; touch "$grepo/f.txt"
GIT_CONFIG_PARAMETERS="'filter.x.clean=$work/filter.sh'" render_raw "$GITIN" </dev/null
check "git: nor does a driver the caller's own git -c names"                '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# A driver named * stands for itself, never for the files where the status line runs.
srepo="$work/star"
gt init -q -b main "$srepo" && printf 'a\n' > "$srepo/f.txt" && gt -C "$srepo" add f.txt && gt -C "$srepo" commit -q -m i
printf 'b\n' >> "$srepo/f.txt"; : > "$srepo/filter.y.clean"; mkdir -p "$srepo/.git/info"
gt -C "$srepo" config 'filter.*.clean' "$work/filter.sh"; printf 'f.txt filter=*\n' > "$srepo/.git/info/attributes"
rm -f "$work"/ran-*; here_was=$PWD; cd "$srepo" || exit 2
render_raw "$(jq -cn --arg d "$srepo" '{workspace: {current_dir: $d}}')" </dev/null; cd "$here_was" || exit 2
check "git: a driver named * runs nothing"                                  '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# git matches the pattern of `config --get-regexp` in the caller's locale, and under a UTF-8 one a
# byte that is not UTF-8 matches no `.`, so a driver whose name holds one goes unlisted there. The
# byte is in the config and the attributes, in no file name. The plain diff shows the driver runs.
brepo="$work/byte"
gt init -q -b main "$brepo" && printf 'a\n' > "$brepo/f.txt" && gt -C "$brepo" add f.txt && gt -C "$brepo" commit -q -m i
printf 'b\n' >> "$brepo/f.txt"; mkdir -p "$brepo/.git/info"
printf '[filter "ev\377il"]\n\tclean = %s\n' "$work/filter.sh" >> "$brepo/.git/config"
printf '*.txt filter=ev\377il\n' > "$brepo/.git/info/attributes"
# the UTF-8 locales this system has, spelled as it spells them (C.utf8, en_US.UTF-8)
utf8=$(locale -a 2>/dev/null | grep -iE '^(C|en_US)\.utf-?8$')
unlisted=0
for loc in $utf8; do
  [ -n "$(LC_ALL=$loc git -C "$brepo" config --get-regexp '^filter\..*\.clean$' 2>/dev/null)" ] || unlisted=1
  rm -f "$work"/ran-*; touch "$brepo/f.txt"; LC_ALL=$loc git -C "$brepo" diff --shortstat HEAD >/dev/null 2>&1
  check "git: a plain diff runs a driver named with a byte that is not UTF-8 ($loc)" '[ -e "$work/ran-filter" ]'
  rm -f "$work"/ran-*; touch "$brepo/f.txt"
  LC_ALL=$loc render_raw "$(jq -cn --arg d "$brepo" '{workspace: {current_dir: $d}}')" </dev/null
  check "git: a driver named with a byte that is not UTF-8 runs nothing ($loc)" '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
done
[ "$unlisted" = 1 ] || echo "note no UTF-8 locale here, or a git that lists such a name in each: nothing shows an unlisted driver"
# A diff that meets a file touched and not changed writes the index, whatever GIT_OPTIONAL_LOCKS
# says, and runs the post-index-change hooks, one the config defines (hook.<name>.command) among
# them. The status line only shows the folder, so its diff writes nothing. A staged rename still
# counts no added and no removed lines, as in git diff and unlike in git diff-index.
hrepo="$work/hooked"
gt init -q -b main "$hrepo"; seq 1 40 > "$hrepo/old.txt"; printf 'a\n' > "$hrepo/f.txt"; printf 's\n' > "$hrepo/same.txt"
gt -C "$hrepo" add -A; gt -C "$hrepo" commit -q -m i; gt -C "$hrepo" mv old.txt new.txt
printf 'b\n' >> "$hrepo/f.txt"; touch -t 200101010000 "$hrepo/same.txt"
for k in evil dir; do printf '#!/bin/sh\ntouch "%s/ran-hook-%s"\n' "$work" "$k" > "$work/hook-$k.sh"; chmod +x "$work/hook-$k.sh"; done
mkdir -p "$hrepo/.git/hooks"; cp "$work/hook-dir.sh" "$hrepo/.git/hooks/post-index-change"
printf '[hook "evil"]\n\tcommand = %s\n\tevent = post-index-change\n' "$work/hook-evil.sh" >> "$hrepo/.git/config"
printf '[hook "ev\377il"]\n\tcommand = %s\n\tevent = post-index-change\n' "$work/hook-evil.sh" >> "$hrepo/.git/config"
HIN=$(jq -cn --arg d "$hrepo" '{workspace: {current_dir: $d}}')
cp "$hrepo/.git/index" "$work/index"
loc=$(printf '%s\n' "$utf8" | head -n 1)
rm -f "$work"/ran-*; LC_ALL=${loc:-C} render_raw "$HIN" </dev/null
check "git: the index is not written"                                       'cmp -s "$hrepo/.git/index" "$work/index"'
check "git: no hook runs"                                                   '! ls "$work"/ran-* >/dev/null 2>&1'
check "git: the velocity is drawn, and a staged rename adds nothing to it"  'has "\+1 -0"'
# The hooks are off by themselves too, not only for want of a write: a git on the PATH that is
# asked not to write the index and does stands in for one that runs them.
mkdir -p "$work/writes"
printf '#!/bin/sh\nfor a do shift; case $a in diff.autoRefreshIndex=*) a=diff.autoRefreshIndex=true ;; esac; set -- "$@" "$a"; done\nexec "%s" "$@"\n' "$(command -v git)" > "$work/writes/git"; chmod +x "$work/writes/git"
cp "$work/index" "$hrepo/.git/index"; rm -f "$work"/ran-*
LC_ALL=${loc:-C} PATH="$work/writes:$PATH" render_raw "$HIN" </dev/null
check "git: where the index is written all the same, no hook runs"          '! cmp -s "$hrepo/.git/index" "$work/index" && ! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
# The plain diff, last since it settles the index: it writes, and runs each hook this git takes.
cp "$work/index" "$hrepo/.git/index"; rm -f "$work"/ran-*; git -C "$hrepo" diff --shortstat HEAD >/dev/null 2>&1
check "git: a plain diff writes the index there, and runs a hook"           '! cmp -s "$hrepo/.git/index" "$work/index" && [ -e "$work/ran-hook-dir" ]'
[ -e "$work/ran-hook-evil" ] || echo "note this git takes no hook from the configuration: its cases show the hooks folder alone"
# A partial clone fetches the blobs its diff lacks from its promisor remote, through a
# transport the same config names: here an ext:: command that leaves a mark. With no
# transport allowed the diff fails, and draws nothing. A promisor key alone, with no
# extensions.partialClone, makes a promisor remote too.
prepo="$work/partial"
gt init -q -b main "$prepo" && printf 'a\n' > "$prepo/f.txt" && gt -C "$prepo" add f.txt
gt -C "$prepo" commit -q -m i
gt -C "$prepo" config remote.origin.promisor true
gt -C "$prepo" config remote.origin.url "ext::sh -c touch% $work/ran-lazy"
gt -C "$prepo" config protocol.ext.allow always
pobj=$(git -C "$prepo" rev-parse HEAD:f.txt); rm -f "$prepo/.git/objects/${pobj:0:2}/${pobj:2}"
printf 'b\n' > "$prepo/f.txt"
PIN=$(jq -cn --arg d "$prepo" '{workspace: {current_dir: $d}}')
# A git before 2.45 may read no GIT_NO_LAZY_FETCH: a git that drops it stands in for one,
# so the transport guard alone holds the case.
mkdir -p "$work/oldgit"
printf '#!/bin/sh\nunset GIT_NO_LAZY_FETCH\nexec "%s" "$@"\n' "$(command -v git)" > "$work/oldgit/git"; chmod +x "$work/oldgit/git"
for pc in promisor partialClone; do
  [ "$pc" = partialClone ] && gt -C "$prepo" config extensions.partialClone origin
  rm -f "$work"/ran-*
  render_raw "$PIN" </dev/null
  check "git: a $pc repository fetches nothing, so its remote's command never runs" '! ls "$work"/ran-* >/dev/null 2>&1'
  rm -f "$work"/ran-*
  PATH="$work/oldgit:$PATH" render_raw "$PIN" </dev/null
  check "git: with no GIT_NO_LAZY_FETCH, a $pc repository's remote command never runs" '! ls "$work"/ran-* >/dev/null 2>&1'
done
gt -C "$grepo" config "filter.a=b.clean" "$work/filter.sh" 2>/dev/null
printf '*.txt filter=a=b\n' > "$grepo/.git/info/attributes"
if git -C "$grepo" config --get "filter.a=b.clean" >/dev/null 2>&1; then
  rm -f "$work"/ran-*; touch "$grepo/f.txt"
  render_raw "$GITIN" </dev/null
  check "git: a driver named with = runs nothing, and the velocity is drawn" '! ls "$work"/ran-* >/dev/null 2>&1 && has "\+1 -0"'
else
  echo "note this git takes no filter name holding =: its case is not run"
fi
unset GIT_CONFIG_GLOBAL GIT_CONFIG_NOSYSTEM

# An input value never reaches bash's arithmetic: $(( )) evaluates a variable's text, and a
# reset time of a[$(cmd)] would run cmd.
ARIN=$(jq -cn --arg m "$work/ran-arith" '{rate_limits: {five_hour: {used_percentage: 5, resets_at: ("a[$(touch " + $m + ")]")}}}')
rm -f "$work"/ran-*
render_raw "$ARIN"
check "arith: a reset time is never evaluated"                              '! ls "$work"/ran-* >/dev/null 2>&1'
# The line counts are drawn as digits only: jq passes a string through.
render_raw '{"cost":{"total_lines_added":"\u001b]0;pwn\u0007","total_lines_removed":"4\u001b[2J"}}'
check "esc: line counts that are no number are not drawn"                   '! osc && [ -z "$ERR" ] && ! has " lines|\]0;pwn|\[2J"'

# The lines added and removed come from the input, and the segment is left out where the input has none.
render_raw '{"cost":{"total_lines_added":120,"total_lines_removed":30}}'
check "in: the lines Claude added and removed are drawn from the input"     'has "\+120 -30 lines" && [ -z "$ERR" ]'
render_raw '{"cost":{"total_lines_added":0,"total_lines_removed":2}}'
check "in: lines removed alone are drawn"                                   'has "\+0 -2 lines"'
render_raw '{"cost":{"total_lines_added":0,"total_lines_removed":0}}'
check "in: no lines changed draws no such segment"                          '! has " lines" && [ -z "$ERR" ]'
render_raw '{"cost":{"total_cost_usd":1.5}}'
check "in: an input with no line counts draws no such segment"              'has "[$]1[.]5000" && ! has " lines" && [ -z "$ERR" ]'

# A transcript grows to hundreds of megabytes and the line renders all the time, so no render reads
# it whole: nothing that stands past its first 256 KB reaches the line, and the one program given
# it is `head -c`. Stand-ins for each program that could read it log every call that names it.
tfile="$work/transcript.jsonl"
ts_ago=$(python3 -c 'import datetime as d; print((d.datetime.now(d.timezone.utc) - d.timedelta(minutes=125)).strftime("%Y-%m-%dT%H:%M:%S.000Z"))')
TIN=$(jq -cn --arg t "$tfile" '{transcript_path: $t, session_id: "tail"}')
long_tail() { python3 -c 'import sys; sys.stdout.write(("{\"pad\":\"" + "x" * 1000 + "\"}\n") * 400)'
  printf '{"type":"x","costUSD":7.25,"linesAdded":71,"linesRemoved":72,"timestamp":"%s"}\n' "$ts_ago"; }
{ printf '{"type":"mode"}\n{"type":"user","timestamp":"%s"}\n' "$ts_ago"; long_tail; } > "$tfile"
mkdir -p "$work/reads"
for tool in jq grep head tail cat sed awk cut tr wc od dd python3 perl; do
  p=$(command -v "$tool" 2>/dev/null); case "$p" in /*) ;; *) continue ;; esac
  printf '#!/bin/sh\nfor a do [ "$a" = "%s" ] && echo "%s $1 $2" >> "%s/reads.log"; done\nexec "%s" "$@"\n' "$tfile" "$tool" "$work" "$p" > "$work/reads/$tool"
  chmod +x "$work/reads/$tool"
done
rm -f "$work/reads.log"
PATH="$work/reads:$PATH" render_raw "$TIN"
check "tr: the session's start is read from the transcript's first lines"   'has "⏱️  2h5m" && [ -z "$ERR" ]'
check "tr: nothing past its first 256 KB is drawn, no cost and no lines"    '! has "[$]7[.]25| lines"'
check "tr: its first 256 KB are read, once, and nothing else of it"         '[ "$(cat "$work/reads.log")" = "head -c 262144" ]'
{ printf '{"type":"mode"}\n'; long_tail; } > "$tfile"
render_raw "$TIN"
check "tr: a first time past them draws no duration"                        '! has "⏱" && [ -z "$ERR" ]'
render_raw "$(printf '%s' "$TIN" | jq -c '.cost = {total_duration_ms: 5400500}')"
check "tr: save the one the input holds"                                    'has "⏱️  1h30m" && [ -z "$ERR" ]'
render_raw '{"cost":{"total_duration_ms":"a[$(id)]"}}'
check "in: a duration that is no number is not drawn"                       '! has "⏱" && [ -z "$ERR" ]'

# Under a locale with a decimal comma bash's printf refuses 12.8765 and prints 12.0000. Where this
# system has no such locale, one is built, if localedef has its sources.
# comma <locale>: 0 where it takes a decimal comma; bash falls back to C, silently, on one it lacks
comma() { LC_ALL=$1 bash -c 'printf %.1f 1,5' >/dev/null 2>&1; }
cloc=""
for loc in $(locale -a 2>/dev/null | grep -E '^(de_DE|fr_FR|it_IT)\.'); do comma "$loc" && { cloc=$loc; break; }; done
if [ -z "$cloc" ] && mkdir -p "$work/loc" && localedef -i de_DE -f UTF-8 "$work/loc/de_DE.utf8" >/dev/null 2>&1; then
  export LOCPATH="$work/loc"; comma de_DE.utf8 && cloc=de_DE.utf8
fi
if [ -n "$cloc" ]; then
  CIN='{"session_id":"comma","context_window":{"used_percentage":45.6,"total_input_tokens":1500},"cost":{"total_cost_usd":12.8765},"rate_limits":{"five_hour":{"used_percentage":8.6}}}'
  for var in LC_ALL LANG LC_NUMERIC; do
    h=$(mktemp -d "$work/home.XXXXXX")
    OUT=$(printf '%s' "$CIN" | env -u LC_ALL -u LC_NUMERIC -u CLAUDE_CONFIG_DIR "$var=$cloc" PATH="$work/bin:$PATH" HOME="$h" bash "$SCRIPT" 2>"$h/stderr" \
          | sed "s/${esc}\[[0-9;]*m//g"); ERR=$(cat "$h/stderr")
    SNAP=$(sed 's/.*"cost_usd"://' "$h/.claude/dev-workflows/cost-snapshots/comma.json" 2>/dev/null); rm -rf "$h"
    check "loc: with $var=$cloc the cost and the percentages are whole"     '[ -z "$ERR" ] && has "[$]12[.]8765" && has " 46%" && has "5h [^ ]+ 9%" && has "in:1[.]5k"'
    check "loc: and the cost saved for the cost entry is"                   '[ "$SNAP" = "12.8765}" ]'
  done
else
  echo "note no locale with a decimal comma here, and none could be built: its cases are not run"
fi
unset LOCPATH

# Where auto-compaction comes: measured from the tokens and their rounded share of the window,
# held against the size that is set.
# cmp_line <tokens> <percent> <window> <user settings> [NAME=value ...]: OUT = the lines, on 2.1.358 or CMPVER
cmp_line() {
  local h in; h=$(mktemp -d "$work/home.XXXXXX"); mkdir -p "$h/.claude"; printf '%s' "$4" > "$h/.claude/settings.json"
  in=$(jq -cn --argjson t "$1" --argjson p "$2" --argjson w "$3" --arg v "${CMPVER:-2.1.358}" --arg d "${CMPDIR:-/nonexistent}" --arg m "${CMPID:-claude-opus-5-6[1m]}" \
    '{version: $v, model: {id: $m, display_name: "Opus"}, workspace: {current_dir: $d, project_dir: $d},
      context_window: {total_input_tokens: $t, used_percentage: $p, context_window_size: $w}}')
  shift 4
  OUT=$(printf '%s' "$in" | env -u CLAUDE_CONFIG_DIR -u CLAUDE_CODE_AUTO_COMPACT_WINDOW -u CLAUDE_AUTOCOMPACT_PCT_OVERRIDE -u DISABLE_AUTO_COMPACT -u DISABLE_COMPACT \
        "$@" PATH="$work/bin:$PATH" HOME="$h" bash "$SCRIPT" 2>"$h/stderr" | sed "s/${esc}\[[0-9;]*m//g"); ERR=$(cat "$h/stderr"); rm -rf "$h"
}
ONEM='{"autoCompactWindow":1000000}'
OPUS='{"autoCompactWindow":200000,"modelSettings":{"claude-opus-5-6":{"autoCompactWindow":1000000},"claude-haiku-5-5":{"autoCompactWindow":300000}}}'
cmp_line 370000 37 1000000 "$ONEM"
check "compact: the size that is set, and in force"            '[ -z "$ERR" ] && has "win:1[.]0M compact:1[.]0M$"'
cmp_line 370000 93 1000000 "$ONEM"
check "compact: a size that is set and not in force is named"  'has "compact:400[.]0k ⚠ set:1[.]0M"'
cmp_line 370000 93 1000000 '{}'
check "compact: the default where nothing is set"              'has "compact:400[.]0k$"'
cmp_line 370000 93 1000000 '{"autoCompactWindow":"auto"}'
check "compact: and where auto is set"                         'has "compact:400[.]0k$"'
cmp_line 370000 37 1000000 "$OPUS"
check "compact: a size set for the model goes before the one for all" 'has "compact:1[.]0M$"'
cmp_line 300000 50 1000000 '{}'
check "compact: a size nobody names is measured"               'has "compact:~600[.]0k$"'
cmp_line 100000 50 200000 "$ONEM"
check "compact: a smaller model goes by its own window"        'has "compact:200[.]0k$"'
cmp_line 20000 2 1000000 "$ONEM"
check "compact: early in a conversation it is marked as about" 'has "compact:~1[.]0M$"'
cmp_line 20000 5 1000000 "$ONEM"
check "compact: and a size not in force is named there too"    'has "compact:~400[.]0k ⚠ set:1[.]0M"'
for t in 371000 379000; do
  cmp_line "$t" $((t / 10000 + (t == 371000))) 1000000 "$ONEM"
  check "compact: no false warning where $t is rounded up or down" 'has "compact:1[.]0M$"'
done
for m in us.anthropic.claude-opus-5-6-v1:0 anthropic.claude-opus-5-6 claude-opus-5-6@20270101 claude-opus-5-6-20270101; do
  CMPID=$m cmp_line 370000 37 1000000 "$OPUS"
  check "compact: the size for the model is found for $m"      'has "compact:1[.]0M$"'
done
cmp_line 370000 37 1000000 '{"autoCompactWindow":200000,"modelSettings":{"opus":{"autoCompactWindow":1000000}}}'
check "compact: and where the key is the short name"           'has "compact:1[.]0M$"'
CMPID=claude-opus-4-7 cmp_line 370000 37 1000000 '{"autoCompactWindow":1000000,"modelSettings":{"opus":{"autoCompactWindow":300000}}}'
check "compact: a short name, which means one model of several, gives no warning" 'has "compact:1[.]0M$"'
cmp_line 370000 37 1000000 '{"modelSettings":{"opus":{"autoCompactWindow":200000},"claude-opus-5-6":{"autoCompactWindow":1000000}}}'
check "compact: and the full name goes before it"              'has "compact:1[.]0M$"'
cmp_line 400000 100 1000000 '{"autoCompactWindow":200000}'
check "compact: at 100 percent it is marked as about"          'has "compact:~200[.]0k$"'
cmp_line 250000 50 1000000 "$ONEM" CLAUDE_CODE_AUTO_COMPACT_WINDOW=500k
check "compact: the variable goes before the file"             'has "compact:500[.]0k$"'
cmp_line 250000 25 1000000 '{"autoCompactEnabled":false}'
check "compact: switched off in the settings"                  'has "compact:off$"'
for v in DISABLE_AUTO_COMPACT=1 DISABLE_AUTO_COMPACT=Yes DISABLE_COMPACT=true; do
  cmp_line 250000 25 1000000 "$ONEM" "$v"
  check "compact: switched off by $v"                          'has "compact:off$"'
done
cmp_line 250000 25 1000000 "$ONEM" DISABLE_AUTO_COMPACT=0
check "compact: and not by a 0"                                'has "compact:1[.]0M$"'
mkdir -p "$work/cmp/.claude"; printf '{"autoCompactWindow":500000}' > "$work/cmp/.claude/settings.json"
CMPDIR="$work/cmp" cmp_line 250000 50 1000000 "$ONEM"
check "compact: the project's file goes before the user's"     'has "compact:500[.]0k$"'
printf '{"autoCompactWindow":"auto"}' > "$work/cmp/.claude/settings.json"
CMPDIR="$work/cmp" cmp_line 370000 93 1000000 "$ONEM"
check "compact: auto there ends the search"                    'has "compact:400[.]0k$"'
CMPVER=2.1.335 cmp_line 370000 37 1000000 "$ONEM"
check "compact: nothing where the share is of another window"  '[ -z "$ERR" ] && has "win:1[.]0M" && ! has "compact:"'
cmp_line 0 null 1000000 "$ONEM"
check "compact: nothing before the first response"             '[ -z "$ERR" ] && ! has "compact:"'
cmp_line 370000 37 1000000 '{broken'
check "compact: a settings file that is no JSON breaks nothing" '[ -z "$ERR" ] && has "compact:1[.]0M$"'

# ── Watchbill ─────────────────────────────────────────────────────────────────
# Where a Watchbill server is connected, a draw keeps a snapshot for the reporter and starts it in
# the background, at most once a minute. The plugin here is a stand-in whose watchbill.py notes the
# call in HOME/called, so no reporter is started, and jq is a wrapper that notes its arguments.
mkdir -p "$work/wbroot/scripts" "$work/wbbin" "$work/wbrepo" "$work/wbpy"
cat > "$work/wbroot/scripts/watchbill.py" <<'EOF'
import os, sys, time
home = os.environ["HOME"]
with open(os.path.join(home, "called"), "a") as fh:
    fh.write("%s LC_ALL=%s LC_NUMERIC=%s\n" % (" ".join(sys.argv[1:]), os.environ.get("LC_ALL", "-"), os.environ.get("LC_NUMERIC", "-")))
if os.path.exists(os.path.join(home, "slow")):
    time.sleep(3)
    open(os.path.join(home, "slept"), "w").close()
EOF
# the interpreter itself: a version manager's shim would look for its versions in the made-up HOME
ln -s "$(python3 -c 'import sys; print(sys.executable)')" "$work/wbbin/python3"
ln -s "$work/wbbin/python3" "$work/wbpy/python3"
printf '#!/bin/sh\nprintf "%%s\\n" "$@" >> "%s/jqargs"\nexec "%s" "$@"\n' "$work" "$(command -v jq)" > "$work/wbbin/jq"
chmod +x "$work/wbbin/jq"
git -C "$work/wbrepo" init -q -b feat/lantern
printf 'one\n' > "$work/wbrepo/page"
git -C "$work/wbrepo" add page
git -C "$work/wbrepo" -c user.name=t -c user.email=t@example.com -c maintenance.auto=false commit -q -m x
printf 'two\nthree\n' > "$work/wbrepo/page"

WBIN=$(jq -cn --arg d "$work/wbrepo" '{session_id: "wb-1", model: {display_name: "Opus"}, workspace: {current_dir: $d}, extra: {kept: [1]}}')
# wb_new [none]: WBH, a HOME with a server connected (or none) and the stand-in plugin noted
wb_new() {
  WBH=$(mktemp -d "$work/wbhome.XXXXXX"); WB="$WBH/.claude/dev-workflows"; mkdir -p "$WB"
  printf '{"oauthAccount":{"displayName":"ana@example.com","planDisplayName":"Max"}}' > "$WBH/.claude.json"
  printf 'edition=Shipwright\nplugin_version=9.9.9\n' > "$WB/statusline-identity"
  [ "${1:-}" = none ] && return
  : > "$WB/watchbill.json"; mkdir "$WB/watchbill"; printf '%s\n' "$work/wbroot" > "$WB/watchbill/root"
}
# wb_draw <stdin-json> [VAR=value ...]
wb_draw() {
  local in=$1 u="" v; shift
  for v in $ID_VARS CLAUDE_CONFIG_DIR WATCHBILL_TEST_HOME LC_ALL LC_NUMERIC CLAUDE_CODE_AUTO_COMPACT_WINDOW DISABLE_AUTO_COMPACT DISABLE_COMPACT; do u="$u -u $v"; done
  RAW=$(printf '%s' "$in" | env $u PATH="$work/wbbin:$work/bin:$PATH" HOME="$WBH" "$@" bash "$SCRIPT" 2>"$WBH/stderr")
  ERR=$(cat "$WBH/stderr"); OUT=$(printf '%s' "$RAW" | sed "s/${esc}\[[0-9;]*m//g")
}
# wb_calls <n>: whether the stand-in, started in the background, comes to n calls and no more
wb_calls() {
  local i
  for i in $(seq 1 60); do [ "$(cat "$WBH/called" 2>/dev/null | wc -l)" -ge "$1" ] && break; sleep 0.05; done
  [ "$1" = 0 ] && sleep 0.3
  [ "$(cat "$WBH/called" 2>/dev/null | wc -l)" -eq "$1" ]
}
wb_mode() { python3 -c 'import os, sys; print(oct(os.stat(sys.argv[1]).st_mode & 0o777)[2:])' "$1"; }
wb_snap() { jq -e "$1" "$WB/watchbill/status/wb-1.json" >/dev/null 2>&1; }
wb_new none; wb_draw "$WBIN"; bare=$RAW
check "wb: with no server nothing is written or started" '[ -z "$ERR" ] && [ ! -e "$WB/watchbill" ] && wb_calls 0'
: > "$WB/watchbill.json"; wb_draw "$WBIN"
check "wb: a server changes nothing of what is drawn" '[ -z "$ERR" ] && [ "$RAW" = "$bare" ]'
check "wb: with no root noted nothing is started and no snapshot is written" 'wb_calls 0 && [ ! -e "$WB/watchbill" ]'

rm -f "$work/jqargs"; wb_new; wb_draw "$WBIN"
check "wb: the line is the same with the stand-in noted" '[ -z "$ERR" ] && [ "$RAW" = "$bare" ]'
check "wb: the snapshot holds what Claude Code handed over" '[ "$(jq -cS .input "$WB/watchbill/status/wb-1.json")" = "$(printf %s "$WBIN" | jq -cS .)" ]'
check "wb: and what was worked out" 'wb_snap ".branch == \"feat/lantern\" and .added == 2 and .removed == 1 and .account == \"ana@example.com\" and .plan == \"Max\" and .route == \"\" and .shipwright == \"9.9.9\" and .usage == [] and (.at | . == floor and now - . < 30)"'
check "wb: files 0600, folders 0700" '[ "$(wb_mode "$WB/watchbill/status/wb-1.json")" = 600 ] && [ "$(wb_mode "$WB/watchbill/status")" = 700 ] && [ "$(wb_mode "$WB/watchbill/asked")" = 700 ] && [ "$(wb_mode "$WB"/watchbill/asked/*)" = 600 ]'
check "wb: nothing is left beside it" '[ "$(ls "$WB/watchbill/status")" = wb-1.json ]'
check "wb: no e-mail address or branch is an argument of jq" '[ -s "$work/jqargs" ] && ! grep -q "ana@example.com" "$work/jqargs" && ! grep -q "feat/lantern" "$work/jqargs"'
check "wb: the reporter is started, with no locale set where the caller had none" 'wb_calls 1 && grep -qx "run LC_ALL=- LC_NUMERIC=-" "$WBH/called"'

sleep 1; wb_draw "${WBIN/Opus/Sonnet}"
check "wb: of two drawings a second apart the later one stands" 'wb_snap ".input.model.display_name == \"Sonnet\""'
check "wb: and the reporter is not started again within a minute" 'wb_calls 1'
for when in -61 3600; do
  rm -f "$WBH/called"
  for f in "$WB"/watchbill/asked/*; do echo "$(( $(date +%s) + when ))" > "$f"; done
  wb_draw "$WBIN" LC_ALL=POSIX
  check "wb: with the last start $when seconds from now, it is started, with the caller's locale" 'wb_calls 1 && grep -qx "run LC_ALL=POSIX LC_NUMERIC=-" "$WBH/called"'
done
for f in "$WB"/watchbill/asked/*; do echo 'a[$(touch '"$work"'/ran-wb)]' > "$f"; done
rm -f "$WBH/called"; wb_draw "$WBIN"
check "wb: a damaged time is none, and is not run" 'wb_calls 1 && [ ! -e "$work/ran-wb" ] && [ -z "$ERR" ]'
rm -f "$WBH/called"; wb_draw "$WBIN" CLAUDE_CONFIG_DIR="$WBH/other.config"
check "wb: another config folder has a minute of its own" 'wb_calls 1 && [ "$(ls "$WB/watchbill/asked" | wc -l)" -eq 2 ] && ! ls "$WB/watchbill/asked" | grep -q "[^A-Za-z0-9_]"'

wb_new; : > "$WBH/slow"; before=$(date +%s); wb_draw "$WBIN"; after=$(date +%s)
check "wb: a draw does not wait for the reporter's start" '[ $(( after - before )) -le 2 ] && [ ! -e "$WBH/slept" ]'
slow_home=$WBH

here_was=$PWD; cd "$work" || exit 2
for root in "$work/nowhere" wbroot ""; do
  wb_new; printf '%s\n' "$root" > "$WB/watchbill/root"; wb_draw "$WBIN"
  check "wb: a root that is '$root' starts nothing, and no snapshot is written: the plugin is not there any more" 'wb_calls 0 && [ -z "$ERR" ] && [ "$RAW" = "$bare" ] && [ "$(ls "$WB/watchbill")" = root ]'
done
cd "$here_was" || exit 2

for sid in ../x "a b" -x _x "$(printf 'a%.0s' $(seq 1 101))"; do
  wb_new; wb_draw "$(printf %s "$WBIN" | jq -c --arg s "$sid" '.session_id = $s')"
  check "wb: a session id of ${#sid} characters that can name no file gets none" '[ -z "$(find "$WBH" -name "*.json" -path "*watchbill/*")" ] && [ -z "$ERR" ]'
done

# drawn [limit]: wb_draw in a process that is ended after 5 seconds, so that a draw that hangs fails its case
wb_bounded() {
  RAW=$(printf '%s' "$WBIN" | env -u CLAUDE_CONFIG_DIR -u WATCHBILL_TEST_HOME PATH="$work/wbbin:$work/bin:$PATH" HOME="$WBH" python3 -c '
import subprocess, sys
try:
    sys.exit(subprocess.run(["bash", sys.argv[1]], timeout=5).returncode)
except subprocess.TimeoutExpired:
    sys.exit(124)' "$SCRIPT" 2>"$WBH/stderr"); CODE=$?; ERR=$(cat "$WBH/stderr")
}
wb_new; wb_draw "$WBIN"; wb_calls 1; asked=$(ls "$WB"/watchbill/asked/*); name=${asked##*/}
ln "$asked" "$WBH/other-name"; echo 1 > "$asked"; wb_draw "$WBIN"
check "wb: the time of a start is written beside and moved over it" '[ "$(cat "$WBH/other-name")" = 1 ] && [ "$(cat "$asked")" -gt 1 ] && [ "$(ls "$WB/watchbill/asked")" = "$name" ]'
for what in pipe link folder; do
  wb_new; mkdir "$WB/watchbill/asked"; echo 1 > "$WBH/target"
  case $what in
    pipe) mkfifo "$WB/watchbill/asked/$name" ;;
    link) ln -s "$WBH/target" "$WB/watchbill/asked/$name" ;;
    folder) mkdir "$WB/watchbill/asked/$name" ;;
  esac
  wb_bounded
  check "wb: a $what where the time of a start belongs is passed over, and nothing is started" \
    '[ "$CODE" = 0 ] && [ -z "$ERR" ] && wb_calls 0 && [ "$(cat "$WBH/target")" = 1 ] && [ "$(ls -A "$WB/watchbill/asked")" = "$name" ] && [ ! -f "$WB/watchbill/asked/$name" -o -L "$WB/watchbill/asked/$name" ]'
done

# a slow disk: an mv that takes a second. The line comes first all the same
mkdir -p "$work/wbslow"; printf '#!/bin/sh\nsleep 1\nexec "%s" "$@"\n' "$(command -v mv)" > "$work/wbslow/mv"; chmod +x "$work/wbslow/mv"
# a loaded machine can make it late: up to three tries, and the first in time counts
for i in 1 2 3; do
wb_new
times=$(printf '%s' "$WBIN" | env -u CLAUDE_CONFIG_DIR -u WATCHBILL_TEST_HOME PATH="$work/wbslow:$work/wbbin:$work/bin:$PATH" HOME="$WBH" python3 -c '
import os, subprocess, sys, time
began = time.monotonic()
child = subprocess.Popen(["bash", sys.argv[1]], stdout=subprocess.PIPE)
os.read(child.stdout.fileno(), 65536)
first = time.monotonic() - began
child.communicate()
print("yes" if first < 0.8 and time.monotonic() - began >= 1 else "%.2f" % first)' "$SCRIPT")
[ "$times" = yes ] && break
done
check "wb: on a slow disk the line is printed before the snapshot is in place" '[ "$times" = yes ] && wb_snap .at'

# a snapshot that takes its time: what stands there stays whole until the new one is there
mkdir -p "$work/wbhalf"
cat > "$work/wbhalf/jq" <<EOF
#!/bin/sh
case "\$*" in *WB_AT*) "$work/wbbin/jq" "\$@" > "$work/half.\$\$"; head -c 20 "$work/half.\$\$"; sleep 1; tail -c +21 "$work/half.\$\$" ;; *) exec "$work/wbbin/jq" "\$@" ;; esac
EOF
chmod +x "$work/wbhalf/jq"
wb_new; wb_draw "$WBIN"
wb_draw "${WBIN/Opus/Sonnet}" PATH="$work/wbhalf:$work/wbbin:$work/bin:$PATH" & half=$!
sleep 0.6
check "wb: while a snapshot is being written the one before it stands, whole" 'wb_snap ".input.model.display_name == \"Opus\""'
wait "$half"
check "wb: and then the new one" 'wb_snap ".input.model.display_name == \"Sonnet\""'

# several drawings at the same moment, of one session and of another
wb_new; pids=""
for i in 1 2 3 4 5 6 7 8; do
  ( WB_I=$i; in=${WBIN/Opus/Opus $i}; [ $i -gt 6 ] && in=${in/wb-1/wb-2}
    printf '%s' "$in" | env -u CLAUDE_CONFIG_DIR -u WATCHBILL_TEST_HOME PATH="$work/wbbin:$work/bin:$PATH" HOME="$WBH" bash "$SCRIPT" >"$WBH/line.$i" 2>"$WBH/err.$i" ) & pids="$pids $!"
done
wait $pids
check "wb: drawings at the same moment print nothing on stderr and their whole line" '[ -z "$(cat "$WBH"/err.*)" ] && [ "$(grep -l "Opus" "$WBH"/line.* | wc -l)" -eq 8 ]'
check "wb: and leave one whole snapshot for each session, and no other file" 'wb_snap ".input.model.display_name | startswith(\"Opus \")" && jq -e ".input.session_id == \"wb-2\"" "$WB/watchbill/status/wb-2.json" >/dev/null && [ "$(ls "$WB/watchbill/status" | tr "\n" " ")" = "wb-1.json wb-2.json " ] && [ "$(ls "$WB/watchbill/asked" | wc -l)" -eq 1 ]'
for i in $(seq 1 60); do [ -s "$WBH/called" ] && break; sleep 0.05; done

wb_new; : > "$WB/watchbill/status"; : > "$WB/watchbill/asked"; wb_draw "$WBIN"
check "wb: where nothing can be written the line is the same, and nothing is started" '[ -z "$ERR" ] && [ "$RAW" = "$bare" ] && wb_calls 0'
wb_new none; wb_draw "not json"; bare_err=$ERR
wb_new; wb_draw "not json"
check "wb: input that is no JSON leaves no snapshot, and nothing more on stderr than with no server" '[ "$ERR" = "$bare_err" ] && [ -z "$(ls "$WB/watchbill/status" 2>/dev/null)" ]'
wb_new; wb_draw "$WBIN" PATH="$work/wbpy:$work/bin:$work/nojq"
check "wb: without jq there is no snapshot, and the reporter is started all the same" '[ ! -e "$work/nojq/jq" ] && [ -z "$ERR" ] && [ ! -e "$WB/watchbill/status" ] && wb_calls 1'
wb_new; wb_draw "$WBIN" PATH="$work/bin:$work/nojq"
check "wb: without python3 nothing is started" '[ -z "$ERR" ] && wb_calls 0'

# usage_at: whose numbers these are goes by the time of the file, which is that of whoever was signed in then
wb_usage() { # wb_usage <age in seconds> [VAR=value ...]: a draw with a reply that is so old; FETCHED = its time
  wb_new; cp "$work/budget.json" "$WB/plan-usage.json"; touch "$WB/plan-usage.attempt"
  FETCHED=$(python3 -c 'import os, sys, time; t = int(time.time()) - int(sys.argv[2]); os.utime(sys.argv[1], (t, t)); print(t)' "$WB/plan-usage.json" "$1")
  shift; wb_draw "$WBIN" "$@"
}
wb_usage 5000 WORKFLOWS_STATUSLINE_PLAN_USAGE=1
check "wb: a reply that is too old to be drawn has no time in the snapshot either" 'wb_snap ".usage == [] and has(\"usage_at\") and .usage_at == null"'
wb_usage 1000
check "wb: nor has one where the plan usage is switched off" 'wb_snap ".usage == [] and has(\"usage_at\") and .usage_at == null"'
wb_usage 1000 WORKFLOWS_STATUSLINE_PLAN_USAGE=1 ANTHROPIC_API_KEY=x
check "wb: when the plan usage was fetched is in the snapshot" 'wb_snap ".usage_at == $FETCHED"'
check "wb: the plan usage and the route are in the snapshot" 'wb_snap ".route == \"API key\" and .account == \"\" and .plan == \"\" and (.usage | map(.name) == [\"7d\", \"7d-fable\", \"usage\"]) and .usage[0].percent == 35 and (.usage[0].resets_at > now) and .usage[2].resets_at == null and .usage[2].note == \"\$425.54 / \$1000.00 monthly\""'
# the amounts of the budget, as numbers beside the text, which is drawn as it was
wb_money() { # wb_money <jq filter on extra_usage>
  wb_new; jq ".extra_usage |= ($1)" "$work/budget.json" > "$WB/plan-usage.json"; touch "$WB/plan-usage.attempt"
  wb_draw "$WBIN" WORKFLOWS_STATUSLINE_PLAN_USAGE=1
}
wb_has() { wb_snap ".usage[2] | [.spent, .budget, .currency] == $1"; }
wb_money .
check "wb: the budget's amounts are numbers in the snapshot" 'wb_has "[425.54, 1000, \"USD\"]" && has "usage [^ ]+ 43% \\\$425.54 / \\\$1000.00 monthly$"'
check "wb: another limit has none" 'wb_snap "[.usage[:2][] | .spent, .budget, .currency] == [null, null, \"\", null, null, \"\"]"'
wb_money '.used_credits = 1234567 | .monthly_limit = 50000000 | .decimal_places = 4'
check "wb: with other decimal places" 'wb_has "[123.4567, 5000, \"USD\"]"'
wb_money '.used_credits = null | del(.currency, .decimal_places)'
check "wb: nothing spent, no currency named" 'wb_has "[0, 1000, \"USD\"]"'
wb_money '.currency = "EUR"'
check "wb: another currency" '[ -z "$ERR" ] && wb_has "[425.54, 1000, \"EUR\"]" && wb_snap ".usage[2].note == \"EUR 425.54 / EUR 1000.00 monthly\"" && has "EUR 425.54 / EUR 1000.00 monthly$"'
wb_money '.currency = ""'
check "wb: one that has no name is not taken for dollars" 'wb_has "[425.54, 1000, \"\"]"'

# where Claude compacts the conversation by itself, as the line says it: a number without its `~`, whether it is off, and the size that is set where another is in force
# wb_compact <tokens> <percent> <user settings> <version> <wanted: [compact_at, compact_off, compact_set]> <what the line says> [VAR=value ...]
wb_compact() {
  local in want=$5 said=$6 name="$1 tokens, $2 percent, $3, $4 ${*:7}"
  wb_new; printf '%s' "$3" > "$WBH/.claude/settings.json"
  in=$(printf '%s' "$WBIN" | jq -c --argjson t "$1" --argjson p "$2" --arg v "$4" '. + {version: $v, model: {id: "claude-opus-5-6[1m]", display_name: "Opus"},
      context_window: {total_input_tokens: $t, used_percentage: $p, context_window_size: 1000000}}')
  shift 6; wb_draw "$in" "$@"
  check "wb: where Claude compacts: $name" '[ -z "$ERR" ] && wb_snap "has(\"compact_at\") and [.compact_at, .compact_off, .compact_set] == $want" && if [ -n "$said" ]; then has "$said$"; else ! has "compact:"; fi'
}
wb_compact 370000 37 '{"autoCompactWindow":1000000}' 2.1.358 '[1000000, false, null]' 'compact:1[.]0M'
wb_compact 370000 93 '{"autoCompactWindow":1000000}' 2.1.358 '[400000, false, 1000000]' 'compact:400[.]0k ⚠ set:1[.]0M'
wb_compact 20000 5 '{"autoCompactWindow":1000000}' 2.1.358 '[400000, false, 1000000]' 'compact:~400[.]0k ⚠ set:1[.]0M'
wb_compact 300000 50 '{}' 2.1.358 '[600000, false, null]' 'compact:~600[.]0k'
wb_compact 20000 2 '{}' 2.1.358 '[1000000, false, null]' 'compact:~1[.]0M'
wb_compact 250000 25 '{"autoCompactEnabled":false}' 2.1.358 '[null, true, null]' 'compact:off'
wb_compact 250000 25 '{}' 2.1.358 '[null, true, null]' 'compact:off' DISABLE_COMPACT=1
wb_compact 370000 37 '{}' 2.1.335 '[null, null, null]' ''
wb_compact 0 null '{}' 2.1.358 '[null, null, null]' ''

# a reply for each Claude folder: they can have different sign-ins
short() { python3 -c 'import hashlib, os, sys; print(hashlib.sha256(os.fsencode(os.path.realpath(sys.argv[1]))).hexdigest()[:8])' "$1"; }
wb_usage 1000
mkdir "$WBH/other" "$WBH/third"; ln -s "$WBH/other" "$WBH/link"; ln -s "$WBH/.claude" "$WBH/usual"
own="$WB/plan-usage-$(short "$WBH/other")"
jq '.seven_day.utilization = 61' "$work/budget.json" > "$own.json"; touch "$own.attempt" "$WB/plan-usage-$(short "$WBH/third").attempt"
for dir in "$WBH/other" "$WBH/other/" "$WBH/link"; do
  wb_draw "$WBIN" WORKFLOWS_STATUSLINE_PLAN_USAGE=1 CLAUDE_CONFIG_DIR="$dir"
  check "wb: a Claude folder of its own has a reply of its own: ${dir#"$WBH"}" 'wb_snap ".usage[0].percent == 61 and .usage_at != $FETCHED" && has "7d [^ ]+ 61%"'
done
wb_draw "$WBIN" WORKFLOWS_STATUSLINE_PLAN_USAGE=1 CLAUDE_CONFIG_DIR="$WBH/third"
check "wb: one without a reply shows none of another's" '[ -z "$ERR" ] && wb_snap ".usage == [] and .usage_at == null"'
for dir in "$WBH/.claude" "$WBH/usual"; do
  wb_draw "$WBIN" WORKFLOWS_STATUSLINE_PLAN_USAGE=1 CLAUDE_CONFIG_DIR="$dir"
  check "wb: the usual folder keeps its file, also where it is named: ${dir#"$WBH"}" 'wb_snap ".usage[0].percent == 35 and .usage_at == $FETCHED"'
done
# what is asked for, with stand-ins that note it: the token of each folder, into its own file
mkdir "$work/asks"
cat > "$work/asks/curl" <<'EOF'
#!/bin/sh
sed -n 's/.*Bearer \([a-z-]*\).*/\1/p' >> "$HOME/tokens"
while [ $# -gt 0 ]; do [ "$1" = -o ] && printf '{}' > "$2"; shift; done
printf 200
EOF
printf '#!/bin/sh\ntouch "$HOME/keychain"\nprintf %%s '"'"'{"claudeAiOauth":{"accessToken":"of-the-keychain"}}'"'"'\n' > "$work/asks/security"
chmod +x "$work/asks/curl" "$work/asks/security"
wb_asks() { # wb_asks <file it goes to> [VAR=value ...]
  local file=$1 i; shift
  wb_draw "$WBIN" PATH="$work/asks:$work/wbbin:$work/bin:$PATH" WORKFLOWS_STATUSLINE_PLAN_USAGE=1 "$@"
  for i in $(seq 1 100); do [ -e "$WB/$file.json" ] && break; sleep 0.05; done
}
wb_replies() { (LC_ALL=C; cd "$WB" && echo plan-usage*); }  # in one order, whatever the locale and the folder's digits
wb_new; mkdir "$WBH/other"; name=$(short "$WBH/other")
printf '{"claudeAiOauth":{"accessToken":"of-the-other"}}' > "$WBH/other/.credentials.json"
wb_asks "plan-usage-$name" CLAUDE_CONFIG_DIR="$WBH/other"
check "wb: a folder of its own asks with its own token, not with that of the Keychain, which is the usual folder's" '[ "$(cat "$WBH/tokens")" = of-the-other ] && [ ! -e "$WBH/keychain" ] && [ "$(wb_replies)" = "plan-usage-$name.attempt plan-usage-$name.json" ]'
wb_asks plan-usage
check "wb: and keeps the usual one from nothing" '[ "$(cat "$WBH/tokens")" = "of-the-other
of-the-keychain" ] && [ "$(wb_replies)" = "plan-usage-$name.attempt plan-usage-$name.json plan-usage.attempt plan-usage.json" ]'

# the slow stand-in is done before the folder it writes into goes
for i in $(seq 1 100); do [ -e "$slow_home/slept" ] && break; sleep 0.1; done

check "no case ran curl or security" '! ls "$work"/called-* >/dev/null 2>&1'

echo "statusline selftest: $pass passed, $fail failed"
[ "$fail" -eq 0 ]
