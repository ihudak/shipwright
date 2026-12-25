#!/usr/bin/env bash
# Self-test of workflows-core's statusline-refresh hook: the identity record
# (~/.claude/dev-workflows/statusline-identity) it writes for the status line's first line.
#
# Each case runs the shipped hook under `env -i` with a HOME of its own and a PATH holding only
# symlinks to the tools the hook uses, so `jq` is never reachable, and records the hook's output,
# exit code and the record it left. Fixture plugin roots are built per case. It lives outside the
# plugin, so it never ships in a user's plugin cache. Needs bash.
#
# Usage: bash scripts/selftests/statusline_refresh_selftest.sh   — exit 0 when every case passes.
set -u

here=$(cd "$(dirname "$0")" && pwd)
HOOK="$here/../../plugins/workflows-core/hooks/statusline-refresh.sh"
[ -f "$HOOK" ] || { echo "statusline refresh selftest: no hook at $HOOK" >&2; exit 2; }

work=$(mktemp -d "${TMPDIR:-/tmp}/statusline-refresh-selftest.XXXXXX")
trap 'chmod -R u+w "$work" 2>/dev/null; rm -rf "$work"' EXIT
pass=0
fail=0

mkdir -p "$work/bin"
for tool in bash sed grep awk head cut tr cmp cp mv rm touch chmod cat mkdir shasum sha256sum; do
  p=$(command -v "$tool" 2>/dev/null)
  case "$p" in /*) ln -s "$p" "$work/bin/$tool" ;; esac
done

check() {
  local name=$1; shift
  if eval "$@"; then pass=$((pass + 1)); printf 'ok   %s\n' "$name"
  else fail=$((fail + 1)); printf 'FAIL %s\n' "$name"; fi
}

# plugin <root> <version> <changelog-heading-line|-> <edition-line|-|none>
plugin() {
  local root=$1 ver=$2 head=$3 ed=$4
  mkdir -p "$root/scripts" "$root/.claude-plugin" "$root/hooks"
  printf '#!/usr/bin/env bash\necho shipped\n' > "$root/scripts/statusline-command.sh"
  printf '{\n  "name": "workflows-core",\n  "version": "%s",\n  "description": "x"\n}\n' "$ver" > "$root/.claude-plugin/plugin.json"
  { printf '# Changelog\n\n'; [ "$head" = - ] || printf '%s\n\nnotes\n\n' "$head"; printf '## [0.0.1] — 2020-01-01\n'; } > "$root/CHANGELOG.md"
  case "$ed" in
    none) rm -f "$root/edition" ;;
    -) : > "$root/edition" ;;
    *) printf '%s\n' "$ed" > "$root/edition" ;;
  esac
}

# home <root> <home> <same|other|stale-recorded|none>
home() {
  local root=$1 h=$2 kind=$3 d="$2/.claude/dev-workflows"
  mkdir -p "$d"
  case "$kind" in
    same) cp "$root/scripts/statusline-command.sh" "$d/statusline-command.sh" ;;
    other) printf 'edited by hand\n' > "$d/statusline-command.sh" ;;
    stale-recorded)
      # the hash the hook's own sha() takes: shasum where it is, else sha256sum (macOS has no sha256sum)
      printf 'old version\n' > "$d/statusline-command.sh"
      if [ -e "$work/bin/shasum" ]; then "$work/bin/shasum" -a 256 "$d/statusline-command.sh" 2>/dev/null
      else "$work/bin/sha256sum" "$d/statusline-command.sh" 2>/dev/null; fi | cut -d' ' -f1 > "$d/statusline-command.sh.sha256" ;;
  esac
}

hash() { if [ -e "$work/bin/shasum" ]; then "$work/bin/shasum" -a 256 "$1"; else "$work/bin/sha256sum" "$1"; fi 2>/dev/null | cut -d' ' -f1; }

ALL_OUT=''
ALL_RC=0
n=0
# run <case-name> <with-root:1|0>  — uses $root and $h; sets OUT, RC, SIDE (the record without its
# plugin_root line) and PROOT (that line's value, empty where there is none)
run() {
  local withroot=${1:-1}
  if [ "$withroot" = 1 ]; then
    OUT=$(env -i PATH="$work/bin" HOME="$h" CLAUDE_PLUGIN_ROOT="$root" bash "$HOOK" 2>&1); RC=$?
  else
    OUT=$(env -i PATH="$work/bin" HOME="$h" bash "$HOOK" 2>&1); RC=$?
  fi
  SIDE=$(grep -v '^plugin_root=' "$h/.claude/dev-workflows/statusline-identity" 2>/dev/null)
  PROOT=$(sed -n 's/^plugin_root=//p' "$h/.claude/dev-workflows/statusline-identity" 2>/dev/null)
  ALL_OUT="$ALL_OUT$OUT"
  [ "$RC" = 0 ] || ALL_RC=$RC
}
fresh() { n=$((n + 1)); root="$work/c$n/root"; h="$work/c$n/home"; mkdir -p "$h"; }

v=9.8.7; d=2026-01-02; H="## [$v] — $d"
cur=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02\ninstalled_edition=Shipwright\ninstalled_version=9.8.7\ninstalled_date=2026-01-02'
seed=$'edition=Shipwright\nplugin_version=1.0.0\nplugin_date=2025-12-31\ninstalled_edition=Shipwright\ninstalled_version=1.0.0\ninstalled_date=2025-12-31'
exp3=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02\ninstalled_edition=Shipwright\ninstalled_version=1.0.0\ninstalled_date=2025-12-31'
exp4=$'edition=Shipwright\nplugin_version=9.8.7\nplugin_date=2026-01-02'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run
check "h1 an unedited install writes all six keys, in order" '[ "$SIDE" = "$cur" ]'
check "h16 the record names the plugin root the hook ran from, last" '[ "$PROOT" = "$root" ] && tail -n 1 "$h/.claude/dev-workflows/statusline-identity" | grep -qx "plugin_root=$root"'

n=$((n + 1)); root="$work/c$n/ro;ot"; h="$work/c$n/home"; mkdir -p "$h"; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run
check "h17 a root holding a character outside the set is left out, and the rest written" '[ -z "$PROOT" ] && [ "$SIDE" = "$cur" ]'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" other
printf '%s\n' "$seed" > "$h/.claude/dev-workflows/statusline-identity"; run
check "h3 a hand-edited copy keeps the installed_* the record held" '[ "$SIDE" = "$exp3" ]'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" other; run
check "h4 a hand-edited copy with no earlier record gets no installed_*" '[ "$SIDE" = "$exp4" ]'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" stale-recorded; run
check "h5 a copy the refresh replaced is recorded as installed" '[ "$SIDE" = "$cur" ] && cmp -s "$root/scripts/statusline-command.sh" "$h/.claude/dev-workflows/statusline-command.sh"'

fresh; plugin "$root" "$v" "## [$v] — Unreleased" Shipwright; home "$root" "$h" same; run
check "h6 an Unreleased heading reads as unreleased" 'grep -qx "plugin_date=unreleased" <<<"$SIDE"'

fresh; plugin "$root" "$v" "## [9.8.6] — 2026-02-02" Shipwright; home "$root" "$h" same; run
check "h7 no heading for the version reads as unreleased" 'grep -qx "plugin_date=unreleased" <<<"$SIDE"'

fresh; plugin "$root" "$v" "## [9.8.70] — 2026-03-04" Shipwright; home "$root" "$h" same; run
check "h8 9.8.70's heading is not 9.8.7's" 'grep -qx "plugin_date=unreleased" <<<"$SIDE"'

fresh; plugin "$root" "$v" "$H" none; home "$root" "$h" same; run; S9a=$SIDE
fresh; plugin "$root" "$v" "$H" -; home "$root" "$h" same; run; S9b=$SIDE
check "h9 no edition file, or an empty one, reads as Shipwright" 'grep -qx "edition=Shipwright" <<<"$S9a" && grep -qx "edition=Shipwright" <<<"$S9b"'

fresh; plugin "$root" "$v" "$H" Shipwright-ACME; home "$root" "$h" same; run
check "h10 a fork's edition file names the fork" 'grep -qx "edition=Shipwright-ACME" <<<"$SIDE" && grep -qx "installed_edition=Shipwright-ACME" <<<"$SIDE"'

x50=$(printf 'x%.0s' $(seq 1 50))
fresh; plugin "$root" "$v" "$H" "Ship$(printf '\033')[31m;wright/$x50"; home "$root" "$h" same; run
check "h11 every value keeps only [A-Za-z0-9 ._+-], at most 40 characters" \
  '[ -n "$SIDE" ] && ! grep -qvE "^[a-z_]+=[A-Za-z0-9 ._+-]{0,40}$" <<<"$SIDE"'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run 0
check "h12 no CLAUDE_PLUGIN_ROOT writes no record" '[ ! -e "$h/.claude/dev-workflows/statusline-identity" ]'

fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" none; run
check "h13 no installed status line writes no record" '[ ! -e "$h/.claude/dev-workflows/statusline-identity" ]'

check "h14 jq is not on the PATH every run used" '[ ! -e "$work/bin/jq" ]'

if [ "$(id -u)" = 0 ]; then
  echo "skip h15 (running as root: a read-only directory does not stop the write)"
else
  fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" other
  printf '%s\n' "$seed" > "$h/.claude/dev-workflows/statusline-identity"
  chmod a-w "$h/.claude/dev-workflows"; run; chmod u+w "$h/.claude/dev-workflows"
  check "h15 a write that fails leaves the earlier record" '[ "$SIDE" = "$seed" ]'
fi

# a copy installed before fingerprints were recorded: known by the list of every script ever shipped
fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" none
inst="$h/.claude/dev-workflows/statusline-command.sh"
printf 'shipped long ago\n' > "$inst"; { echo '# comment'; hash "$inst"; } > "$root/hooks/statusline-shipped.sha256"; run
check "h18 an unedited copy with no fingerprint is brought up to date, and recorded" \
  'cmp -s "$root/scripts/statusline-command.sh" "$inst" && [ "$(cat "$inst.sha256")" = "$(hash "$inst")" ] && [ "$SIDE" = "$cur" ]'
fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" none
inst="$h/.claude/dev-workflows/statusline-command.sh"
printf 'shipped long ago\n' > "$inst"; hash "$inst" > "$root/hooks/statusline-shipped.sha256"; printf 'and edited\n' >> "$inst"; was=$(cat "$inst"); run
check "h19 an edited one is left alone" '[ "$(cat "$inst")" = "$was" ] && [ ! -e "$inst.sha256" ]'
fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run
inst="$h/.claude/dev-workflows/statusline-command.sh"
printf 'shipped long ago\n' > "$inst"; hash "$inst" > "$root/hooks/statusline-shipped.sha256"; was=$(cat "$inst"); run
check "h26 an older script a person put back stays: the fingerprint says another was installed" '[ "$(cat "$inst")" = "$was" ]'
list="$here/../../plugins/workflows-core/hooks/statusline-shipped.sha256"
check "h20 the list this plugin ships holds hashes alone" '[ "$(grep -v "^#" "$list" | grep -cvE "^[0-9a-f]{64}$")" = 0 ] && [ "$(grep -v "^#" "$list" | sort -u | wc -l | tr -d " ")" = "$(grep -cv "^#" "$list")" ] && [ "$(grep -cv "^#" "$list")" -ge 20 ]'

# a session that has run since before an update holds the older version's hook: it puts nothing back
fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run; new=$SIDE; newroot=$PROOT; inst="$h/.claude/dev-workflows/statusline-command.sh"
root="$work/c$n/old"; plugin "$root" 9.8.6 "## [9.8.6] — 2026-01-01" Shipwright; printf 'older script\n' > "$root/scripts/statusline-command.sh"
mkdir -p "$h/.claude/plugins"; printf '{"plugins": {"workflows-core@m": [{"installPath": "%s"}]}}\n' "$newroot" > "$h/.claude/plugins/installed_plugins.json"
run
check "h21 an older session's hook leaves the newer script and record" '[ "$SIDE" = "$new" ] && [ "$PROOT" = "$newroot" ] && ! cmp -s "$root/scripts/statusline-command.sh" "$inst"'
printf '{"plugins": {"workflows-core@m": [{"installPath": "%s"}]}}\n' "$root" > "$h/.claude/plugins/installed_plugins.json"; run
check "h22 the version installed now is followed, an older one too" 'cmp -s "$root/scripts/statusline-command.sh" "$inst" && grep -qx "plugin_version=9.8.6" <<<"$SIDE" && [ "$PROOT" = "$root" ]'
printf '%s\n' "$new" "plugin_root=$newroot" > "$h/.claude/dev-workflows/statusline-identity"; printf '{}\n' > "$h/.claude/plugins/installed_plugins.json"
root="$work/c$n/cfg/plugins/cache/m/workflows-core/9.8.5"; plugin "$root" 9.8.5 "## [9.8.5] — 2025-12-30" Shipwright; printf 'oldest script\n' > "$root/scripts/statusline-command.sh"
printf '{"plugins": {"workflows-core@m": [{"installPath": "%s"}]}}\n' "$root" > "$work/c$n/cfg/plugins/installed_plugins.json"; run
check "h25 the registry is the one beside the cache the plugin runs from" 'cmp -s "$root/scripts/statusline-command.sh" "$inst" && [ "$PROOT" = "$root" ]'
root="$work/c$n/fork"; plugin "$root" 1.2.3 "## [1.2.3] — 2026-01-05" Shipwright-ACME; printf 'fork script\n' > "$root/scripts/statusline-command.sh"
printf '{}\n' > "$h/.claude/plugins/installed_plugins.json"; run
check "h24 another edition's version numbers are never compared" 'cmp -s "$root/scripts/statusline-command.sh" "$inst" && grep -qx "edition=Shipwright-ACME" <<<"$SIDE"'
fresh; plugin "$root" "9.10.0" "## [9.10.0] — 2026-01-03" Shipwright; home "$root" "$h" stale-recorded
printf '%s\n' "$seed" | sed 's/1\.0\.0/9.9.0/' > "$h/.claude/dev-workflows/statusline-identity"; run
check "h23 versions are compared as numbers" 'grep -qx "installed_version=9.10.0" <<<"$SIDE"'

# /clear and a compaction run the hook of the version the session started with: after an update it leaves the record older
# than the registry, which is where the status line looks for one
fresh; plugin "$root" "$v" "$H" Shipwright; home "$root" "$h" same; run
side="$h/.claude/dev-workflows/statusline-identity"; reg="$h/.claude/plugins/installed_plugins.json"; mkdir -p "$h/.claude/plugins"
touch -t 202601010000 "$side"; printf '{"plugins": {"workflows-core@m": [{"installPath": "%s"}]}}\n' "$work/c$n/newer" > "$reg"; run
check "h27 an older session's hook, run after an update, does not hide the update" '[ "$reg" -nt "$side" ] && [ "$SIDE" = "$cur" ]'
touch -t 202601010000 "$side"; printf '{"plugins": {"workflows-core@m": [{"installPath": "%s"}]}}\n' "$root" > "$reg"; run
check "h28 the version installed now dates the record anew" '[ ! "$reg" -nt "$side" ] && [ "$SIDE" = "$cur" ]'

# last, so that it covers every run above, h15's included
check "h2 the hook printed nothing and exited 0 on every run" '[ -z "$ALL_OUT" ] && [ "$ALL_RC" = 0 ]'

echo "statusline refresh selftest: $pass passed, $fail failed"
[ "$fail" = 0 ]
