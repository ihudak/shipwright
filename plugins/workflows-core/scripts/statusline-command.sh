#!/usr/bin/env bash
# Claude Code status line — multi-line, truecolor RGB gradient
# Identity line (drawn first): edition and version, machine, container, account
# Below it, four lines:
# Line 1: session-name  version  agent  cwd  project_dir  added_dirs
# Line 2: repo/dir  git-branch  context-bar  emoji%  tokens  cost  velocity  model
# Line 3: effort  thinking  duration  context sizes  where auto-compaction comes
# Line 4: 5h rate-limit bar  weekly rate-limit bar  gateway spend-limit bar
#         plus, opt-in (WORKFLOWS_STATUSLINE_PLAN_USAGE=1), the plan usage the
#         status-line input does not carry: a monthly usage budget and per-model
#         windows, read from the account's usage endpoint (see "plan usage" below)
# Where a Watchbill server is connected, each draw also keeps a snapshot for its reporter and
# starts it where it may be missing (see "Watchbill" at the end).

# Every number below is written with a decimal point: jq prints it so, and the cost snapshot is
# JSON. Under a locale with a decimal comma (de_DE, fr_FR) bash's printf refuses 12.8765 and
# prints 12,0000, which is no JSON either, so the script and all it starts run under C. Names are passed on as bytes.
# Both variables: bash 5.3 still prints a comma where LC_NUMERIC asks for one beside LC_ALL=C.
# The caller's two are kept for the Watchbill reporter, which is started with them (at the end).
_lc_all=${LC_ALL-} _lc_numeric=${LC_NUMERIC-}
export LC_ALL=C LC_NUMERIC=C

input=$(cat)

# ── helpers ─────────────────────────────────────────────────────────────────
rgb()   { printf '\033[38;2;%s;%s;%sm' "$1" "$2" "$3"; }
bold()  { printf '\033[1m'; }
reset() { printf '\033[0m'; }
dim()   { printf '\033[2m'; }
PIPE="$(dim)$(rgb 80 80 80)|$(reset)"

# Without jq the four lines below the identity line read nothing and drop out. A silent
# stand-in makes each of their jq calls fail quietly instead of printing
# "jq: command not found" to stderr on every render. Tests for jq use type -P, which
# finds only a file on the PATH, never this function.
type -P jq >/dev/null 2>&1 || jq() { return 127; }

# _dsp_clean <name> <value>: sets the variable <name> to <value> without its C0
# controls, DEL and UTF-8 C1 controls (bytes C2 80 to C2 9F), so no value drawn on
# a line can carry a byte a terminal acts on: an input value whose text holds ESC
# `]0;x` BEL would otherwise retitle the terminal. Backslashes are kept, since the
# output is printed with `printf '%s'` and no value is read for escapes. Pure bash,
# no fork, the same in any caller locale. A value used as a path (the working folder,
# the project folder, the transcript) is kept as it came and cleaned where drawn.
_dsp_clean() {
  local LC_ALL=C v="$2" w
  v="${v//[[:cntrl:]]/}"
  # one pass can join a C2 to the 80..9F byte after what it took out (C2 C2 85 85): repeat until none
  while w="${v//$'\xc2'[$'\x80'-$'\x9f']/}"; [ "$w" != "$v" ]; do v="$w"; done
  printf -v "$1" '%s' "$v"
}

# _id_clean <name> <value>: sets the variable <name> to <value> without its C0
# controls, DEL, backslashes and UTF-8 C1 controls (bytes C2 80 to C2 9F, which a
# terminal reads as CSI and its kin); other UTF-8 (é, ©, emoji) is kept. Pure bash,
# no fork, and the same in any caller locale: the patterns match bytes under C.
_id_clean() {
  local LC_ALL=C v="$2" w
  v="${v//[[:cntrl:]\\]/}"
  # one pass can join a C2 to the 80..9F byte after what it took out (C2 C2 85 85): repeat until none
  while w="${v//$'\xc2'[$'\x80'-$'\x9f']/}"; [ "$w" != "$v" ]; do v="$w"; done
  printf -v "$1" '%s' "$v"
}

# ── JSON fields ──────────────────────────────────────────────────────────────
# One jq process reads every field: a process per field cost about 3 ms each. Each
# expression is the one it has always been, run under its own `try`, so a field that
# fails (a string where an object was expected) is empty and no other field notices.
# A value is printed as `jq -r` prints it (a string as it is, a number or boolean as its
# text), loses its trailing line feeds as a command substitution took them, and loses
# U+001F, the separator the fields are joined on, so no value can shift the fields. Every
# field ends in the separator, so the last one's trailing line feeds are kept by
# nothing the substitution strips. The write is silent, since a jq that stops reading early,
# or the stand-in, which reads nothing, breaks the pipe. With no jq, or on input that is no JSON, the output
# is empty and every field is empty. The fields are split by parameter expansion: a
# here-string writes a temporary file on bash before 5.1.
_json_fields=$(printf '%s' "$input" 2>/dev/null | jq -r '
  def f(e): ([try (e) catch empty] | first // "")
    | (if type == "string" then . else tostring end)
    | gsub("\u001f"; "") | sub("\n+\\z"; "");
  [ f(.workspace.current_dir // .cwd // ""),
    f(.workspace.project_dir // ""),
    f((.workspace.added_dirs // []) | join(" 📂 ")),
    f(.workspace.git_worktree // ""),
    f(.model.display_name // ""),
    f(.model.id // ""),
    f(.context_window.used_percentage // ""),
    f(.context_window.remaining_percentage // ""),
    f(.context_window.total_input_tokens // ""),
    f(.context_window.total_output_tokens // ""),
    f(.context_window.context_window_size // ""),
    f(.session_id // ""),
    f(if (.session_name | type) == "string" and (.session_name | length) > 0 then .session_name else "" end),
    f(.version // ""),
    f(.transcript_path // ""),
    f(.effort.level // ""),
    f(.thinking.enabled // ""),
    f(.agent.name // ""),
    f(.rate_limits.five_hour.used_percentage  // ""),
    f(.rate_limits.five_hour.resets_at        // ""),
    f(.rate_limits.seven_day.used_percentage  // ""),
    f(.rate_limits.seven_day.resets_at        // ""),
    # Claude apps gateway spend limit: the percentage arrives with every response,
    # the dollar figures and period separately and later, so each is optional
    f(.rate_limits.spend_limit.used_percentage // ""),
    f(.rate_limits.spend_limit.resets_at       // ""),
    f(.rate_limits.spend_limit | if .used_usd != null and .limit_usd != null then "$\(.used_usd * 100 | round / 100) / $\(.limit_usd * 100 | round / 100)" else "" end),
    f(.rate_limits.spend_limit.period          // ""),
    f(.cost.total_lines_added   // ""),
    f(.cost.total_lines_removed // ""),
    f(.cost.total_duration_ms   // ""),
    f(.cost.total_cost_usd // .cost.session_cost_usd // .session.cost_usd // .costUSD // empty)
  ] | map(. + "\u001f") | join("")')
_us=$'\037'
for _jf in cwd project_dir added_dirs git_branch model model_id used_pct remaining_pct total_in_tok \
           total_out_tok ctx_win_size session_id session_name version transcript effort \
           thinking agent_name five_pct five_reset week_pct week_reset spend_pct \
           spend_reset spend_usd spend_period lines_added lines_removed duration_ms cost_direct; do
  printf -v "$_jf" '%s' "${_json_fields%%"$_us"*}"
  _json_fields="${_json_fields#*"$_us"}"
  case "$_jf" in
    cwd|project_dir|transcript) ;;
    *) _dsp_clean "$_jf" "${!_jf}" ;;
  esac
done
unset _json_fields _us _jf

_id_rec="$HOME/.claude/dev-workflows/statusline-identity"

# ── self-refresh after a plugin update the session did not restart for ─────────
# The refresh hook runs only at session start, and no hook fires on /reload-plugins or
# `claude plugin update`. So where Claude Code's plugin registry is newer than the identity record
# — a plugin was installed or updated since the hook last ran; a builtin test, no fork — the
# registry's install path for this plugin is resolved, and where it is not the plugin root the
# record names, that install's own refresh hook is run, which brings this script and the record up
# to it. The key is resolved against the registry's own keys: the workflows-core@ key one of whose
# entries is the recorded root, else the only workflows-core@ key; within it, the entry for this
# project, else the user-scoped one. Anything else, a registry that does not parse, or no jq, and
# nothing runs. The hook replaces this script by rename, so the run in progress reads on unharmed.
# This stands before git and the transcript, so that a render stopped in a slow read has brought
# the next script by then.
_sr_reg="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/plugins/installed_plugins.json"
if [ -f "$_sr_reg" ] && [ -f "$_id_rec" ] && [ "$_sr_reg" -nt "$_id_rec" ] && type -P jq >/dev/null 2>&1; then
  _sr_root=""
  while IFS='=' read -r _id_k _id_v || [ -n "$_id_k" ]; do
    [ "$_id_k" = plugin_root ] && _id_clean _sr_root "$_id_v"
  done 2>/dev/null < "$_id_rec"
  _sr_new=$(jq -r --arg root "$_sr_root" --arg proj "$project_dir" '
    [(.plugins // {}) | to_entries[] | select((.key | startswith("workflows-core@")) and (.value | type) == "array")] as $k
    | ([$k[] | select(any(.value[]; type == "object" and .installPath == $root))]) as $m
    | (if ($m | length) == 1 then $m[0] elif ($k | length) == 1 then $k[0] else null end) as $e
    | if $e == null then empty else
        ([$e.value[] | select(type == "object" and $proj != "" and .projectPath == $proj)]
         + [$e.value[] | select(type == "object" and .scope == "user")])[0].installPath // empty
        | strings
      end' "$_sr_reg" 2>/dev/null)
  _sr_new="${_sr_new%%$'\n'*}"
  case "$_sr_new" in
    *[!A-Za-z0-9\ ._+@/-]*) ;;
    /*)
      if [ "$_sr_new" != "$_sr_root" ] && [ -f "$_sr_new/hooks/statusline-refresh.sh" ]; then
        CLAUDE_PLUGIN_ROOT="$_sr_new" bash "$_sr_new/hooks/statusline-refresh.sh" "$_sr_reg" </dev/null >/dev/null 2>&1
      fi ;;
  esac
fi

# ── repo name ────────────────────────────────────────────────────────────────
repo_name=""
if [ -n "$project_dir" ] && [ "$project_dir" != "null" ]; then
  repo_name=$(basename "$project_dir")
elif [ -n "$cwd" ] && [ "$cwd" != "null" ]; then
  repo_name=$(basename "$cwd")
fi
_dsp_clean repo_name "$repo_name"

# ── git, read without running what the repository's config names ──────────────
# The working folder is any folder the session opened, and its .git/config may not be
# the operator's: an unpacked archive or a shared folder can carry one. So no git call
# here runs a program that config names:
# - core.fsmonitor, which a refresh of the index runs, is switched off;
# - the diff writes no index: git diff writes a refreshed one where a file was touched and not
#   changed, whatever GIT_OPTIONAL_LOCKS says, unless diff.autoRefreshIndex is false. This folder
#   is only shown, and a written index runs the post-index-change hooks;
# - the hooks are off as well: core.hooksPath for the hooks folder, and hook.<name>.enabled=false
#   for each hook the config itself defines (hook.<name>.command), which core.hooksPath leaves on;
# - every call runs with GIT_ALLOW_PROTOCOL=none, which allows no transport whatever the
#   config says (git 2.6.1 and later), and GIT_NO_LAZY_FETCH=1 (git 2.45.0, and the April
#   2024 maintenance releases back to 2.39.4): a partial clone's diff fetches the blobs it
#   lacks from a promisor remote, through a transport the config names, so an ext:: remote
#   would run its command; with no transport allowed, such a diff fails and draws nothing;
# - the diff takes no external diff and no textconv, and leaves submodules out, since a
#   submodule's diff runs a git of its own under the submodule's config;
# - a worktree read runs a filter driver's clean command whatever fsmonitor says, so every
#   filter driver's clean, process and required key the config names, in any scope, is set to
#   nothing, required to false, for the diff. That includes the operator's own drivers:
#   git-lfs, which `git lfs install` puts in global config, runs commands the repository's own
#   config names (its lfs.extension.*), so a driver the operator trusts is no safer to run here
#   than one the repository names.
# The filter and hook keys are listed under LC_ALL=C: git matches the pattern in the caller's
# locale, and under a UTF-8 one a name holding a byte that is not UTF-8 matches no `.` and would
# go unlisted. Two of the caller's variables are dropped: GIT_CONFIG, which moves `git config`
# alone to another file, so the keys listed are those the diff reads; and GIT_CONFIG_PARAMETERS,
# the settings of a `git -c` this runs under, which would win over the overrides. The overrides
# go through GIT_CONFIG_COUNT, which carries a key whole where -c cannot (a name holding `=`),
# numbered after any entries the caller already set. A git before 2.31 reads no GIT_CONFIG_COUNT,
# so where a filter is overridden the run sets a random value beside the overrides, asks git for
# it, and makes no diff unless git answers with it: an answer for a driver's own key would not do,
# since the config can give any key any value.
# A git that old takes no hook from the config.
# Where the keys cannot be read, no diff is made either, and no diff draws no velocity.
# git-read.py is the family's inert read in full; this script carries what its own calls need,
# since starting Python on every render costs too much.
unset GIT_CONFIG GIT_CONFIG_PARAMETERS
_git_ro=( -c core.fsmonitor=false -c core.hooksPath=/dev/null )

# ── git branch (live) ─────────────────────────────────────────────────────────
branch=""
if [ -n "$cwd" ] && [ "$cwd" != "null" ]; then
  branch=$(GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none GIT_OPTIONAL_LOCKS=0 git -C "$cwd" "${_git_ro[@]}" branch --show-current 2>/dev/null)
  if [ -z "$branch" ]; then
    branch=$(GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none GIT_OPTIONAL_LOCKS=0 git -C "$cwd" "${_git_ro[@]}" rev-parse --short HEAD 2>/dev/null)
  fi
fi
[ -z "$branch" ] && branch="$git_branch"
_dsp_clean branch "$branch"

# ── git diff stats (code velocity) ───────────────────────────────────────────
git_added=0
git_removed=0
if [ -n "$cwd" ] && [ "$cwd" != "null" ]; then
  _git_env=() _git_ok=1 _git_check=""
  _git_n=${GIT_CONFIG_COUNT:-0}
  case $_git_n in ''|*[!0-9]*) _git_n=0 ;; esac
  _git_n=$((10#$_git_n))  # a leading zero would read as octal
  # each filter driver's clean, process and required key and each hook's command key, one a line
  # (no key holds a line feed); git config exits 1 where none is set
  _git_keys=$(LC_ALL=C GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none GIT_OPTIONAL_LOCKS=0 git -C "$cwd" "${_git_ro[@]}" \
                config --name-only --get-regexp '^(filter\..*\.(clean|process|required)|hook\..*\.command)$' 2>/dev/null)
  case $? in 0|1) ;; *) _git_ok=0 ;; esac
  # split by the shell's own word splitting: taking the first line off the rest, key by key, takes
  # seconds over a thousand keys, and a here-document is a temporary file on bash before 5.1
  set -f; IFS=$'\n'  # -f: a driver can be named *
  for _git_k in $_git_keys; do
    case "$_git_k" in
      filter.*.required) _git_v=false ;;
      filter.*) _git_v=""; _git_check="$RANDOM$RANDOM$$" ;;
      hook.*.command) _git_k=${_git_k%command}enabled; _git_v=false ;;
      *) _git_ok=0; break ;;
    esac
    _git_env+=( "GIT_CONFIG_KEY_${_git_n}=${_git_k}" "GIT_CONFIG_VALUE_${_git_n}=${_git_v}" )
    _git_n=$((_git_n + 1))
  done
  set +f; IFS=$' \t\n'
  # a git before 2.31 reads no GIT_CONFIG_COUNT, so it does not know the random value
  if [ "$_git_ok" = 1 ] && [ -n "$_git_check" ]; then
    _git_env+=( "GIT_CONFIG_KEY_${_git_n}=statusline.probe" "GIT_CONFIG_VALUE_${_git_n}=${_git_check}" )
    _git_n=$((_git_n + 1))
    _git_got=$(env "GIT_CONFIG_COUNT=${_git_n}" "${_git_env[@]}" GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none \
                 GIT_OPTIONAL_LOCKS=0 git -C "$cwd" "${_git_ro[@]}" config --get statusline.probe 2>/dev/null)
    [ "$_git_got" = "$_git_check" ] || _git_ok=0
  fi
  diff_stat=""
  [ "$_git_ok" = 1 ] && diff_stat=$(env "GIT_CONFIG_COUNT=${_git_n}" "${_git_env[@]}" GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL=none GIT_OPTIONAL_LOCKS=0 \
    git -C "$cwd" "${_git_ro[@]}" -c diff.autoRefreshIndex=false diff --no-ext-diff --no-textconv --ignore-submodules=all --shortstat HEAD 2>/dev/null)
  unset _git_env _git_n _git_ok _git_k _git_v _git_keys _git_check _git_got
  if [ -n "$diff_stat" ]; then
    ins=$(echo "$diff_stat" | grep -oE '[0-9]+ insertion' | grep -oE '[0-9]+')
    del=$(echo "$diff_stat" | grep -oE '[0-9]+ deletion'  | grep -oE '[0-9]+')
    [ -n "$ins" ] && git_added=$ins
    [ -n "$del" ] && git_removed=$del
  fi
fi

# ── session cost, lines changed and start ─────────────────────────────────────
# The status line runs again and again while Claude works, and a transcript grows to hundreds of
# megabytes: one jq over 300 MB takes ten seconds, so a render that reads it whole keeps a core
# busy without end. No render does. What Claude Code hands over on stdin is taken from there, and
# a field missing there leaves its segment out; the one thing read from the transcript, the
# session's start, is looked for in its first 256 KB (in 48 transcripts it stood in the first 5).
# Where it is not there, the length of the session Claude Code hands over stands in.
session_cost=""
session_start_ts=""

if [ -n "$cost_direct" ] && [ "$cost_direct" != "null" ]; then
  session_cost=$(printf "%.4f" "$cost_direct")
fi

# ── plugin-family cost snapshot (the status-line cross-check) ─────────────────
# Persist the authoritative session cost (.cost.total_cost_usd) so the
# family's terminal cost phase can cross-check its transcript-computed
# estimate. Overwrites a single-object snapshot each render (bounded size).
# Fully silent — never alters the rendered status line, never fails the render.
if [ -n "$session_cost" ] && [ -n "$session_id" ] && [ "$session_id" != "null" ]; then
  _dw_snap_dir="$HOME/.claude/dev-workflows/cost-snapshots"
  if mkdir -p "$_dw_snap_dir" 2>/dev/null; then
    printf '{"ts":"%s","cost_usd":%s}\n' \
      "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$session_cost" \
      > "$_dw_snap_dir/${session_id}.json" 2>/dev/null
  fi
fi

# a count is drawn as digits only: jq passes a string through as it came
case $lines_added in *[!0-9]*) lines_added="" ;; esac
case $lines_removed in *[!0-9]*) lines_removed="" ;; esac
case $duration_ms in *[!0-9]*) duration_ms="" ;; esac

# session start: first timestamp in transcript, the value of `"timestamp":"…"`
# (cut takes the fourth `"`-field; a pattern over the quoted pair would match
# the `":"` between key and value first). GNU date parses it with `-d`; BSD date
# (macOS) has no `-d`, so parse the seconds part with `-j -f`, in UTC, which the
# trailing Z says it is
if [ -n "$transcript" ] && [ "$transcript" != "null" ] && [ -f "$transcript" ]; then
  first_ts=$(head -c 262144 "$transcript" 2>/dev/null | grep -oE '"timestamp":"[0-9T:Z.+-]+"' 2>/dev/null | head -n 1 | cut -d'"' -f4)
  if [ -n "$first_ts" ]; then
    session_start_ts=$(date -d "$first_ts" "+%s" 2>/dev/null) \
      || session_start_ts=$(TZ=UTC date -j -f '%Y-%m-%dT%H:%M:%S' "${first_ts%%[.Z]*}" "+%s" 2>/dev/null)
  fi
fi

# ── session duration ─────────────────────────────────────────────────────────
session_duration=""
if [ -n "$session_start_ts" ] || [ -n "$duration_ms" ]; then
  if [ -n "$session_start_ts" ]; then elapsed=$(( $(date +%s) - session_start_ts ))
  else elapsed=$(( 10#$duration_ms / 1000 ))
  fi
  if [ "$elapsed" -gt 0 ]; then
    dur_h=$(( elapsed / 3600 ))
    dur_m=$(( (elapsed % 3600) / 60 ))
    dur_s=$(( elapsed % 60 ))
    if [ "$dur_h" -gt 0 ]; then
      session_duration="${dur_h}h${dur_m}m"
    else
      session_duration="${dur_m}m${dur_s}s"
    fi
  fi
fi

# ── gradient context bar (20 blocks, 24-bit RGB) ─────────────────────────────
# green(0,200,80) → yellow(220,200,0) → red(220,40,20)  empty=dark-gray(60,60,60)
context_bar=""
if [ -n "$used_pct" ] && [ "$used_pct" != "null" ]; then
  filled=$(echo "$used_pct" | awk '{v=int($1/5+0.5); if(v<0)v=0; if(v>20)v=20; print v}')
  for i in $(seq 1 20); do
    if [ "$i" -le "$filled" ]; then
      pos=$(echo "$i $filled" | awk '{p=($1-1)/19; if(p<0)p=0; if(p>1)p=1; print p}')
      r=$(echo "$pos" | awk '{
        if($1<=0.5){ r=int(0   + (220-0)   *($1*2)); }
        else       { r=int(220 + (220-220)  *(($1-0.5)*2)); }
        if(r<0)r=0; if(r>255)r=255; print r}')
      g=$(echo "$pos" | awk '{
        if($1<=0.5){ g=int(200 + (200-200) *($1*2)); }
        else       { g=int(200 + (40-200)  *(($1-0.5)*2)); }
        if(g<0)g=0; if(g>255)g=255; print g}')
      b=$(echo "$pos" | awk '{
        if($1<=0.5){ b=int(80  + (0-80)   *($1*2)); }
        else       { b=int(0   + (20-0)   *(($1-0.5)*2)); }
        if(b<0)b=0; if(b>255)b=255; print b}')
      context_bar="${context_bar}$(rgb $r $g $b)█$(reset)"
    else
      context_bar="${context_bar}$(dim)$(rgb 80 80 80)░$(reset)"
    fi
  done
fi

# ── dynamic emoji + colored percentage ───────────────────────────────────────
ctx_emoji=""
ctx_pct_colored=""
if [ -n "$used_pct" ] && [ "$used_pct" != "null" ]; then
  pct_int=$(printf '%.0f' "$used_pct")
  if   [ "$pct_int" -lt 20 ]; then
    ctx_emoji="🟢"
    ctx_pct_colored="$(rgb 0 200 80)${pct_int}%$(reset)"
  elif [ "$pct_int" -lt 70 ]; then
    ctx_emoji="⚡"
    ctx_pct_colored="$(rgb 220 200 0)${pct_int}%$(reset)"
  elif [ "$pct_int" -lt 90 ]; then
    ctx_emoji="🔥"
    ctx_pct_colored="$(rgb 220 120 0)${pct_int}%$(reset)"
  else
    ctx_emoji="🚨"
    ctx_pct_colored="$(rgb 220 40 20)${pct_int}%$(reset)"
  fi
fi

# ── token formatter (k/M suffix) ─────────────────────────────────────────────
fmt_tok() {
  echo "$1" | awk '{
    if ($1 >= 1000000) printf "%.1fM", $1/1000000
    else if ($1 >= 1000) printf "%.1fk", $1/1000
    else printf "%d", $1
  }'
}

# ── where auto-compaction comes ──────────────────────────────────────────────
# Claude Code hands over no figure for it, but the tokens in the context and, since 2.1.336, what
# percentage of the auto-compact window they are. So the window in force is measured from those two,
# as the span the percentage leaves open, one point either way since nothing says how it is rounded,
# and never taken from a setting alone. A size that lies in the span is drawn: the one set, else the
# 400k a model with a 1M window has by default, else the model's whole window; where none does, what
# the two figures give. A `~` stands before it while the span is wide, under 20 percent and at 100, or
# where no known size lies in it. A size that is set and lies outside the span is named behind a `⚠`:
# something else is in force.
# _cmp_size <name> <value>: sets <name> to a size in tokens, from 200000, 200k or 1M; else to ""
_cmp_size() {
  local v="$2" n=1
  case $v in *[kK]) n=1000; v="${v%?}" ;; *[mM]) n=1000000; v="${v%?}" ;; esac
  case $v in ''|*[!0-9]*|??????????*) v="" ;; *) v=$(( 10#$v * n )); [ "$v" -gt 0 ] || v="" ;; esac
  printf -v "$1" '%s' "$v"
}
compact_at="" compact_set="" compact_off=""
_cmp_ver=0
if [[ $version =~ ^([0-9]{1,6})\.([0-9]{1,6})\.([0-9]{1,6}) ]]; then
  _cmp_ver=$(( (10#${BASH_REMATCH[1]} * 1000000 + 10#${BASH_REMATCH[2]}) * 1000000 + 10#${BASH_REMATCH[3]} ))
fi
case $total_in_tok in ''|*[!0-9]*|0|??????????*) ;; *)
  if [ "$_cmp_ver" -ge 2000001000336 ] && [[ $used_pct =~ ^[0-9]{1,4}(\.[0-9]+)?$ ]]; then
    _cmp_size _cmp_want "${CLAUDE_CODE_AUTO_COMPACT_WINDOW:-}"
    for _cmp_f in "${DISABLE_AUTO_COMPACT:-}" "${DISABLE_COMPACT:-}"; do
      case $_cmp_f in 1|[Tt][Rr][Uu][Ee]|[Yy][Ee][Ss]|[Oo][Nn]) compact_off=1 ;; esac
    done
    # the settings files, the one that wins first. The first that names a size, or `auto`, decides
    # the size, and the first that says whether auto-compaction is on decides that
    _cmp_done=$_cmp_want _cmp_on=""
    for _cmp_f in "/Library/Application Support/ClaudeCode/managed-settings.json" /etc/claude-code/managed-settings.json \
                  "${project_dir:-$cwd}/.claude/settings.local.json" "${project_dir:-$cwd}/.claude/settings.json" \
                  "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/settings.json"; do
      [ -f "$_cmp_f" ] || continue
      _cmp_got=$(jq -r --arg id "$model_id" '
        # a model by its plain name, without a provider in front or a version, date or [1m] behind. A short key such as
        # `opus` means one model of several and does not say which, so its size is compared with nothing, as `auto` is
        def name: sub("^.*claude-"; "claude-") | sub("[@\\[].*$"; "") | sub("-v[0-9]+(:[0-9]+)?$"; "") | sub("-[0-9]{8}$"; "");
        def size: if type == "number" and . >= 100000 then floor elif . == "auto" then . else empty end;
        ([(try (.modelSettings | to_entries[] | select((.key | name) == ($id | name)) | .value.autoCompactWindow | size) catch empty),
          (try (.modelSettings | to_entries[] | .key as $k | select(($k | contains("-") | not) and ($id | contains("-" + $k + "-")))
                | .value.autoCompactWindow | size | "auto") catch empty),
          (.autoCompactWindow | size)] | first // "" | tostring)
        + "|" + (.autoCompactEnabled | tostring)' "$_cmp_f" 2>/dev/null)
      [ -n "$_cmp_on" ] || case ${_cmp_got##*|} in true|false) _cmp_on=${_cmp_got##*|} ;; esac
      if [ -z "$_cmp_done" ] && [ -n "${_cmp_got%%|*}" ]; then
        _cmp_size _cmp_want "${_cmp_got%%|*}"
        _cmp_done=1
      fi
    done
    [ "$_cmp_on" != false ] || compact_off=1
    _cmp_size _cmp_whole "$ctx_win_size"
    if [ -z "$compact_off" ]; then
      _cmp_got=$(awk -v t="$total_in_tok" -v p="$used_pct" -v want="${_cmp_want:-0}" -v whole="${_cmp_whole:-0}" 'BEGIN {
  if (want && want < 100000) want = 100000
  if (want && whole && want > whole) want = whole
  low = p >= 99.5 ? 0 : t * 100 / (p + 1); high = p > 1 ? t * 100 / (p - 1) : 0
  n = split(want " 400000 " whole, size, " "); at = 0; about = p < 20 || p >= 99.5 ? "~" : ""
  for (i = 1; i <= n && !at; i++)
    if (size[i] > 0 && (!whole || size[i] <= whole) && size[i] >= low && (!high || size[i] <= high)) at = size[i]
  if (!at && p > 0) { at = t * 100 / p; about = "~" }
  if (!at) exit
  other = want && (want < low || high && want > high) ? want : ""
  printf "%s%d|%s", about, at, other
}')
      compact_at="${_cmp_got%%|*}" compact_set="${_cmp_got##*|}"
    fi
  fi ;;
esac

# ── rate-limit helpers ────────────────────────────────────────────────────────
rate_bar_segment() {
  local label="$1"
  local pct="$2"
  local reset_epoch="$3"
  local bar="" filled pct_int r g b reset_in

  pct_int=$(printf '%.0f' "$pct")
  filled=$(echo "$pct_int" | awk '{v=int($1/10+0.5); if(v<0)v=0; if(v>10)v=10; print v}')

  for i in $(seq 1 10); do
    if [ "$i" -le "$filled" ]; then
      pos=$(echo "$i" | awk '{p=($1-1)/9; if(p<0)p=0; if(p>1)p=1; print p}')
      r=$(echo "$pos" | awk '{
        if($1<=0.5){ r=int(0+(220-0)*($1*2)); }
        else       { r=220; }
        if(r<0)r=0; if(r>255)r=255; print r}')
      g=$(echo "$pos" | awk '{
        if($1<=0.5){ g=200; }
        else       { g=int(200+(40-200)*(($1-0.5)*2)); }
        if(g<0)g=0; if(g>255)g=255; print g}')
      b=$(echo "$pos" | awk '{
        if($1<=0.5){ b=int(80+(0-80)*($1*2)); }
        else       { b=int(0+(20-0)*(($1-0.5)*2)); }
        if(b<0)b=0; if(b>255)b=255; print b}')
      bar="${bar}$(rgb $r $g $b)█$(reset)"
    else
      bar="${bar}$(dim)$(rgb 80 80 80)░$(reset)"
    fi
  done

  local pct_color
  if   [ "$pct_int" -lt 20 ]; then pct_color="$(rgb 0 200 80)"
  elif [ "$pct_int" -lt 70 ]; then pct_color="$(rgb 220 200 0)"
  elif [ "$pct_int" -lt 90 ]; then pct_color="$(rgb 220 120 0)"
  else                              pct_color="$(rgb 220 40 20)"
  fi

  reset_in=""
  # digits only: bash evaluates a variable's text inside $(( )), and a value such as
  # a[$(cmd)] would run cmd
  case $reset_epoch in *[!0-9]*) reset_epoch="" ;; esac
  if [ -n "$reset_epoch" ] && [ "$reset_epoch" != "null" ]; then
    now=$(date +%s)
    diff=$(( reset_epoch - now ))
    if [ "$diff" -gt 0 ]; then
      h=$(( diff / 3600 ))
      m=$(( (diff % 3600) / 60 ))
      if [ "$h" -ge 24 ]; then
        reset_in=" $(dim)$(rgb 140 140 140)resets $(( h / 24 ))d$(( h % 24 ))h$(reset)"
      else
        reset_in=" $(dim)$(rgb 140 140 140)resets ${h}h${m}m$(reset)"
      fi
    fi
  fi

  # optional detail after the percentage, e.g. "$314.12 / $500 monthly"
  local detail=""
  [ -n "$4" ] && detail=" $(rgb 220 200 0)$4$(reset)"

  printf '%s' "$(dim)$(rgb 140 140 140)${label}$(reset) ${bar} ${pct_color}${pct_int}%$(reset)${detail}${reset_in}"
}

# ══ IDENTITY LINE — edition and version, machine, container, account ═════════
# Every value drawn here is untrusted (a record can be hand-edited, a profile is
# whatever is on disk) and is cleaned first by `_id_clean`, which drops a backslash
# too: a rule kept from when the output went through `printf '%b'`. No network, no
# new git call.
# WORKFLOWS_STATUSLINE_TEST_ROOT (empty by default, for the selftest only) is
# prefixed to the container-detection paths.
# _id_older <a> <b>: 0 when both are dotted numbers and a is older than b
_id_older() {
  local re='^[0-9]+(\.[0-9]+)*$' i x y n IFS=.
  local -a pa pb
  [[ $1 =~ $re ]] && [[ $2 =~ $re ]] || return 1
  # split on the dots; both are digits and dots, so no glob character can expand
  pa=($1); pb=($2)
  n=${#pa[@]}; [ "${#pb[@]}" -gt "$n" ] && n=${#pb[@]}
  for (( i = 0; i < n; i++ )); do
    x=${pa[i]:-0}; y=${pb[i]:-0}
    [ $((10#$x)) -lt $((10#$y)) ] && return 0
    [ $((10#$x)) -gt $((10#$y)) ] && return 1
  done
  return 1
}

# the record the refresh hook writes: read line by line, never sourced
_id_edition="" _id_pv="" _id_pd="" _id_ie="" _id_iv="" _id_id=""
if [ -r "$_id_rec" ]; then
  # stderr is closed before the open, so a file that cannot be opened after the -r test says nothing
  while IFS='=' read -r _id_k _id_v || [ -n "$_id_k" ]; do
    case "$_id_k" in
      edition)           _id_clean _id_edition "$_id_v" ;;
      plugin_version)    _id_clean _id_pv "$_id_v" ;;
      plugin_date)       _id_clean _id_pd "$_id_v" ;;
      installed_edition) _id_clean _id_ie "$_id_v" ;;
      installed_version) _id_clean _id_iv "$_id_v" ;;
      installed_date)    _id_clean _id_id "$_id_v" ;;
    esac
  done 2>/dev/null < "$_id_rec"
fi

_id_edition_seg=""
if [ -n "$_id_edition" ] && [ -n "$_id_ie" ] && [ "$_id_ie" != "$_id_edition" ]; then
  # the installed copy is another edition's: this edition's own version and date, no marker
  _id_edition_seg="⚓ $(rgb 100 180 255)${_id_edition}$(reset)"
  [ -n "$_id_pv" ] && _id_edition_seg="${_id_edition_seg} ${_id_pv}"
  [ -n "$_id_pd" ] && _id_edition_seg="${_id_edition_seg} $(dim)$(rgb 140 140 140)(${_id_pd})$(reset)"
elif [ -n "$_id_edition" ]; then
  _id_edition_seg="⚓ $(rgb 100 180 255)${_id_edition}$(reset)"
  [ -n "$_id_iv" ] && _id_edition_seg="${_id_edition_seg} ${_id_iv}"
  _id_behind=0
  if [ -z "$_id_iv" ] && [ -n "$_id_pv" ]; then
    _id_behind=1
  elif [ "$_id_ie" = "$_id_edition" ] && _id_older "$_id_iv" "$_id_pv"; then
    _id_behind=1
  fi
  if [ "$_id_behind" = 1 ]; then
    _id_edition_seg="${_id_edition_seg} $(rgb 220 200 0)⚠ ${_id_pv} available$(reset)"
  elif [ -n "$_id_id" ]; then
    _id_edition_seg="${_id_edition_seg} $(dim)$(rgb 140 140 140)(${_id_id})$(reset)"
  fi
fi

# WORKFLOWS_STATUSLINE_TEST_ROOT is a selftest seam, empty in use: a prefix for the two container
# markers and /sys/fs/cgroup.
_sl_root="${WORKFLOWS_STATUSLINE_TEST_ROOT:-}"
_id_kind="host"
if [ -n "${AI_CONTAINER_NAME:-}" ] || [ -n "${DEV_CONTAINER_MODE:-}" ]; then _id_kind="ai"
elif [ -e "${_sl_root}/.dockerenv" ] || [ -e "${_sl_root}/run/.containerenv" ]; then _id_kind="other"
fi

# _id_line1 <file>: the first line of a readable file, else nothing
_id_line1() { [ -r "$1" ] && { IFS= read -r _id_l1 2>/dev/null < "$1" || true; printf '%s' "${_id_l1:-}"; }; _id_l1=""; return 0; }

# _id_cpus: "1.5cpu" from cgroup v2 cpu.max, else v1 quota and period; nothing for no limit
_id_cpus() {
  local cg="${_sl_root}/sys/fs/cgroup" q="" p="" l
  if [ -r "$cg/cpu.max" ]; then
    l=$(_id_line1 "$cg/cpu.max"); q="${l%% *}"; p="${l#* }"; [ "$p" = "$l" ] && p=""
  else
    q=$(_id_line1 "$cg/cpu/cpu.cfs_quota_us"); p=$(_id_line1 "$cg/cpu/cpu.cfs_period_us")
  fi
  [[ "$q" =~ ^[0-9]+$ ]] && [[ "$p" =~ ^[0-9]+$ ]] || return 0
  # LC_ALL=C: a locale with a decimal comma would print 1,5cpu
  LC_ALL=C awk -v q="$q" -v p="$p" 'BEGIN { if (q > 0 && p > 0) { s = sprintf("%.1f", q / p); sub(/\.0$/, "", s); printf "%scpu", s } }' 2>/dev/null
}

# _id_mem: "8g" or "512m" from cgroup v2 memory.max, else v1 limit; nothing for no limit
_id_mem() {
  local cg="${_sl_root}/sys/fs/cgroup" m=""
  if [ -r "$cg/memory.max" ]; then m=$(_id_line1 "$cg/memory.max")
  else m=$(_id_line1 "$cg/memory/memory.limit_in_bytes"); fi
  [[ "$m" =~ ^[0-9]+$ ]] || return 0
  LC_ALL=C awk -v m="$m" 'BEGIN {
    if (m <= 0 || m >= 1152921504606846976) exit
    if (m >= 1073741824) { s = sprintf("%.1f", m / 1073741824); sub(/\.0$/, "", s); printf "%sg", s }
    else printf "%dm", m / 1048576 }' 2>/dev/null
}

# _id_platform: "macOS 15.4 arm64", "Ubuntu 24.04 x86_64" — the OS and CPU architecture this
# session runs on: the host's on the host, the container's own in a container. The OS comes
# from the macOS version file or /etc/os-release, read without a fork, else from uname -s; the
# architecture from uname -m, aarch64 drawn as arm64 and amd64 as x86_64. A value of any other
# shape drops out, so does the whole part where neither is known.
_id_platform() {
  local os="" ver="" arch="" k v plist="${_sl_root}/System/Library/CoreServices/SystemVersion.plist"
  local osr="${_sl_root}/etc/os-release" name="" vid="" want=0
  if [ -r "$plist" ]; then
    os="macOS"
    while IFS= read -r v; do
      if [ "$want" = 1 ]; then v="${v#*<string>}"; ver="${v%%</string>*}"; break; fi
      case "$v" in *"<key>ProductVersion</key>"*) want=1 ;; esac
    done 2>/dev/null < "$plist"
  elif [ -r "$osr" ]; then
    while IFS='=' read -r k v || [ -n "$k" ]; do
      v="${v#\"}"; v="${v%\"}"; v="${v#\'}"; v="${v%\'}"
      case "$k" in NAME) name="$v" ;; VERSION_ID) vid="$v" ;; esac
    done 2>/dev/null < "$osr"
    name="${name% GNU/Linux}"; name="${name% Linux}"
    os="$name"; ver="$vid"
  fi
  if [ -z "$os" ]; then
    v=$(uname -s 2>/dev/null)
    case "$v" in Darwin) os="macOS" ;; *) [[ "$v" =~ ^[A-Za-z][A-Za-z0-9_-]*$ ]] && os="$v" ;; esac
  fi
  _id_clean os "$os"; _id_clean ver "$ver"
  [[ "$os" =~ ^[A-Za-z0-9][A-Za-z0-9\ ._/-]{0,31}$ ]] || os=""
  [[ "$ver" =~ ^[0-9A-Za-z][0-9A-Za-z._-]{0,15}$ ]] || ver=""
  [ -n "$os" ] || ver=""
  arch=$(uname -m 2>/dev/null)
  case "$arch" in aarch64|arm64) arch="arm64" ;; amd64|x86_64) arch="x86_64" ;; esac
  [[ "$arch" =~ ^[A-Za-z0-9_]{1,16}$ ]] || arch=""
  v="${os}${ver:+ $ver}"; v="${v}${arch:+${v:+ }$arch}"
  printf '%s' "$v"
}
_id_plat=$(_id_platform)
_id_plat_part=""
[ -n "$_id_plat" ] && _id_plat_part=" $(dim)$(rgb 140 140 140)· ${_id_plat}$(reset)"

# machine: the host falls back from hostname to uname; a container knows only AI_MACHINE_NAME
_id_clean _id_mname "${AI_MACHINE_NAME:-}"; _id_mname="${_id_mname%%.*}"
if [ -z "$_id_mname" ] && [ "$_id_kind" = host ]; then
  _id_mname=$(hostname -s 2>/dev/null); _id_clean _id_mname "${_id_mname%%.*}"
  if [ -z "$_id_mname" ]; then _id_mname=$(uname -n 2>/dev/null); _id_clean _id_mname "${_id_mname%%.*}"; fi
fi
_id_machine_seg=""
# U+FE0F after 🖥 asks for its two-column emoji form: without it a terminal counts the icon one column
# wide while the font draws two, and the space after it disappears under the glyph.
if [ -n "$_id_mname" ]; then
  _id_machine_seg="🖥️ ${_id_mname}"
  [ "$_id_kind" = host ] && _id_machine_seg="${_id_machine_seg} (host)${_id_plat_part}"
fi

# container: name, engine version, mode, then the cgroup limits
_id_container_seg=""
if [ "$_id_kind" != host ]; then
  _id_clean _id_cname "${AI_CONTAINER_NAME:-}"; _id_cname="${_id_cname%-ai-container}"
  [ -z "$_id_cname" ] && _id_cname="container"
  _id_container_seg="📦 ${_id_cname}"
  _id_clean _id_cver "${AI_CONTAINER_VERSION:-}"
  _id_cver_re='^(v?[0-9]+(\.[0-9]+)*)-([0-9]+)-g[0-9a-f]+$'
  if [[ "$_id_cver" =~ $_id_cver_re ]]; then _id_cver="${BASH_REMATCH[1]}+${BASH_REMATCH[3]}"; fi
  [ "$_id_cver" = "unknown" ] && _id_cver=""
  [ -n "$_id_cver" ] && _id_container_seg="${_id_container_seg} ${_id_cver}"
  _id_clean _id_cmode "${DEV_CONTAINER_MODE:-}"
  case "$_id_cmode" in
    "")         ;;
    restricted) _id_container_seg="${_id_container_seg} $(rgb 0 200 80)🔒 restricted$(reset)" ;;
    discovery)  _id_container_seg="${_id_container_seg} $(rgb 220 200 0)🔍 discovery$(reset)" ;;
    open)       _id_container_seg="${_id_container_seg} $(rgb 220 40 20)🌐 open$(reset)" ;;
    *)          _id_container_seg="${_id_container_seg} $(dim)$(rgb 140 140 140)${_id_cmode}$(reset)" ;;
  esac
  _id_cpu=$(_id_cpus); [ -n "$_id_cpu" ] && _id_container_seg="${_id_container_seg} ${_id_cpu}"
  _id_memv=$(_id_mem); [ -n "$_id_memv" ] && _id_container_seg="${_id_container_seg} ${_id_memv}"
  _id_container_seg="${_id_container_seg}${_id_plat_part}"
fi

# account: a route variable overrides the profile, providers first
_id_set() { [ -n "$1" ] && [ "$1" != "0" ] && [ "$1" != "false" ]; }
_id_account_seg=""
_id_route="" _id_name="" _id_plan=""
if   _id_set "${CLAUDE_CODE_USE_BEDROCK:-}"; then _id_route="Bedrock"
elif _id_set "${CLAUDE_CODE_USE_VERTEX:-}";  then _id_route="Vertex"
elif _id_set "${CLAUDE_CODE_USE_FOUNDRY:-}"; then _id_route="Foundry"
elif [ -n "${ANTHROPIC_API_KEY:-}" ] || [ -n "${ANTHROPIC_AUTH_TOKEN:-}" ]; then _id_route="API key"
fi
if [ -n "$_id_route" ]; then
  _id_account_seg="👤 $(rgb 180 140 255)${_id_route}$(reset)"
else
  _id_prof="$HOME/.claude.json"
  [ -n "${CLAUDE_CONFIG_DIR:-}" ] && _id_prof="$CLAUDE_CONFIG_DIR/.claude.json"
  if [ -f "$_id_prof" ] && type -P jq >/dev/null 2>&1; then
    # each field loses its C0 controls and DEL inside jq, so a U+001F or a line feed
    # in a name can neither shift the fields nor cut the line
    _id_acct=$(jq -r '.oauthAccount | if type == "object"
      then [(.displayName // ""), (.planDisplayName // ""), (.organizationType // "")]
        | map(tostring | gsub("[\\x00-\\x1f\\x7f]"; "")) | join("\u001f")
      else empty end' "$_id_prof" 2>/dev/null)
    # split on the separator by parameter expansion: a here-string writes a temporary file
    # on bash before 5.1. The first line only, as a file holding several JSON values prints several.
    _id_us=$'\037' _id_name="" _id_plan="" _id_org=""
    _id_acct="${_id_acct%%$'\n'*}"
    case "$_id_acct" in
      *"$_id_us"*"$_id_us"*)
        _id_name="${_id_acct%%"$_id_us"*}"; _id_acct="${_id_acct#*"$_id_us"}"
        _id_plan="${_id_acct%%"$_id_us"*}"; _id_org="${_id_acct#*"$_id_us"}" ;;
    esac
    if [ -z "$_id_plan" ]; then
      case "$_id_org" in
        claude_pro)        _id_plan="Pro" ;;
        claude_max)        _id_plan="Max" ;;
        claude_team)       _id_plan="Team" ;;
        claude_enterprise) _id_plan="Enterprise" ;;
        *)                 _id_plan="$_id_org" ;;
      esac
    fi
    _id_clean _id_name "$_id_name"; _id_clean _id_plan "$_id_plan"
    if [ -n "$_id_name" ] && [ -n "$_id_plan" ]; then
      _id_account_seg="👤 $(rgb 180 140 255)${_id_name}$(reset) · ${_id_plan}"
    elif [ -n "$_id_name" ]; then
      _id_account_seg="👤 $(rgb 180 140 255)${_id_name}$(reset)"
    elif [ -n "$_id_plan" ]; then
      _id_account_seg="👤 ${_id_plan}"
    fi
  fi
fi

id_line=""
for _id_seg in "$_id_edition_seg" "$_id_machine_seg" "$_id_container_seg" "$_id_account_seg"; do
  [ -z "$_id_seg" ] && continue
  [ -n "$id_line" ] && id_line="${id_line} ${PIPE} "
  id_line="${id_line}${_id_seg}"
done

# ══ LINE 1 — session identity + paths ════════════════════════════════════════
line1=""

# session name / ID — tag emoji + bold yellow
_session_label=""
if [ -n "$session_name" ] && [ "$session_name" != "null" ]; then
  _session_label="$session_name"
elif [ -n "$session_id" ] && [ "$session_id" != "null" ]; then
  if [ "${#session_id}" -le 12 ]; then
    _session_label="$session_id"
  else
    _session_label="${session_id:0:8}"
  fi
fi
if [ -n "$_session_label" ]; then
  line1="${line1}🏷️  $(bold)$(rgb 220 180 0)${_session_label}$(reset)"
fi

# version — dim gray
if [ -n "$version" ] && [ "$version" != "null" ]; then
  [ -n "$line1" ] && line1="${line1} ${PIPE} "
  line1="${line1}$(dim)$(rgb 140 140 140)v${version}$(reset)"
fi

# agent name — robot + orange
if [ -n "$agent_name" ] && [ "$agent_name" != "null" ]; then
  [ -n "$line1" ] && line1="${line1} ${PIPE} "
  line1="${line1}🦾 $(rgb 220 140 0)${agent_name}$(reset)"
fi

# tilde for home-dir substitution (no backslash)
tilde="~"

# cwd — folder emoji + sky blue
if [ -n "$cwd" ] && [ "$cwd" != "null" ]; then
  [ -n "$line1" ] && line1="${line1} ${PIPE} "
  cwd_display="${cwd/#$HOME/$tilde}"
  _dsp_clean cwd_display "$cwd_display"
  line1="${line1}📁 $(rgb 80 180 255)${cwd_display}$(reset)"
fi

# project dir (only if different from cwd)
if [ -n "$project_dir" ] && [ "$project_dir" != "null" ] && [ "$project_dir" != "$cwd" ]; then
  [ -n "$line1" ] && line1="${line1} ${PIPE} "
  project_dir_display="${project_dir/#$HOME/$tilde}"
  _dsp_clean project_dir_display "$project_dir_display"
  line1="${line1}🗂️  $(dim)$(rgb 100 160 220)${project_dir_display}$(reset)"
fi

# added dirs
if [ -n "$added_dirs" ] && [ "$added_dirs" != "null" ] && [ "$added_dirs" != "" ]; then
  [ -n "$line1" ] && line1="${line1} ${PIPE} "
  added_dirs_display="${added_dirs//$HOME/$tilde}"
  line1="${line1}📂 $(dim)$(rgb 100 160 220)${added_dirs_display}$(reset)"
fi

# ══ LINE 2 — repo  branch  context  cost  velocity  model ════════════════════
line2=""

# repo name — bold yellow
if [ -n "$repo_name" ]; then
  line2="${line2}$(bold)$(rgb 220 180 0)${repo_name}$(reset)"
fi

# git branch — leaf + bold cyan
if [ -n "$branch" ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  line2="${line2}🌿 $(bold)$(rgb 0 200 220)(${branch})$(reset)"
fi

# context bar
if [ -n "$context_bar" ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  line2="${line2}${context_bar}"
fi

# dynamic emoji + colored pct
if [ -n "$ctx_emoji" ]; then
  line2="${line2} ${ctx_emoji} ${ctx_pct_colored}"
fi

# session cost — money bag + yellow
if [ -n "$session_cost" ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  line2="${line2}💰 $(rgb 220 200 0)\$${session_cost}$(reset)"
fi

# code velocity (git diff)
if [ "$git_added" -gt 0 ] || [ "$git_removed" -gt 0 ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  line2="${line2}$(rgb 0 200 80)+${git_added}$(reset) $(rgb 220 40 20)-${git_removed}$(reset)"
fi

# lines Claude added and removed in this session; not drawn while both are 0
if [ "${lines_added:-0}" -gt 0 ] || [ "${lines_removed:-0}" -gt 0 ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  la_disp="${lines_added:-0}"
  lr_disp="${lines_removed:-0}"
  line2="${line2}✏️  $(rgb 0 200 80)+${la_disp}$(reset) $(rgb 220 40 20)-${lr_disp}$(reset) $(dim)$(rgb 140 140 140)lines$(reset)"
fi

# model — robot + magenta
if [ -n "$model" ] && [ "$model" != "null" ]; then
  [ -n "$line2" ] && line2="${line2} ${PIPE} "
  line2="${line2}🤖 $(rgb 200 60 220)${model}$(reset)"
fi

# ══ LINE 3 — effort  thinking  duration  token counts ════════════════════════
line3=""

# effort level — colored badge
if [ -n "$effort" ] && [ "$effort" != "null" ]; then
  case "$effort" in
    low)    effort_color="$(rgb 0 200 80)"  ; effort_emoji="🔋" ;;
    medium) effort_color="$(rgb 220 200 0)" ; effort_emoji="⚡" ;;
    high)   effort_color="$(rgb 220 120 0)" ; effort_emoji="🔥" ;;
    xhigh)  effort_color="$(rgb 220 40 20)" ; effort_emoji="🚀" ;;
    max)    effort_color="$(rgb 255 0 80)"  ; effort_emoji="💥" ;;
    *)      effort_color="$(rgb 160 160 160)"; effort_emoji="🔩" ;;
  esac
  line3="${line3}${effort_emoji} $(dim)$(rgb 140 140 140)effort:$(reset)${effort_color}${effort}$(reset)"
fi

# thinking enabled
if [ -n "$thinking" ] && [ "$thinking" != "null" ]; then
  [ -n "$line3" ] && line3="${line3} ${PIPE} "
  if [ "$thinking" = "true" ]; then
    line3="${line3}🧠 $(rgb 160 80 220)thinking:on$(reset)"
  else
    line3="${line3}💭 $(dim)$(rgb 120 120 120)thinking:off$(reset)"
  fi
fi

# session duration — clock + teal
if [ -n "$session_duration" ]; then
  [ -n "$line3" ] && line3="${line3} ${PIPE} "
  line3="${line3}⏱️  $(rgb 0 180 160)${session_duration}$(reset)"
fi

# token counts — in / out / window-size
tok_seg=""
if [ -n "$total_in_tok" ] && [ "$total_in_tok" != "null" ] && [ "$total_in_tok" != "0" ]; then
  in_fmt=$(fmt_tok "$total_in_tok")
  tok_seg="${tok_seg}$(dim)$(rgb 140 140 140)in:$(reset)$(rgb 100 180 255)${in_fmt}$(reset)"
fi
if [ -n "$total_out_tok" ] && [ "$total_out_tok" != "null" ] && [ "$total_out_tok" != "0" ]; then
  out_fmt=$(fmt_tok "$total_out_tok")
  [ -n "$tok_seg" ] && tok_seg="${tok_seg} "
  tok_seg="${tok_seg}$(dim)$(rgb 140 140 140)out:$(reset)$(rgb 180 140 255)${out_fmt}$(reset)"
fi
if [ -n "$ctx_win_size" ] && [ "$ctx_win_size" != "null" ] && [ "$ctx_win_size" != "0" ]; then
  win_fmt=$(fmt_tok "$ctx_win_size")
  [ -n "$tok_seg" ] && tok_seg="${tok_seg} "
  tok_seg="${tok_seg}$(dim)$(rgb 140 140 140)win:$(reset)$(dim)$(rgb 160 160 160)${win_fmt}$(reset)"
fi
# where auto-compaction comes: the size measured, and behind a ⚠ one that is set and not in force
if [ -n "$compact_off" ]; then
  [ -n "$tok_seg" ] && tok_seg="${tok_seg} "
  tok_seg="${tok_seg}$(dim)$(rgb 140 140 140)compact:$(reset)$(rgb 220 120 0)off$(reset)"
elif [ -n "$compact_at" ]; then
  _cmp_about="${compact_at%%[0-9]*}"
  [ -n "$tok_seg" ] && tok_seg="${tok_seg} "
  tok_seg="${tok_seg}$(dim)$(rgb 140 140 140)compact:$(reset)$(rgb 220 200 0)${_cmp_about}$(fmt_tok "${compact_at#"$_cmp_about"}")$(reset)"
  [ -n "$compact_set" ] && tok_seg="${tok_seg} $(rgb 220 40 20)⚠ set:$(fmt_tok "$compact_set")$(reset)"
fi
if [ -n "$tok_seg" ]; then
  [ -n "$line3" ] && line3="${line3} ${PIPE} "
  line3="${line3}🪙 ${tok_seg}"
fi

# ── plan usage (opt-in: WORKFLOWS_STATUSLINE_PLAN_USAGE=1) ─────────────────────
# Claude Code hands the status line only the 5h and 7d windows, and only to
# Pro, Max and Ultra subscribers. The account's usage endpoint, the one Claude
# Code's /usage and the desktop app read, also carries a monthly usage budget
# (an Enterprise seat's only limit) and per-model weekly windows. It is not a
# public API: reading it takes the Claude Code login token, so it is off unless
# the variable is set, and any field it stops sending simply drops out.
# The fetch runs in the background, at most every 5 minutes, into a cache file;
# a render only reads the cache, so it never waits on the network, and a cache
# older than an hour is not drawn. The token is never printed, written to disk
# or put on a command line: curl reads its header from stdin.
# Each Claude folder has a file of its own, since each can have a sign-in of its own. The usual one's has
# the plain name; to any other's the first 8 hex digits of the SHA-256 of its real path are added, by
# which the Watchbill reporter names its files too. Where nothing makes that hash, nothing is drawn.
plan_usage_lines="" plan_usage_at="" _pu_name="" _pu_own=""
if [ "${WORKFLOWS_STATUSLINE_PLAN_USAGE:-}" = "1" ]; then
  _pu_name=plan-usage
  if [ -n "${CLAUDE_CONFIG_DIR:-}" ] && ! [ "$CLAUDE_CONFIG_DIR" -ef "$HOME/.claude" ]; then
    _pu_own=$(CDPATH=""; cd -P -- "$CLAUDE_CONFIG_DIR" >/dev/null 2>&1 && pwd -P)
    _pu_own=$(printf '%s' "${_pu_own:-$CLAUDE_CONFIG_DIR}" | { sha256sum || shasum -a 256; } 2>/dev/null)
    _pu_own="${_pu_own:0:8}"
    if [[ $_pu_own =~ ^[0-9a-f]{8}$ ]]; then _pu_name="plan-usage-$_pu_own"; else _pu_name=""; fi
  fi
fi
if [ -n "$_pu_name" ]; then
  _pu_dir="$HOME/.claude/dev-workflows"
  _pu_cache="$_pu_dir/$_pu_name.json"
  _pu_attempt="$_pu_dir/$_pu_name.attempt"
  _pu_now=$(date +%s)
  # GNU stat first, each attempt captured on its own: GNU reads `stat -f %m` as
  # "file-system status of the files %m and $1", printing a report beside a
  # failure, while BSD stat refuses `-c` with nothing on stdout. Anything but
  # digits reads as 0: the cache's age test then fails, so nothing is drawn, and
  # a fetch stamp that is there but reads 0 counts as made now, so a time that
  # cannot be read never turns into a fetch on every render.
  _pu_mtime() {
    local t
    t=$(stat -c %Y "$1" 2>/dev/null) || t=$(stat -f %m "$1" 2>/dev/null) || t=0
    case $t in ''|*[!0-9]*) t=0 ;; esac
    echo "$t"
  }

  _pu_last=0
  if [ -f "$_pu_attempt" ]; then
    _pu_last=$(_pu_mtime "$_pu_attempt")
    [ "$_pu_last" -eq 0 ] && _pu_last=$_pu_now
  fi
  if [ $(( _pu_now - _pu_last )) -ge 300 ] && command -v curl >/dev/null 2>&1 \
     && mkdir -p "$_pu_dir" 2>/dev/null && touch "$_pu_attempt" 2>/dev/null; then
    (
      _creds=""
      # the Keychain's entry of this name is the usual folder's
      if [ -z "$_pu_own" ] && command -v security >/dev/null 2>&1; then
        _creds=$(security find-generic-password -s "Claude Code-credentials" -w 2>/dev/null)
      fi
      if [ -z "$_creds" ] && [ -f "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.credentials.json" ]; then
        _creds=$(cat "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/.credentials.json" 2>/dev/null)
      fi
      # skip an expired token: Claude Code refreshes it, this script never does
      _tok=$(printf '%s' "$_creds" 2>/dev/null | jq -r --argjson now "$(date +%s)" '
        .claudeAiOauth | select(.accessToken != null)
        | select((.expiresAt // 0) == 0 or (.expiresAt / 1000) > $now) | .accessToken' 2>/dev/null)
      [ -z "$_tok" ] && exit 0
      _tmp="$_pu_cache.tmp.$$"
      _code=$(printf 'header = "Authorization: Bearer %s"\n' "$_tok" \
        | curl -sS -m 10 -K - -o "$_tmp" -w '%{http_code}' \
            -H "anthropic-beta: oauth-2025-04-20" \
            https://api.anthropic.com/api/oauth/usage 2>/dev/null)
      if [ "$_code" = "200" ] && jq -e 'type == "object"' "$_tmp" >/dev/null 2>&1; then
        mv -f "$_tmp" "$_pu_cache"
      else
        rm -f "$_tmp"
      fi
    ) </dev/null >/dev/null 2>&1 &
  fi

  # its time is read before it is: a newer reply that comes in between is taken for an older one, never the other way round
  [ -f "$_pu_cache" ] && plan_usage_at=$(_pu_mtime "$_pu_cache")
  [ -n "$plan_usage_at" ] && [ $(( _pu_now - plan_usage_at )) -ge 3600 ] && plan_usage_at=""
  if [ -n "$plan_usage_at" ]; then
    # windows: five_hour, seven_day and any five_hour_* / seven_day_* (per model)
    # that carries a utilization; a model-scoped weekly limit the endpoint lists
    # only in `limits` (kind weekly_scoped, scope.model.display_name), as 7d-<model>;
    # the monthly budget from extra_usage. Each entry is read on its own, so a
    # malformed one drops only itself. A label drawn once is not drawn again: a
    # window named alike in both forms is drawn from its seven_day_* field. An
    # entry scoped to a surface is not drawn, and is_active is not read: the
    # reply marks only the binding limit active, and a scoped one beside it still
    # carries a live percentage.
    plan_usage_lines=$(jq -r '
      def epoch: if type == "string"
        then (sub("\\.[0-9]+"; "") | sub("(\\+00:00|Z)$"; "Z") | try fromdateiso8601 catch "")
        elif type == "number" then floor
        else "" end;
      def money($v; $dp): ($v / pow(10; $dp)) | tostring
        | if test("\\.") then (. + "00" | capture("^(?<a>[^.]*\\.[0-9]{2})").a) else . + ".00" end;
      [ ( to_entries[] | try (
          select(.key | test("^(five_hour|seven_day)(_[a-z0-9_]+)?$"))
          | select((.value | type) == "object" and (.value.utilization | type) == "number")
          | [ (.key | sub("^five_hour"; "5h") | sub("^seven_day"; "7d") | gsub("_"; "-")),
              (.value.utilization | tostring), (.value.resets_at | epoch | tostring), "" ] )
        ),
        ( .limits | arrays | .[] | try (
          objects
          | select(.kind == "weekly_scoped" and (.percent | type) == "number")
          | (.scope | objects | select(.surface == null) | .model | objects | .display_name | strings
             | ascii_downcase | gsub("[^\\p{L}\\p{N}]+"; "-") | ltrimstr("-") | rtrimstr("-")
             | select(length > 0)) as $m
          | [ "7d-" + $m, (.percent | tostring), (.resets_at | epoch | tostring), "" ] )
        ),
        ( try (
          .extra_usage
          | select(type == "object" and .is_enabled == true
                   and (.monthly_limit | type) == "number" and .monthly_limit > 0)
          | (.decimal_places // 2) as $dp
          | (if (.currency // "USD") == "USD" then "$" else ((.currency // "") + " ") end) as $c
          | ([(.used_credits // 0), .monthly_limit] | map(. / pow(10; $dp) | tostring)) as $amounts
          | [ "usage",
              ((.utilization // (100 * (.used_credits // 0) / .monthly_limit)) | tostring), "",
              "\($c)\(money(.used_credits // 0; $dp)) / \($c)\(money(.monthly_limit; $dp)) monthly" ] + $amounts + [.currency // "USD"] )
        ) ]
      | reduce .[] as $r ([]; if any(.[]; .[0] == $r[0]) then . else . + [$r] end)
      | .[] | join("\u001f")' "$_pu_cache" 2>/dev/null)
  fi
fi

# ══ LINE 4 — rate limits ═════════════════════════════════════════════════════
line4=""

if [ -n "$five_pct" ] && [ "$five_pct" != "null" ]; then
  seg=$(rate_bar_segment "5h" "$five_pct" "$five_reset")
  line4="${line4}${seg}"
fi

if [ -n "$week_pct" ] && [ "$week_pct" != "null" ]; then
  [ -n "$line4" ] && line4="${line4} ${PIPE} "
  seg=$(rate_bar_segment "7d" "$week_pct" "$week_reset")
  line4="${line4}${seg}"
fi

if [ -n "$spend_pct" ] && [ "$spend_pct" != "null" ]; then
  [ -n "$line4" ] && line4="${line4} ${PIPE} "
  spend_detail="$spend_usd"
  [ -n "$spend_detail" ] && [ -n "$spend_period" ] && spend_detail="${spend_detail} ${spend_period}"
  seg=$(rate_bar_segment "spend" "$spend_pct" "$spend_reset" "$spend_detail")
  line4="${line4}${seg}"
fi

# plan usage (opt-in): one segment per line of `plan_usage_lines`, each
# "label<US>percent<US>reset-epoch<US>detail" (US = \037: a tab is IFS
# whitespace, so an empty field between two would collapse), and behind a budget what is
# spent, how much it is and in which currency, for the snapshot below alone; a 5h or 7d window the input
# already carried is not drawn twice
if [ -n "$plan_usage_lines" ]; then
  while IFS="$(printf '\037')" read -r pu_label pu_pct pu_reset pu_detail _; do
    [ -z "$pu_label" ] && continue
    _dsp_clean pu_label "$pu_label"; _dsp_clean pu_detail "$pu_detail"
    [ "$pu_label" = "5h" ] && [ -n "$five_pct" ] && [ "$five_pct" != "null" ] && continue
    [ "$pu_label" = "7d" ] && [ -n "$week_pct" ] && [ "$week_pct" != "null" ] && continue
    [ -n "$line4" ] && line4="${line4} ${PIPE} "
    seg=$(rate_bar_segment "$pu_label" "$pu_pct" "$pu_reset" "$pu_detail")
    line4="${line4}${seg}"
  done <<EOF
$plan_usage_lines
EOF
fi

# ══ output ════════════════════════════════════════════════════════════════════
output="${id_line}"
for _l in "$line1" "$line2" "$line3" "$line4"; do
  [ -z "$_l" ] && continue
  [ -n "$output" ] && output="${output}"$'\n'"${_l}" || output="${_l}"
done
# Printed as it stands: every escape the lines carry is a byte the colour helpers
# made, and no value is read for backslash escapes.
printf '%s' "${output}"

# ══ Watchbill ════════════════════════════════════════════════════════════════
# After the line is drawn, and only where a Watchbill server is connected (HOME/watchbill.json,
# HOME being ~/.claude/dev-workflows): with no server this is one file test. Nothing here prints,
# and a failure changes nothing of the line.
# This copy of the script stands outside the plugin, so where the plugin is comes from
# HOME/watchbill/root, which the plugin's SessionStart hook writes. Where it is not there any more,
# nobody would read or remove what is written here: nothing is done.
_wb_home="${WATCHBILL_TEST_HOME:-$HOME/.claude/dev-workflows}"
_wb_root=""
if [ -f "$_wb_home/watchbill.json" ] && [ "${BASH_VERSINFO[0]:-0}" -ge 5 ]; then
  _wb_dir="$_wb_home/watchbill" _wb_now=$EPOCHSECONDS
  [ -f "$_wb_dir/root" ] && IFS= read -r _wb_root 2>/dev/null < "$_wb_dir/root"
fi
if [[ $_wb_root == /* ]] && [ -f "$_wb_root/scripts/watchbill.py" ]; then
  umask 077

  # The snapshot, HOME/watchbill/status/<session>.json: what Claude Code handed over and what was
  # worked out above. Each draw writes it, in its own time and not in the background, so that an older
  # one does not land over a newer one.
  # It can hold an e-mail address and folders, so no value of it is an argument of a process,
  # which every user of the machine can read: jq takes them from its input and its environment.
  if [[ $session_id =~ ^[A-Za-z0-9][A-Za-z0-9_-]{0,99}$ ]] && type -P jq >/dev/null 2>&1; then
    _wb_file="$_wb_dir/status/$session_id.json"
    {
      [ -d "$_wb_dir/status" ] || mkdir -p "$_wb_dir/status"
      _wb_tmp="$_wb_dir/status/watchbill-tmp-$$-$RANDOM"
      printf '%s' "$input" \
        | WB_AT="$_wb_now" WB_BRANCH="$branch" WB_ADDED="$git_added" WB_REMOVED="$git_removed" \
          WB_ACCOUNT="$_id_name" WB_PLAN="$_id_plan" WB_ROUTE="$_id_route" WB_VERSION="$_id_pv" \
          WB_USAGE="$plan_usage_lines" WB_USAGE_AT="$plan_usage_at" \
          WB_COMPACT_AT="${compact_at#"~"}" WB_COMPACT_OFF="$compact_off" WB_COMPACT_SET="$compact_set" jq -cn '
            def number: (tonumber? // null);
            input | select(type == "object")
            | {at: (env.WB_AT | number), input: ., branch: env.WB_BRANCH,
               added: (env.WB_ADDED | number), removed: (env.WB_REMOVED | number),
               account: env.WB_ACCOUNT, plan: env.WB_PLAN, route: env.WB_ROUTE, shipwright: env.WB_VERSION,
               compact_at: (env.WB_COMPACT_AT | number),
               compact_off: (if env.WB_COMPACT_OFF != "" then true elif env.WB_COMPACT_AT != "" then false else null end),
               compact_set: (env.WB_COMPACT_SET | number),
               usage_at: (env.WB_USAGE_AT | number),
               usage: [env.WB_USAGE | split("\n")[] | split("\u001f") | select(length > 0 and .[0] != "")
                       | {name: .[0], percent: (.[1] // "" | number), resets_at: (.[2] // "" | number),
                          note: (.[3] // ""), spent: (.[4] // "" | number), budget: (.[5] // "" | number), currency: (.[6] // "")}]}' > "$_wb_tmp" \
        && [ -s "$_wb_tmp" ] && mv -f "$_wb_tmp" "$_wb_file" || rm -f "$_wb_tmp"
    } >/dev/null 2>&1
  fi

  # The reporter, started where it may be missing: at most once a minute, and `run` ends at once by
  # itself where one runs. The minute is kept for each machine and config folder in
  # HOME/watchbill/asked/. All three streams go to the null device, or Claude Code would wait for the
  # reporter's start.
  if type -P python3 >/dev/null 2>&1; then
    _wb_name="${HOSTNAME:-}_${CLAUDE_CONFIG_DIR:-}"
    _wb_name="${_wb_name//[^A-Za-z0-9]/_}"
    (( ${#_wb_name} <= 200 )) || _wb_name="${_wb_name: -200}"
    _wb_file="$_wb_dir/asked/$_wb_name" _wb_last="" _wb_age=-1
    # something else than a plain file there (a pipe would be waited for) is passed over: not read,
    # not written, and nothing is started
    _wb_plain=1
    if [ -e "$_wb_file" ] || [ -L "$_wb_file" ]; then
      if [ -f "$_wb_file" ] && [ ! -L "$_wb_file" ]; then
        read -r _wb_last 2>/dev/null < "$_wb_file"
      else
        _wb_plain=0
      fi
    fi
    [[ $_wb_last =~ ^[0-9]{1,12}$ ]] && _wb_age=$(( _wb_now - 10#$_wb_last ))
    # where the time cannot be written, nothing is started: else every draw would start one
    _wb_tmp="$_wb_dir/asked/watchbill-tmp-$$"
    if (( _wb_plain && (_wb_age < 0 || _wb_age >= 60) )) \
       && { [ -d "$_wb_dir/asked" ] || mkdir -p "$_wb_dir/asked"
            printf '%s\n' "$_wb_now" > "$_wb_tmp" && mv -f "$_wb_tmp" "$_wb_file" || { rm -f "$_wb_tmp"; false; }; } 2>/dev/null; then
      (
        if [ -n "$_lc_all" ]; then export LC_ALL="$_lc_all"; else unset LC_ALL; fi
        if [ -n "$_lc_numeric" ]; then export LC_NUMERIC="$_lc_numeric"; else unset LC_NUMERIC; fi
        exec python3 -I -X utf8 "$_wb_root/scripts/watchbill.py" run
      ) </dev/null >/dev/null 2>&1 &
    fi
  fi
fi
