---
paths:
  - "scripts/antora/**"
  - "plugins/docs-workflows/commands/document.md"
  - "plugins/docs-workflows/agents/doc-*.md"
  - "plugins/docs-workflows/scripts/adoc-page.py"
  - "plugins/docs-workflows/references/docs-profiles/asciidoc-page.md"
  - "plugins/docs-workflows/references/docs-profiles/component-*.md"
  - "plugins/workflows-core/references/page-formats.md"
---

# Antora — what a real build showed

Loaded when a file of the sample site, `/document`'s command file, one of `docs-workflows`' `doc-*` agents, its `adoc-page.py`, its `asciidoc-page.md`, `component-build.md` or `component-profile.md`, or `workflows-core`'s `page-formats.md` is read. The design and its reasons: `docs/superpowers/specs/2026-12-24-antora-asciidoc-design.md`.

## The sample site

`scripts/antora/` holds a small Antora site and the program that builds it. `site/` is a component in the layout with `modules/`, `site-flat/` one with `pages/` beside its `antora.yml`; `antora-playbook.yml` builds both, with the UI bundle in `ui/`, which prints a page's title, description, contents and navigation texts and nothing else. `check-sample.py` puts each case's own pages over the sample, in a new git repository in a temporary folder, has Antora build it, and compares what the page or the log shows with `answers.json`. The script's docstring says what the fields of an answer mean, and the sentence beside each case what the design assumed. Antora is pinned: `antora` 3.2.3 exactly, by `package.json` and its lockfile, with nothing newer of Asciidoctor beside it.

**CI fails where Antora's answer changes** (`.github/workflows/validate-catalog.yml`, *Build the sample Antora site …*). An entry with `"holds": false` is an assumption the build showed to be wrong, kept as built: the check fails there too once the answer changes.

**An answer is changed by a person who has read the page built**, never to turn the build green: the forms the plugin writes rest on it. Install and look, from the repository's top. A page with a ring of includes in which one text takes the ring in twice keeps Antora building without end, so a build of one gets a limit of its own, and no page of the sample holds such a ring:

```bash
npm ci --prefix scripts/antora --ignore-scripts --no-audit --no-fund
python3 scripts/antora/check-sample.py --antora scripts/antora/node_modules/.bin/antora --case <id> --keep <a new folder>
```

The page is then under `<a new folder>/<id>-<n>/repository/build/site/`. The same call with `--record` in place of `--keep …` writes the answer.

**Two answers were looked at once and no case builds them** (`"by_hand": true`); look again when the pinned version changes:

- `p6-npx`: with `npm_config_offline=true`, `npm_config_update_notifier=false` (without it npm asks the registry for its own newest version all the same) and `npm_config_cache` an empty folder, `npx antora -v` in `scripts/antora`, in a folder below it, and in a folder outside the repository that has a `package.json` and no Antora.
- `p7-worktree-3.1`: the case `p7-worktree` holds the pinned version; 3.1.15 is installed in a temporary folder, never in the repository, and run from the repository's top, both paths absolute:

  ```bash
  python3 -I -B - <the 3.1.15 antora program> <a new folder> <<'EOF'
  import importlib.util, sys
  spec = importlib.util.spec_from_file_location("sample", "scripts/antora/check-sample.py")
  sample = importlib.util.module_from_spec(spec); spec.loader.exec_module(sample)
  sample.RUN.update(antora=sys.argv[1], work=sys.argv[2])
  code, site, log = sample.build(sample.NEW, committed=[], branch="work", worktree=True)
  print(code, sorted(site), log)
  EOF
  ```

## The table of forms

`plugins/workflows-core/references/page-formats.md` is the **single source of truth** for how an element of a page is written in AsciiDoc: the plugins' other texts name an element by its heading there and repeat no form. An older neighbouring page's own valid form goes before it. A Markdown run never loads it.

- **One `### ` section an element, one block marked `adoc` in it.** `check-sample.py`'s case `forms` builds each block as a page, *Navigation entry* as the navigation file, and holds it to the element's entry in `scripts/antora/forms.json`: every fragment of markup under `has` is there, none under `hasnt` is, and Antora logs nothing. An element without an entry, an entry without an element, and a second block fail too. A new form is therefore a section and an entry in one commit, its page read before the entry is written.
- **The element names are an interface.** A brief hands sections over under these headings, and other texts cite them; a heading is renamed there and in `plugins/` in one commit.
- **What a sentence there calls cut, lost or shown as text is a case too**: a `{name}` and the signs in brackets by `p1-*` and `p2-*`, notes and images in a step by `p3-*`, indented blocks and Markdown tables by `p4-*`, a link to a section with no text by `f-section-no-text`, and the rest by `p5-astray`, where a new such claim gets its line first.
- **No other rule of AsciiDoc goes in**, and it has 200 lines at most: a run loads it whole.

## The reader of a page

`plugins/docs-workflows/scripts/adoc-page.py` is the **one reader of an AsciiDoc page**, of an `antora.yml` and of a playbook: a command or an agent asks it, and no other program or text works out where a page lies, whether a build publishes it or how a text is escaped there. Its docstring gives the verbs and their answers, whose keys other texts name.

- **What a repository holds is data.** A path that is absolute, holds `..`, names git's own folder or meets a symbolic link at or below the repository's top is neither read nor written, a `nav:` entry's as well as an argument's. What it prints is one line of JSON with each character that does not print escaped, and what it says on stderr holds no text of a file.
- **"Cannot tell" is an answer.** Its YAML reader knows block and flow mappings and lists of one-line scalars, and leaves every other form unread: a wrong value is the one thing it may not give. A form added to it is first compared with what `js-yaml`, Antora's own reader, says of the same text.
- **Every path that comes in, from an argument, a page, a profile, git, the disk or Antora's log, goes through `Tree.spelled` before it is compared with another**: a Mac's git writes an accent as one sign where its disk can hold two, and only the disk can say that both name one file. What an answer names keeps the spelling it came with. The self-test's `case_accents_*` hold it.
- **What it says of a path is held to a build** by `check-sample.py`'s case `form-agrees`: a page is published where Antora built one, at the address it gives. `components-agree` holds the list of components to the start paths of a playbook: a tracked `antora.yml` that no playbook here takes stands under `unused`, and is a component only where the docs profile records it. **It is told and asked, never refused**: a test's own and one that another repository's playbook builds look alike here. The reader's docstring says when nothing is known. `rings-agree` and `html-tags` hold the rows of a text that takes itself in again and of a tag to builds of right and wrong pages alike. The forms `literal` writes are those of `answers.json`, which its self-test reads. **It leaves a text as it stands only where its list `SIGNS` knows each sign, with what stands beside it, to be harmless**; every other text takes its mark. A sign goes into that list after `p8-signs` built it in every place a run writes one, never because no harm is known of it, and `literal-agrees` then holds to the pages built what the script writes for each sign and for 3500 texts of the kinds a product shows.
- **The page check fails what the run wrote and reports the rest.** Whose a fault is follows from the copy `keep` took before the first edit: it is the run's where the same fault did not stand on the same line there. So an old line can fail, as a heading does under a text the run put directly above it, and a page nobody kept fails nothing. A row that can be right, by another repository or by the site's settings, is reported alone.
- **A failing row needs four things in one commit**: its sentence in `FAILING`, its page in `scripts/antora/traps/`, whose text the self-test's `TRAPS` holds too, the fragment that page shows in `forms.json` under `traps`, and in `case_what_real_sites_use` each right use that looks like it. `check-sample.py`'s case `traps-show` holds the page to a build and `forms-pass` holds every form of `page-formats.md` to giving no such row. **A false alarm is the worse fault**: the run then spoils a right page. So a new row, and a row that takes more than before, is first run over the pages of authors who know AsciiDoc, each taken for the run's own: the documentation in `gitlab.com/antora/antora` and `gitlab.com/antora/antora-ui-default` gave 30 false alarms in the first version and gives none now. The pages are read in a copy outside this repository, and no test needs them.
- **`built` says `proved` only where this build must have read this page as it stands; in every doubt it does not, and names the doubt.** It looks at the one file of the site that is the page's own, which has to be written since the look before the build, never at the words elsewhere in the site: another page can hold the same sentence, and a site built last week holds them all. What the playbook says against it wins over what the site shows. `check-sample.py`'s case `built-agrees` holds it to builds that read the page and to builds that did not, and `old-page-proves-nothing` to builds of the page as it was on another branch: **what an old page can show too proves nothing**, whether a comment, a role or a link's target went from between two words, or a name, an include or a page's title was written out, or the sentence came from a partial the page takes in or stands in the menu, so a new way to find an edit gets its row in `OLD_SHOWS` first. `tool` answers for Antora alone; for any other tool it says nothing, so that no other site's preflight changes.
- **`faults` calls an error old only where that is proved**, by what changed since the run's branch was cut: the target was dead then too, and the text it stands in is the one that stood there. It is never told from the page the error names, since a run that moves a page or changes a partial breaks links on pages it did not touch. A doubt is a `why`, and the build then holds the pull request back. A rule that lets more pass is first held to a second build of the base: `check-sample.py`'s case `old-faults` does that for the usual runs, and random sites and changes did it once, by a program of the scratchpad, for each error that `faults` called old.
- **A crafted file costs a bounded time**: every kind of file has a size it is read up to, no pattern runs over a text more than once for each of its places, and the self-test's `case_crafted_*` hold that.

## `/document` on an AsciiDoc page

`plugins/docs-workflows/references/docs-profiles/asciidoc-page.md` is the **single source of truth** for what `/document` does otherwise there, in both modes: the question about a page's place, images, the briefs' fields, the copy before the first edit, the page check and its row, Agent 1's line and the report. `document.md` names a section of it at each phase that differs, behind its condition, and repeats none of it.

- **A run on any other site never opens it.** It pays for the conditions alone, and gives one row more, `page_form_check`, `NOT_APPLICABLE`. So a new rule for such a page goes there, and `document.md` gains at most the condition that leads to it. The price of the split: a condition there and its section can disagree, so whoever changes one reads the other.
- **A new reader of `check` or `built`, or a new edit of an `.adoc` file, needs its place in §5 and §6**: whether the copy was taken before the edit, whether the check is made again after it, and whether the state folder still stands then.

## The build of a component

`plugins/docs-workflows/references/docs-profiles/component-build.md` is the **single source of truth** for how a run looks for Antora, builds a component, and says what that build proves and whose each of its errors is. `render-verification.md` §1 and `toolchain-preflight.md` §3 say when to read it and repeat none of it.

`component-profile.md` beside it is that for what `/docs-profile` records of a component; `docs-profile.md`'s Phases 2 to 4 and 6 and the schema say when to read it.

- **A run on any other site never opens either**, and that is why each is a file of its own: whatever is added goes there, not into the files that every run reads.
- **What it says of Antora's log and output folder was built**: `check-sample.py`'s `f-log*` cases hold the errors and their lines, `f-log-source` the messages about a source or a UI bundle that is not there and what they give away, `f-broken-link` the level, `built-agrees` the proof. That a relative output folder is the playbook's where it opens with `./` and otherwise the working folder's, `../out` among them, was tried by hand on 3.2.3.
- **The two forms of the recorded build** in `component-profile.md` are held by `adoc-page.py --selftest`: `case_recorded_command` to the checks of `/docs-write` and `/docs-verify`, `case_playbooks_of_a_profile` runs the program that finds the playbook.
