# A component's build (Antora)

For a repository that holds an Antora component, one that `${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py components` lists; a run on any other site never opens this file. `toolchain-preflight.md` §3 sends each of its readers to §1. `render-verification.md` §1 sends `/document` to the rest, for each space of the verification set that holds a component the run wrote into: one that the script's verb `form` gives as the `component` of an affected file. Where those files say something else of such a space, this one holds.

`<top>` is the documentation repository's top level. `<page>`, `<site>` and `<playbook>` are paths from there, `<state>` and §1's `<file>` whole ones. Each value stands in single quotes, a `'` in it written `'\''`; `<command>` is no value and is run as the profile records it.

## 1. Whether Antora is here

`npx` on `PATH` does not say it: `npx antora` downloads what it does not find, and no run of this plugin does that. Write each command that is to be tested, alone, into a file that `command mktemp` made: with the Write tool, or, in a run that holds none, by a here-document whose delimiter, in single quotes, is the word `printf 'RUN_EOF_%s\n' "$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n')"` prints in a call of its own. Then run, and remove the file once it has answered:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" tool --repo '<top>' --from '<file>'
```

| It answers | Then |
|---|---|
| `"here": false` | `antora` is the missing tool, whatever lockfile there is, but for a copy installed for the whole machine |
| `"why": "container"` | `antora` is there where `command docker image inspect -- '<image>' >/dev/null 2>&1` exits 0, with `podman` or `nerdctl` where the command has that; else it is the missing tool |
| anything else, or an exit other than 0 | nothing is decided here |

**A copy installed for the whole machine counts too.** Where the command, or the `package.json` script it runs, calls `npx antora`, with no version and no `--package`, and this call exits 0, `npx` runs that copy and downloads nothing, so `antora` is there whatever the script answered:

```
( builtin cd -- '<folder>' >/dev/null && p=$(npm_config_offline=true npm_config_update_notifier=false npm prefix -g) && test -x "$p/bin/antora" )
```

`<folder>`, here and below, is the one the command runs from: `<top>`, or the folder below it that its leading `cd <dir>` names.

**What brings a missing one**, for the question or the stop to say, with the folder it is run in. The first of these that fits:

- **For a container** it is `docker pull '<image>'`.
- **Nothing that is installed helps** where `why` is `other-version`, so that the copy here is not of the version the command names; where the command names a tag, such as `antora@latest`, which only the registry can read; and for `pnpm dlx` and `yarn dlx`, which always download. Say that the command, or in the first case the project's version, has to be changed.
- **Where a `package.json` from `<folder>` up to `<top>` names `antora` or `@antora/cli`**, it is the project's own install, in the folder of that file, which keeps the project's version: `npm ci` beside a `package-lock.json`, `pnpm install` or `yarn install` beside their lockfile, else `npm install`.
- **Where none names it**, it is `npm i -D -E antora` in `<folder>`, or `antora@<version>` where the command names one. Say too that this adds a line to a `package.json`, or makes one, with the version named, or with the newest one released.

**A command whose `antora` is missing is not started**, whatever was answered to the question, *Continue anyway* included: `npx` would ask the registry for it. It counts as a command that will not run.

The command's own tool is tested in every case, as `toolchain-preflight.md` §3 goes on to say. Where the preflight asked, a missing `antora` has a row of its own in the `toolchain` block, `required_by` the gates that command powers. **A component's build has no fallback**: a preview server serves what was built last. So a missing `antora` predicts `UNAVAILABLE` for `build_check`, and with no build command for the component nothing is predicted for it.

## 2. The three calls of a build

**The component's build** is the `builds[]` entry that runs `antora` over it; else its space's `commands.per_space.<space>.build`, also where `builds[]` holds the builds of another site, and it then runs beside them; else `commands.build`. With none of them, nothing is built there. Where no other space written into has a build or a server, `build_check` is then `NOT_APPLICABLE`, `the profile records no build command for <space>`. Where one has, the row is `DEGRADED` where it would be `RAN`, with `{mechanism: "<space>", reason: "no build command in profile"}` in its `not_run` and `ci_still_checks` filled as for any other, and the row's `mechanism`, the report's *Build* line and the draft say `<space>: nothing built — no build command recorded`, also where a server is recorded for that space. Each build is three calls, one right after the other, the first after the last edit, made once for all the spaces that one command builds:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" built --repo '<top>' --state '<state>' --site='<site>' --playbook='<playbook>' --path='<page>' … --before
( builtin cd -- '<top>' >/dev/null && export ANTORA_LOG_FORMAT=json ANTORA_LOG_FAILURE_LEVEL=error npm_config_offline=true npm_config_update_notifier=false && <command> ) >| '<state>/build.log' 2>&1; printf 'build exit %s\n' "$?"; command cat -- '<state>/build.log'
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" built --repo '<top>' --state '<state>' --site='<site>' --playbook='<playbook>' --path='<page>' … --after
```

- **While the page check reports an `include-ring`**, among `failed` or `reported`, start none of the three: such a build can run without end. It counts as one that did not run, as §3's *Not run* has it, `<file>, line <n>, takes in a text that takes itself in again` its `<reason>`.
- **`<state>`** is the folder that `keep` filled before the first edit. The build's exit is the one the second call prints, and its log what stands below that line. Where `keep` made no such folder, leave out the `>|` and what follows it: no error of that build is then proved old (§4).
- **`--path`** stands once for each page and each partial this run wrote or edited, and never for a navigation file: an entry is too short to look for, and the build's log names one that leads nowhere.
- **`<playbook>`** is the file that the command, or the `package.json` script it runs, hands to `antora`. Where it lies outside the repository, or `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" playbook --file '<top>/<playbook>'` exits other than 0, both calls go without `--playbook`, and an edit of a few words, or of markup alone, then proves nothing: a build of another branch can show the same.
- **`<site>`** is the build's `builds[].out`. Else it is the folder that the command's `--to-dir` names, or else the playbook's `output_dir`: from the playbook's folder where it opens with `./`, otherwise from the folder the command runs from. Else it is `build/site` in the playbook's folder. It is written from `<top>`, with no `..` left in it.
- **`npm_config_offline`** stands there only where the command, or the script it runs, calls `npx` or `npm exec` and installs nothing, so that a copy gone since §1 is no download. **`npm_config_update_notifier=false`** stands there always: without it `npx`, and an `npm run` too, asks the registry for npm's own newest version, offline or not.
- **`ANTORA_LOG_FAILURE_LEVEL`** stands there only where neither the command nor the playbook's `failure_level` names a level. Where that key, or the playbook, could not be read, the report says that a stricter level there was lowered for this build, if it had one.
- **A recorded command that passes `--fetch`** is run as recorded and reads the servers its playbook names; the report's *Build* line says `fetched what the playbook names`.
- **A container sees none of them.** Where neither names a level there, and wherever the level named is `fatal` or `none`, the report says that this build passes a broken link.

## 3. What is recorded

- **`RAN`**: exit 0, and every `--path` proved. What one of several builds proves is proved.
- **`DEGRADED`**: exit 0, and one not proved. `not_run` has an entry for each, `{mechanism: "<build>", reason: "not shown to have read <page>: <why>"}`, and `ci_still_checks` is filled as for any other.
- **`DEGRADED` too**: any other exit, where every `--path` is proved and §4 proves every error old. `not_run` has `{mechanism: "<build>", reason: "failed on <n> error(s), each there before this run; each page this run wrote is in the built site"}`, and `ci_still_checks` is filled as for any other.
- **Not run**: Antora could not get something the playbook names, built nothing, and this run did not change the playbook. Its log then holds no error, as §4 has one, that names a file, and a `fatal` object with no `file` whose `msg` is one of these:

  | `msg` | `<reason>` |
  |---|---|
  | ends `(url: <address>)`, `<address>` that of a server, or opens `Local content source does not exist: ` | `Antora could not read the source <url>` |
  | opens `Failed to download UI bundle: ` or `Specified UI bundle does not exist: ` | `Antora could not get the UI bundle <url>` |

  That says nothing of the pages: the build counts as one that did not run, `<reason>` its reason, no fixer is asked, and the question is the one Phase 6.5 Step 1 puts for a build the timeout ended, its text giving `<reason>`. The report's *Build* line and the draft say `<build>: unverified (<reason>)`.

  **`<url>` is never taken from `msg`**, which can hold a path of this machine, a name and password, or a token. It is what §2's call of `playbook` gives, in whose addresses none of them stands: the `url` of that entry of `sources`, or, for the bundle, the address in `remote` that is no source's. Where the call gives none, as for a bundle that is a file, or gives a whole path, one that opens with `/`, `~` or `file:`, `<reason>` ends `a source the playbook names` or `the UI bundle the playbook names`. The ledger, the draft and the pull request hold `<reason>` alone. The report on the screen may add `msg` where it opens `Local ` or `Specified `, and of a source on a server what stands before `(url: `, less each word that holds `://`; of a bundle on a server it adds nothing.
- **`FAILED`**: any other build that ran and did not exit 0. An `npx` that ends with `ENOTCACHED` ran nothing: Antora is missing, as in §1.

`<why>` puts `built`'s own `why` into words:

| `why` | In words |
|---|---|
| `no-words` | nothing this run wrote or took out there tells this build from one that read the page as it was |
| `not-built` | no page of the site is known to be that one as it now stands |
| `in-part` | some of what this run changed shows there and some does not |
| `remote-source` | the playbook names no folder here that holds this page, and a source on a server that may |
| `other-branch` | the playbook reads another branch than the one checked out |
| `worktrees-off` | the playbook reads no uncommitted file |
| `no-site` | the build's output folder was not found, lies outside the repository, or holds too many pages to read |
| none, since a call of `built` exits other than 0 | the built site could not be looked at |

**A build proved once in this run stays proved** for a later one of the same command on the same branch, *Build again* among them, as long as that one writes the page's file again and the words still show there: `built` then answers `proved-earlier`. The three calls are made each time.

## 4. Its errors, and whose each is

**An error** is an object of the log whose `level` is `error` or `fatal`, or a lower one that the command or the playbook has fail the build. Print it as `<file>, line <n>: <msg>`, `<file>` from the top, as `<file>: <msg>` where it has no `file.line`, and as `<msg>` where it has no `file`, less each word that holds `://`: that one on the screen alone, since its `msg` can hold a path of this machine. In the ledger, the draft and the pull request it is `an error that names no file`. Look for no line yourself, and add no option to the recorded command: Antora names the line of a broken link or a missing image only with `--asciidoc-sourcemap`, or `asciidoc.sourcemap` in the playbook. A build that exits 0 can log such an object too: it is printed the same way and goes to no fixer.

**A build that fails and logs no such object** goes to no fixer. The report says `<build>: failed and named no error — its log is turned off, goes to a file, or is written for people (the playbook's runtime.log, or an option of the command)`, and prints on the screen, never into the draft, the last 20 lines of its output, if there are any, less each that holds `://`, where a name and password can stand.

**Whether it is old.** After each build that did not exit 0 and whose log holds an error, with the recorded command alone in a file `<file>`, made and removed as §1 says:

```
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" faults --repo '<top>' --base '<before>' --log '<state>/build.log' --from '<file>' --playbook='<playbook>'
```

`<before>` is `refs/heads/<base_branch>`, or `<base_branch>` itself where it is a commit, on a run that stands on a branch of its own, and `HEAD` on one that cut none; `--playbook` stands there as in §2. Its `old` is true only where each error is a dead link, a missing image or a missing include that is **proved** to have stood there before the run, and nothing else can have failed the build.

- **Where `old` is true and every `--path` is proved**, the build holds nothing back: no fixer is asked, *Proceed to smoke-check anyway* is not put, and the pull request is an ordinary one. The report's *Build* line, the draft and the pull request say `<build>: ended with <n> error(s), each there before this run`, and name each of `errors` in the run's own words, ten at most and then `and <n> more`: `<path>, line <line>: a link to <target>, which is not there`, for an `image` `a picture, <target>, which is not there`, for an `include` `a text to take in, <target>, which is not there`; without the line where it is null, and with ` (branch <ref>)` behind the path where there is a `ref`.
- **In every other case** — `old` is false, whatever `why` says, the call exits other than 0, or a page is not proved — the build is `FAILED` and goes on as below. Never call an error old for any other reason, *not in a file this run wrote* among them: a run that moves, renames or takes away a file, or changes a partial or a setting, breaks links on pages it never touched. An error whose `why` is `taken-away` is printed with ` — this run took away or renamed a file of that name` after it.

**Whose it is.** A dead link or a missing image that stood there before the run is never the run's. It is one where `check` gives a row for the target that `msg` ends with, on that page or on a partial of the run's that it takes in, and marks each such row `old`; where the error has a line and one of these rows stands at it, that row decides. It is printed with ` — on a line this run did not write` after it, and goes to no fixer. Of the others, one is the run's where its `file.path`, or one in its `stack`, is a file this run wrote, real paths compared, and the `source.worktree` beside that path is a path: an error in a copy read from another branch or a server gives its path from that copy's top. One is the run's too where `file.path` is a page that takes in, at any depth, a partial this run changed, and that partial holds the target that `msg` ends with: without `--asciidoc-sourcemap` Antora names the page there, and with it still does for the partial's last paragraph.

- One of a partial goes to `doc-fixer` with the partial as its file, once however many pages show it, and is printed as `<partial>[, line <n>], shown on <page>: <msg>`, the bracket where `file.path` is the partial.
- One that is the run's through `stack` alone goes to `doc-fixer` with the page this run wrote as its file, at the line that `stack` gives, the one of its `include::`, and is printed the same way.
- Any other is printed with ` — not in a file this run wrote` after it, or, where it has no `file`, with ` — it names no file`, and goes to no fixer. Never say that it stood there before, where `faults` does not prove it. An error at a target written with a `{name}` can end here, since `msg` gives the name's value.

## 5. The server, the address and the table

- **A component's server boots only after a build that was proved.** Otherwise boot nothing for it, and ask nothing where no other server would boot: `render_smoke_check` is `DEGRADED`, `no build is known to hold <page>` its reason.
- **A page's address** is `http://localhost:<port><base_path>/` and then `address.path` of this call's answer, percent-encoded as `render-verification.md` §3 says:

  ```
  python3 "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" form --repo '<top>' --playbook='<playbook>' --path='<page>'
  ```

  Where its `certain` is false, the table calls the address likely. Where `address` is null, the table gives the page's path alone.
- **In the pages-to-visit table**, a page whose build was not proved has ⚠️ and `<why>` in place of a status.
