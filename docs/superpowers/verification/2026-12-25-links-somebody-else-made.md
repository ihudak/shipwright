# Verification record: links somebody else made, and the last small defects

**Releases:** `workflows-core` 1.154.0, `product-workflows` 3.117.0, `docs-workflows` 1.66.1, `dev-workflows` 4.83.1, `security-workflows` 0.15.6. **What:** the commands named in the changelogs no longer copy or write through a symbolic link somebody else made (`workflows-core:read-only-repos` §10); and six entries of `docs/superpowers/to-fix.md`: UPDATE-PRD-SCREENS, ARD-FRESH-BESIDE-BRANCH, PREREQ-SCAN-LATE, EVIDENCE-PATH-SIGN, NOCLOBBER-PLAIN and EXCLUDE-APPEND-ZSH. **Branch:** `release/links-from-outside`, one commit: it was built in steps, which are not published. Written on 2026-12-25. Section 1 is the tree without the release files and this record; the checks of section 2 ran with them in.

## 1. The tree, without the release files

- **V1.** On `main` at `41e14f037`: 69 files, 538 insertions, 151 deletions. No file was added, removed or renamed.
- **V2.** Scripts of a plugin that changed: `lineage.py`, `proposal-record.py`, `question-registry.py`, `test-reports.py`, `backlog-lines.py` with its self-test, and `bundle-scan.py`; and one check of the repository, `scripts/check-inline-python.py`. No copy of a shared script did.
- **V3.** The path test stands in 16 places of the texts, one program byte for byte, which `scripts/check-inline-python.py` now holds.
- **V4.** The two parts and `main` joined without a conflict. One sentence was mended: `/brd-package`'s list of the stops that leave today's self-review beside no package now names the new stop on a linked source, and `BRD_PACKAGE_NAME_REFUSED`, which was missing before.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8, `check-docs.sh` by its 27 parts, side by side; one warning, on a rules file that is as on `main` (`workflows-core.md`, 82 characters over its 20,000) |
| `lineage.py --selftest`, plain and with names that differ only in case refused, as on macOS | 128, 128 |
| `proposal-record.py --selftest`, the same two ways | 135 of 135, both |
| `question-registry.py --selftest`, the same two ways | 33 of 33, both |
| `test-reports.py --selftest`, the same two ways | pass, pass |
| `backlog-lines.py --selftest`, the same two ways | 386 cases, 386 cases |
| `bundle-scan.py --selftest` | 228 cases, 0 failed; the second way stops at an older case that makes two such names, on `main` as well |
| `check-inline-python.py`, and its self-test the same two ways | 165 programs, 46 scripts, 16 path tests, none wrong; 87 rows, both |
| `specs-git.py --selftest`, the groups `skill`, `lines` and `locate`, which hold texts this changes | 168, 160 and 105 checks, pass |
| `run-shipped.py --check`, `mutants.py --check`, `origin_url_selftest.py` | 40 self-tests read; 854 mutants, 0 stale; 28 commands on 560 URLs |
| The diagram gate, on a copy of the tree | 58 blocks parse |
| The added lines, searched for names, addresses and home paths | none |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **A search over every script and every command text that copies or writes** gave eight findings, three Important, four Minor and one Nit, each proved in scratch with a marker file. All are fixed.
- **A second search, by the agent that fixed them**, read every redirection and every `cp`, `mv`, `cat`, `mkdir` and `curl` in the texts, and every "copy X over Y" in prose. It found eight more places, `/brd-package`'s sources the gravest. All are fixed.
- **Each command and program was run old and new**, taken out of the text of `main` at `6955eb477` and out of the new one, on a file, a link, a link that leads nowhere and a linked folder. The old one copied or wrote through; the new one writes nothing outside, and on a file both do the same.
- **Each new case in the self-test of a plugin's script failed before its fix.**
- **The small fixes** were built by one agent and reviewed by another: one Important finding, eight Minor, four Nits. All are in.
- **An independent security reviewer** read the whole and tried to get round it: 2 Important findings, 7 Minor, 3 Nits. All are in. On a second look the reviewer found that the test proposed for the first of them passed every link where `SPECS_PATH` ends in a slash. That is mended, and was in no release.
- **The path test at each of its 15 calls**, taken out of the texts and run in eight layouts, by four pairs of routes and in five states of the target: 2,752 checks, none wrong. The first program fails 124 of 344 in the layouts with a link of another depth and with macOS's `/tmp`, the second 118 of 344 where a linked `SPECS_PATH` ends in a slash. 51 more shapes of a path, and of sent material, are as wanted; the second program fails 7 of them.
- **"Since" in the changelogs** was read out of `main`'s first-parent history: the first commit whose text has the fault, and the version its changelog opens with. No old release was run.

## 4. Found while the release was put together

- The builder's notes gave the release before the right one for most of the "since" numbers: a commit on a working branch still carries the version of the last release. They were read again on `main`. `/docs-brand` is exposed since 1.2.0, the release that brought it, and `/brd-reconcile` since `dev-workflows` 3.2.0, where the command lived first.

## 5. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds thirteen items; REVIEW-LINK, TWO-ROUTES and LOGO-LINK come first.
- **The edits that answer the two reviews**, and the joined text, were read by their author, and the two Important ones and the joined part by the security reviewer. The last change, the program that reviewer gave and ran, has had no third look.
- **`check-docs.sh --selftest` was not run here**: neither that gate nor its fixtures changed. GitHub runs it.
- **No zsh and no macOS**; the commands use only forms both shells read alike.
- **A few places of the same kind with a small effect** are closed in the next releases (LINKS-REST in `docs/superpowers/to-fix.md`).
