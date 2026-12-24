#!/usr/bin/env bash
# Self-test of dev-workflows' preload-context hook: the status and the last commits it puts beside a
# typed /implement, /vuln or /dev-workflows:upgrade.
#
# Each case runs the shipped hook in a throwaway repository, with none of the user's git settings. The
# hostile one names a program for each thing a plain `git status` or `git log` runs, and holds a json.py
# that a python3 started there would import; the test first sees plain git and plain python3 run them, so
# a fixture that runs nothing fails. It lives outside the plugin, so it never ships in a user's plugin cache.
#
# Usage: bash scripts/selftests/preload_context_selftest.sh   — exit 0 when every case passes.
set -u

here=$(cd "$(dirname "$0")" && pwd)
HOOK=${PRELOAD_CONTEXT_HOOK:-$(cd "$here/../../plugins/dev-workflows/hooks" && pwd)/preload-context.sh}
[ -f "$HOOK" ] || { echo "preload context selftest: no hook at $HOOK" >&2; exit 2; }

work=$(cd "$(mktemp -d "${TMPDIR:-/tmp}/preload-context-selftest.XXXXXX")" && pwd -P)
trap 'rm -rf "$work"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_CEILING_DIRECTORIES=$work PYTHONDONTWRITEBYTECODE=1
pass=0
fail=0

check() {
  local name=$1; shift
  if eval "$@"; then pass=$((pass + 1)); printf 'ok   %s\n' "$name"
  else fail=$((fail + 1)); printf 'FAIL %s\n%s\n' "$name" "$OUT"; fi
}

# ask <folder> [<prompt>]: what the hook prints there in OUT, its exit code in RC
ask() { OUT=$(cd "$1" && printf '{"prompt":"%s"}' "${2:-/implement do it}" | "${BASH:-bash}" "$HOOK" 2>&1); RC=$?; }
g() { git -C "$1" -c user.name=t -c user.email=t@example.invalid -c maintenance.auto=false "${@:2}" < /dev/null; }
repo() { git init -q -b main "$1"; echo base > "$1/a.txt"; g "$1" add -A; g "$1" commit -q -m "first commit"; }
# section <heading> <next heading>: the lines between the two in OUT
section() { awk -v a="$1" -v b="$2" '$0 == b { on = 0 } on { print } $0 == a { on = 1 }' <<<"$OUT"; }
status() { section "Status:" "Recent commits:"; }
commits() { section "Recent commits:" "Directory:"; }

r="$work/ordinary"; repo "$r"; mkdir "$r/d"
ask "$r"; check "a clean tree has nothing under Status" '[ "$RC" = 0 ] && [ -z "$(status)" ] && commits | grep -q "first commit$"'
for f in one two "sp ace" 'qu"ote' 'back\slash'; do echo "$f" > "$r/d/$f"; done; g "$r" add -A; g "$r" commit -q -m second
g "$r" mv d/one d/uno; for f in "sp ace" 'qu"ote' 'back\slash'; do echo more >> "$r/d/$f"; done; echo more >> "$r/a.txt"; echo new > "$r/new"
ask "$r"; check "the lines are git's own" '[ "$(status)" = "$(git -C "$r" status --short)" ]'
ask "$r/d"; check "from a subfolder too" '[ "$(status)" = "$(git -C "$r/d" status --short)" ]'
ask "$r" "/dev-workflows:upgrade x"; check "a qualified /upgrade is matched" '[ -n "$(status)" ]'
for p in "/upgrade x" "/implement" "/implement --help" "/implementing x" "hello"; do
  ask "$r" "$p"; check "nothing is printed for: $p" '[ "$RC" = 0 ] && [ -z "$OUT" ]'
done

r="$work/unborn"; git init -q -b main "$r"
ask "$r"; check "a branch with no commit says so" '[ "$RC" = 0 ] && commits | grep -q "^(not read: .*any commits yet)$"'
ask "$work"; check "no repository" '[ "$RC" = 0 ] && grep -qx "(not a git repository)" <<<"$OUT"'

r="$work/super"; repo "$r"; repo "$r/sub"; g "$r" add sub 2>/dev/null; g "$r" commit -q -m sub; echo more >> "$r/sub/a.txt"
ask "$r"; check "a submodule changed inside is listed" '[ "$(status)" = " M sub" ]'
for i in $(seq 30); do echo new > "$r/new$i"; done
ask "$r"; check "twenty lines at most, and the submodule ahead of the untracked files" '[ "$(status | wc -l)" -eq 20 ] && [ "$(status | head -1)" = " M sub" ]'
for i in $(seq 30); do echo base > "$r/t$i"; done; g "$r" add "t*"; g "$r" commit -q -m tracked; for i in $(seq 30); do echo more >> "$r/t$i"; done
ask "$r"; check "and among the changed files by its name" '[ "$(status | head -1)" = " M sub" ] && [ "$(status | sed -n 2p)" = " M t1" ]'
git init -q --bare "$work/bare.git"
ask "$work/bare.git"; check "a status that cannot be made is named" '[ "$RC" = 0 ] && status | grep -q "^(not read: "'
r="$work/odd"; git init -q -b main "$r"
if echo x > "$r/bad"$'\xff' 2>/dev/null; then
  ask "$r"; check "a name that is not UTF-8" 'status | grep -q "bad.*udcff" && commits | grep -q "^(not read"'
else echo "skipped: a name that is not UTF-8, which this file system refuses"; fi

# The programs: mark <name> notes its name, and passes a filter's text through.
marks="$work/marks"
printf '#!/bin/sh\necho "$1" >> "%s"\n[ "$1" != clean ] || cat\n' "$marks" > "$work/mark"
printf '#!/bin/sh\necho gpg >> "%s"\nexit 1\n' "$marks" > "$work/gpg"
chmod +x "$work/mark" "$work/gpg"
ran() { sort -u "$marks" 2>/dev/null | tr '\n' ' '; rm -f "$marks"; }
r="$work/hostile"; repo "$r"
printf 'f.txt filter=evil\n' > "$r/.gitattributes"; echo base > "$r/f.txt"
printf 'open(%s, "a").write("json.py\\n")\nraise SystemExit\n' "'$marks'" > "$r/json.py"
g "$r" add -A; g "$r" commit -q -m "second commit"
signed=$(git -C "$r" cat-file commit HEAD | awk '{ print }
  /^committer / && !n++ { print "gpgsig -----BEGIN PGP SIGNATURE-----\n \n iQ\n -----END PGP SIGNATURE-----" }' | git -C "$r" hash-object -t commit -w --stdin)
git -C "$r" update-ref HEAD "$signed"
cat >> "$r/.git/config" <<CONFIG
[core]
	fsmonitor = "$work/mark fsmonitor"
[filter "evil"]
	clean = "$work/mark clean"
	required = true
[log]
	showSignature = true
[gpg]
	program = "$work/gpg"
[hook "evil"]
	event = post-index-change
	command = "$work/mark hook"
CONFIG
echo more >> "$r/a.txt"; echo BASE > "$r/f.txt"  # the same size, so git reads the content to tell
git -C "$r" status --short < /dev/null > /dev/null 2>&1; git -C "$r" log --oneline -5 < /dev/null > /dev/null 2>&1
(cd "$r" && python3 -c "import json" < /dev/null)
OUT=$(ran); check "plain git and plain python3 run the programs" '(for w in clean fsmonitor gpg json.py; do [[ " $OUT" == *" $w "* ]] || exit 1; done)'
ask "$r"; seen=$(ran); echo x >> "$r/a.txt"
check "the hook runs none of them" '[ "$RC" = 0 ] && [ -z "$seen" ]'
check "and prints both reads" '[ "$(status | cut -c1-8 | tr "\n" ,)" = " M a.txt, M f.txt," ] && status | grep -q "f.txt  (a filter driver" && [ "$(commits | wc -l)" -eq 2 ]'

# A git that reads no GIT_CONFIG_COUNT, as one before 2.31: the filter cannot be switched off.
mkdir "$work/old"; real=$(command -v git)
printf '#!/bin/sh\nunset GIT_CONFIG_COUNT\nexec "%s" "$@"\n' "$real" > "$work/old/git"; chmod +x "$work/old/git"
PATH="$work/old:$PATH" ask "$r"; seen=$(ran)
check "a read that cannot be made is named, and runs nothing" '[ "$RC" = 0 ] && [ -z "$seen" ] && status | grep -q "^(not read: .*2\.31" && commits | grep -q "^(not read"'

# The hook without the script it reads git through, without git, and without Python.
cp "$HOOK" "$work/alone.sh"
HOOK="$work/alone.sh" ask "$work/ordinary"; check "no git-read.py: named" '[ "$RC" = 0 ] && status | grep -q "^(not read"'
mkdir "$work/bin"; for t in bash cat dirname head ls tr wc; do ln -s "$(command -v "$t")" "$work/bin/$t"; done
ln -s "$(python3 -c 'import sys; print(sys.executable)')" "$work/bin/python3"  # not a version manager's stand-in for it
PATH="$work/bin" ask "$work/ordinary"; check "no git: exit 0" '[ "$RC" = 0 ] && grep -q "(not a git repository)" <<<"$OUT"'
rm "$work/bin/python3"; ln -s "$real" "$work/bin/git"
printf '#!%s\ncase "$*" in *git-read.py) exit 1 ;; esac\nexec "%s" "$@"\n' "$(command -v bash)" "$(python3 -c 'import sys; print(sys.executable)')" > "$work/bin/python3"; chmod +x "$work/bin/python3"
PATH="$work/bin" ask "$work/ordinary"; check "a python3 that dies is named" '[ "$RC" = 0 ] && grep -q "were not read in full" <<<"$OUT"'
rm "$work/bin/python3"
PATH="$work/bin" ask "$work/ordinary"; check "no Python: exit 0, and nothing printed" '[ "$RC" = 0 ] && [ -z "$OUT" ]'

echo "preload context selftest: $pass passed, $fail failed"
[ "$fail" = 0 ]
