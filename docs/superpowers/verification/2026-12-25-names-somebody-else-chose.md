# Verification record: names somebody else chose, and a scan of a branch

**Releases:** `workflows-core` 1.155.2, `product-workflows` 3.117.2, `dev-workflows` 4.83.3, `docs-workflows` 1.66.3, `security-workflows` 0.15.7, `prose-style` 0.10.4, `guideline-reviewers` 1.3.3. **What:** the shell lines named in the changelogs hold a name somebody else chose in single quotes (`workflows-core:run-flags` §9; for an agent, the `untrusted-content` block); a search at a ref takes a glob as git reads one; and a timing check of `docs-workflows`' backlog reader that a loaded machine could fail. **Branch:** `release/names-in-shell`, one commit: it was built in steps, which are not published. Written on 2026-12-25. Section 1 is the tree without the release files and this record; the checks of section 2 ran with them in.

## 1. The tree, without the release files

- **V1.** On `main` at `0a80afe2b`: 167 files, 1,413 insertions, 1,000 deletions. No file was added, removed or renamed.
- **V2.** No script of a plugin changed but `backlog-lines-selftest.py`, a self-test; and one check of the repository, `scripts/check-inline-python.py`.
- **V3.** `phase-handoff.md` and `specs-repo-git.md` differ from `main` in 7 lines each, and each line is the old one but for its quotes, compared by program. The maintainer approved both by name on 2026-12-25.
- **V4.** The rule stands in all 66 agents, word for word, which check 20 of `check-docs.sh` holds, and in `run-flags` §9, which 45 of the 51 commands load first.
- **V5.** Paths and search words between double quotes in a shell line of the markdown: 962 on `main` at `56cd08ef0`, 0 now, by `check-inline-python.py`. Taking any one of the 29 words of its list out fails its self-test.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The eight gates | 8 of 8, `check-docs.sh` by its 27 parts, side by side; one warning, on a rules file over 20,000 characters (`workflows-core.md`), as on `main` |
| `check-inline-python.py`, and its self-test, plain and with names that differ only in case refused, as on macOS | 165 programs, 46 scripts, 16 path tests, 0 paths or search words, none wrong; 146 rows, both |
| `backlog-lines.py --selftest`, the same two ways | 386 of 386, both |
| `specs-git.py --selftest`, the groups `skill`, `lines` and `locate`, which hold texts this changes | 168, 160 and 108 checks, pass |
| `run-shipped.py --check`, `mutants.py --check` | 40 self-tests read; 908 mutants, 0 stale |
| `origin_url_selftest.py`, `hook_isolation_selftest.py` | 28 commands on 560 URLs; pass |
| The diagram gate, on a copy of the tree | 58 blocks parse |
| The added lines, searched for names, addresses and home paths | none |

The complete CI list, the self-tests no change touched among them, and the macOS run follow on the pull request.

## 3. How it was checked

- **Twelve of the changed lines**, taken by program out of `main`'s texts and out of the new ones, were run with six names each: two in which a name holds a command, a single quote, a space, a leading dash, a line break. All twelve old lines ran the marker with the first two, and no new one did; every new line gave the right answer for all six.
- **The two globs of a search at a ref** were run in a scratch repository, the old form and the new, on a file at the top of a folder and below it.
- **Two security reviewers read the whole, each one half**, apart from one another. The first read every changed line of `product-workflows` and `docs-workflows` and ran all 307 distinct commands, old and new, with nine kinds of name, 32 of them with the real tools in bash and dash: 2 Important findings, on the changelogs' words, 4 Minor, 1 Nit. The second read every changed line of the rest and ran 32 lines with seven names: 2 Important, on the rule's own words, 5 Minor, 1 Nit, and two corrections of the changelogs. All are in, save the Nit on where a printed command ends (PRINTED-COMMAND-END in `docs/superpowers/to-fix.md`).
- **"Since" in the changelogs** was read out of `main`'s first-parent history: the first commit whose text shows the line, and the version its changelog opens with. No old release was run.

## 4. Not verified

- **No live run, and no agent has followed the new texts.** `docs/superpowers/to-test-on-real-project.md` holds seven items; NAME-SCANNED, PASTE-STOP and REF-GLOB come first.
- **No zsh and no macOS**; the lines use only forms both shells read alike.
- **The edits that answer the reviews** were read by their author alone when this was written.
- **`check-docs.sh --selftest` was not run here**: neither that gate nor its fixtures changed. GitHub runs it.
- **A few places of the same kind with a small effect** are closed in the next releases (NAMES-REST in `docs/superpowers/to-fix.md`).
