# Verification record: a build before the walk, single screenshots left out, and new checks on Antora sites

**Releases:** `docs-workflows` 1.75.0, `workflows-core` 1.197.2, `prose-style` 0.11.1. **What:** `backlog-lines.py`, `adoc-page.py`, the sample site under `scripts/antora/`, `page-formats.md`, `prose-style-checker`, and the texts named in the changelogs. **Branch:** `release/docs-walk-and-antora`, one commit. Written on 2026-12-28, after the last check.

## 1. The tree

- **V1.** On `main` at `a87fa78eb`, with the release files and without this one: 51 files, 1928 lines added and 297 removed; 3 files are new, none was removed.
- **V2. What was run.** For each test of the workflow the files it read are known from its last run. Each one that reads a file this release changes was run with those files as they stand here: 16 results. Two more runs, which the table names, were made before the last change of words.
- **V3. Where.** On Linux with git 2.56.1, with the temporary files under `/var/tmp`, on btrfs.

## 2. The self-tests and the gates

| What | Result |
|---|---|
| The gates | all twelve pass, with the release files in; no warning |
| The steps of the workflow that read a changed file, on Python 3.11 | all 11 pass, and so does `run-shipped.py --check` |
| `adoc-page.py` on Python 3.9 and 3.15, and once more with another temporary folder; `backlog-lines.py` on 3.15 | each passes |
| `backlog-lines.py` on 3.9, and with another temporary folder | each passes, run before the last change of words in texts it reads (`docs-capture.md`, `docs-verify.md`, `document.md`, `asciidoc-page.md`, `component-profile.md`) and not again |
| The sample site, built whole by Antora 3.2.3 | passes |
| The mermaid gate, by its own pinned version | its self-test passes, and all 58 diagrams parse |

## 3. Read, or tried before the join

- Both parts were reviewed by agents that had not built them, and read again after the changes that followed. The paragraphs of the four files both parts changed were read once more after the join.
- **The build before the walk** was played on a small strict site: another page's error, the page's own, and a pass once the image is given. The build left the page's bytes alone.
- **The page check** ran over 248 pages of Antora's own documentation, each taken for the run's own: no row fails, so no false alarm there.

## 4. Known and left, and not verified

- **`html-tag` can fail a right text**, as `the <br> element` written without backquotes.
- **A ring of texts is named only where it can be read**: under a condition, by a negated tag or a wildcard, or by a name that a playbook or a text on the way may set anew, nothing is said (`docs/superpowers/accepted-limits.md`, RING-UNNAMED). A ring that no page of the run leads into ends at the ten minutes.
- **An edit of a few words, or of markup alone, is proven only where the playbook is a YAML file in the repository**: elsewhere a build of the page as it was could look the same, and the report says so.
- **An edit of the description alone, or of a navigation entry, stays unproven**: the report says that no words of it were found in the built page.
- No live run: BUILD-FIRST-OTHER, BUILD-FIRST-PAGE, BUILD-FIRST-NONE, BUILD-FIRST-RESUME, FAILED-CLICK-BY-HAND, PICTURE-LEFT-OUT, PICTURE-NOT-PUBLISHED, ANTORA-NOT-TAKEN, ANTORA-RING, ANTORA-BY-BACKLOG, ANTORA-NO-BLANKS and ANTORA-SHORT-EDIT in `docs/superpowers/to-test-on-real-project.md`. No command was run with these texts.
- No Mac on this machine, and no other git than 2.56.1. The pull request's own jobs run on others.
