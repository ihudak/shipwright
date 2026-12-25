# `docs-workflows` writes AsciiDoc for Antora sites

Date: 2026-12-24, revision 6. Status: **approved by the maintainer on 2026-12-25, with every recommendation.** Of the plugin nothing is built. Revision 6 writes in what the sample site showed on 2026-12-25 (*What only a build settles*), and the maintainer's answer to the one thing it showed otherwise: `/docs-profile` proposes a second option, `--asciidoc-sourcemap`. Revisions 4 and 5 change the builder's part, where `main`, Antora's documentation or the plan's review has overtaken it, and three sentences before it: on commas in a link's text, on a folder somebody keeps private, and on raw HTML.

## In short

Today the plugin recognises an Antora site as documentation, then says that it writes Markdown alone. After this work it writes AsciiDoc there. The site decides the format, and no run ever asks which.

The work is 24 tasks in three batches:

1. **`/document`** (11 tasks) writes and extends pages on an Antora site. Useful alone.
2. **The backlog commands** (9 tasks): `/docs-write`, `/docs-verify`, `/docs-capture`, `/docs-drift` and `/docs-audit --refresh`, together, since a page that one drafts and no other can check would stay unchecked.
3. **The rest** (4 tasks): *What's new* pages, a build check where the site's playbook is in another repository, and Antora pages as background for the planning commands.

I recommend building batch 1 alone, and deciding the rest after its first use on a real site.

This part takes about ten minutes and ends with five questions. What only a builder needs follows them.

## Words used

- **Antora** — a program that builds a documentation site from AsciiDoc pages, often out of several repositories.
- **Run** — one call of a plugin command.
- **Docs profile** — a file in the documentation repository, written by `/docs-profile`. It says where the pages are, and which commands build and check them.
- **Backlog** — the list of pages to write and check, made by `/docs-audit`.
- **Component** — one Antora documentation set. Its root is the folder that holds `antora.yml`.
- **Playbook** — the file that names the repositories and branches an Antora site is built from. It is often in a repository of its own.
- **Partial** — a piece of text in a file of its own, which a page pulls in with an `include::` line.
- **`{name}`** — a placeholder that AsciiDoc replaces with a value set on the page, in `antora.yml` or in the playbook.
- **UI bundle** — the package of templates and styles that gives an Antora site its look.

## What batch 1 gives a user

- **New pages and longer ones.** `/document` writes `.adoc` pages and extends existing ones, both when it documents a feature from its product documents and when somebody asks it for a direct edit.
- **Navigation.** When it documents a feature, a new page gains an entry in a navigation file that `antora.yml` names, beside a page already listed. Where `antora.yml` names no navigation file, the run says so.
- **Versions.** Before it writes, the run names the component and the version. A run that creates a branch writes to the version on the repository's default branch. A page for a version on another branch is carried there by a person. A direct edit changes the files that are checked out.
- **Partials.** A page may use a partial that exists. The run writes no new one, and edits one only where the page it extends pulls it in.
- **Screenshots wait for a person.** The run sets each one aside and leaves a hidden note on the page. The report says where to copy the file and which line to paste. Batch 2 places them.
- **On a Markdown site one thing changes:** the gate table, the report's list of checks, gains a row, `page_form_check`, `NOT_APPLICABLE`, since every check must have a row.

| Other commands | On an Antora site |
|---|---|
| `/docs-profile` | records each component, and the build and preview commands (batch 1) |
| `/docs-serve` | no change: it shows the last build, so run it once with `--build` before |
| `/docs-audit` | makes a backlog today; its `--refresh` finds AsciiDoc pages in batch 2 |
| `/release-notes` | no change: its draft stays Markdown, beside the product's specifications |
| `/docs-init`, `/docs-brand` | stay with MkDocs (question 3) |

## How the format is chosen

1. **The file's ending comes first.** An `.adoc` file is AsciiDoc. Any other page keeps today's rules.
2. **A new page inside a component** goes under a module's `pages/` folder and ends `.adoc`. Everywhere else, today's rules hold.
3. **A page is written only where a build publishes it.** Antora ignores a page outside `pages/`, or one with another ending, and says nothing. So where somebody types such a place, the run says why it will not do, offers the right one where there is one, and asks once. A folder that somebody keeps private is never offered under a public name. After a second such answer it leaves the page out, and the report says so.
4. **An `.adoc` file outside every component** is no Antora page. No new page is placed there. A direct edit of one goes on as today, and the run says that no Antora check covers it.

The run works this out each time, so no setting can go out of date. In a repository that holds an MkDocs site and a component, each page gets its own site's format, and the run writes no link between the two.

## What a page looks like

```adoc
= Place an order
:description: Place an order for one or more items, and see what happens after you send it.

You place an order on the *Orders* page.

. Open *Orders*, and select *Add item*.
. Select *Send*.
// TODO: add the screenshot of the sent order here

For how many items an order may hold, see xref:reference:limits.adoc[].

NOTE: An order you have sent cannot be changed.
```

Its navigation entry is `* xref:orders/place.adoc[Place an order]`. The `//` line is the hidden note: no reader sees it.

## What goes wrong without a word

1. **HTML comments show as text.** The plugin's hidden notes become `//` lines. In the wrong place such a line ends a numbered list, so the new reference below says where it goes.
2. **A Markdown link or table shows as raw text.** The page check fails one.
3. **A comma can cut an image's description short, and an `=` a link's text too**, since both stand in square brackets. The run writes such a text in the form that shows it whole, and the page check fails one that is cut.
4. **Vale, the usual style checker, skips a page its settings do not name**, and reports success.
5. **Antora's build succeeds with a broken link**, and also when it never read the new page, because it was reading another branch or a copy from the server.

## The checks

**No check passes what it never read.** That is the rule behind all three.

**The page check** is new, runs on every AsciiDoc page, and needs no other tool. It fails only what the run wrote:

- a Markdown link, image or table, an HTML comment, raw HTML that a product's text brought in, and a block that is opened and never closed;
- a hidden note that breaks a list;
- a link to a section that has no text of its own, or whose section carries no id;
- a link's text or an image's description that AsciiDoc would cut.

A link target it cannot find, or a `{name}` it does not know, may live in another repository or in the playbook. It reports those and does not fail them. After a failure the run repairs the page once and checks again. If something is left, it asks what to do, as the style check does today.

**The style check** counts a linter, such as Vale, only where that linter covers `.adoc` files. A linter that skipped the page has not checked it, and the report says so.

**The build** runs when `/document` documents a feature, by the command the docs profile records, as today:

- **A broken link must fail it.** `/docs-profile` proposes a command that does this.
- **The run proves that the build read the page.** Words it wrote must be missing from the built site before the build, and there after it. Otherwise the report says that no build is known to cover the page, and the run goes on.
- **A preview server's start is no build.** It only serves what was built last.
- **No run downloads Antora.** Where it is not installed, the run says how a person installs it, and the build counts as not run.

Where the playbook is in another repository, batch 1 has no build, and the report says so.

## One text for both formats

A second copy of every agent and reference would mean making each later fix twice. Converting Markdown cannot extend a page that is already AsciiDoc. So the text stays as it is, and one new reference, `page-formats.md`, gives the AsciiDoc form of each thing a page is made of: title, link, note, table, navigation entry, hidden note and the rest. It is opened for an AsciiDoc page alone.

What a Markdown run loads more is the added paragraphs, each opening with its condition, an `.adoc` page; the plan counts them, in paragraphs and characters. It is shown to be unchanged by a list of each sentence the plan replaces, and by one live run on a Markdown site before each release, its gate table compared with the last one's.

## Decisions you may want to change

- **A section is linked only where its id is written on it**, since a site can change the ids it generates. Most links to a section of an older page therefore become links to the page.
- **The build is stricter than the site's own.** `/docs-profile` proposes the stricter command, and a run asks Antora for the same where no level is set. On a site that already has broken links, the build then fails. **Decided on 25 December 2026:** one that fails on old faults alone, each proved to have stood there before the run, no longer holds the pull request back, and nothing is asked. What cannot be proved old holds it back as before. The build stays as strict.
- **In batch 2, the backlog commands keep their own records on a page in hidden `//` lines**, not in page settings, which a site's templates can publish. Every later page carries them. A yes to question 2 does not settle this.

## Left out

- **Internal pages** on an Antora site (question 5), and **a new Antora site** or its look (question 3).
- **Writing to a version** on a branch other than the default one, or to several versions at once.
- **Writing a diagram** on an AsciiDoc page. Those already there stay as they are.
- **AsciiDoc without Antora**, converting a site from one format to the other, and Antora 2, which ended in 2022.
- **Editing `antora.yml`, a playbook or a UI bundle**, and renaming pages.

## Questions

**Answered on 2026-12-25:** questions 2 to 5 as recommended. Question 1 has no answer yet, so the plan is made as if there were no real site.

1. **Do you, or a user you can ask, have an Antora site to test on?** *Recommended: name one before batch 1 is released.* If no, a small sample site made for this is the only test, and the release notes say that no real site has been tried.
2. **Is batch 1 built alone, with the rest decided after its first use on a real site?** *Recommended: yes.* Nothing in this repository names an Antora user of the plugin. The first real site also decides the order: where its playbook is in another repository, that build check may come before the backlog commands. If no, all 24 tasks are planned at once, and batches 2 and 3 are built on what batch 1 assumed.
3. **Does `/docs-init`, which sets up a new documentation site, stay with MkDocs?** *Recommended: yes.* Someone who picks Antora mostly has a site already. If no, it becomes a fourth batch of about five tasks: the folders, a playbook, a UI bundle, the site's own checks, and a second kind of new site to maintain.
4. **May this repository's CI install Antora, pinned to 3.2.3, and build the sample site?** *Recommended: yes.* It runs on the Node 22 that CI has. The sample site brings a small UI bundle of its own, so CI downloads Antora, with what it depends on, and nothing else. If no, somebody builds the sample site by hand, first for batch 1's first task and then before each release that touches these files. A change in between can break the output unseen.
5. **Only if your answer to question 2 is no: may the plugin refuse to write internal pages on an Antora site?** With a yes there, this waits for batch 2, and you need not answer now. *Recommended: yes.* No Antora setting keeps one folder off the public site. A site needs a component of its own for internal pages, or an extension that only the public playbook loads. So the page's place does not say whether it stays private, and a wrong guess publishes it. If no, the run builds the public site and looks for the page in it before every commit, which is about three tasks more.

**What a yes means.** With question 2 answered yes, a yes to this design approves batch 1 and the direction of batches 2 and 3. Those come back to you for approval, question 5 with them.

---

# For the builder

## The tasks

**Batch 1 — `/document` (11 tasks here, 14 in the plan: the script's build verbs, the joining of the four lanes that are built side by side, and what `/docs-profile` records are tasks of their own)**

1. The sample site: built with Antora 3.2.3 in CI or by hand (question 4), and once by hand with 3.1.15. It has a UI bundle of its own, as a folder. It settles build points 1 to 4 and 7, and shows 6 once. Where a comma or an `=` cuts a text is asked for a link and for an image's description apart. Antora brings its own Asciidoctor.js, and nothing newer is installed beside it.
2. `workflows-core:page-formats`, with its entry in that plugin's `docs/`. Waits for point 3.
3. `adoc-page.py`, part one: the reader of `antora.yml` and playbooks, `form`, `literal` and `built`. `literal` waits for points 1 and 2.
4. `adoc-page.py`, part two: `check`. Its rows on quotes, comment lines and indented blocks wait for points 2, 3 and 4.
5. Finding and planning: `doc-location-finder`, `doc-planner`.
6. Writing, review and repair: `doc-writer`, `doc-reviewer`, `workflows-core:doc-fixer`, and the sentences in `doc-structure-conventions.md` and `source-truth.md`.
7. `/document` in keyed mode: the place question, the brief, partials, screenshots set aside, the navigation entry, the page check, the page-read proof, the report.
8. `/document` in direct mode: the row for Mode B in the table below.
9. Style: `docs-style-checker`, `toolchain-preflight.md` §2, and one sentence in `prose-style-checker`.
10. The profile and the build: `/docs-profile`, the schema, `render-verification.md`, `gate-ledger.md`, and the test for an installed Antora.
11. The user pages, the sweep, and two live runs, one on an Antora site and one on a Markdown site. The sweep takes the four live texts that say the plugin writes Markdown alone (`grep -rn 'Markdown alone' plugins/docs-workflows --include='*.md'`, changelogs aside, at `56cd08ef0`). Two change: `agents/doc-location-finder.md` step 1, where it stays true for a caller that names no format, and `docs/commands/document.md`. Two stay until batch 2: `docs/commands/docs-write.md` and `docs/commands/docs-audit.md`.

**Batch 2 — the backlog commands (9 tasks)**

1. The records and markers: `evidence-contract.md`, `unit-brief.md`, `frontmatter-guidelines.md`; the verbs `records`, `marker` and `slot`; the marker rows of `check`. First the sample site settles build points 8 to 10.
2. Images: the verbs `images` and `place`, beside `/document`'s three image programs and `doc-writer`'s copy program. `/document` then places screenshots.
3. `backlog-lines.py`: page paths and AsciiDoc navigation files.
4. `backlog-run.md`, `finish-and-handoff.md` §6.4 and `/docs-write`, with the refusal of question 5, and the ledger rows of §9 and §10.
5. `/docs-audit --refresh`.
6. `/docs-verify`, with `walkthrough-composer` and `claim-reader`.
7. `/docs-capture`'s image references.
8. `/docs-drift`.
9. The user pages, one line in `/docs-brand`'s refusal naming the UI bundle, and the two live runs: draft, verify and drift on an Antora site, and a Markdown site.

**Batch 3 — the rest (4 tasks)**

1. A program that turns a version's release-note drafts into AsciiDoc. It knows the few forms the drafts use, and stops on anything else, naming the line.
2. `/docs-write` and `/docs-drift` use it for *What's new* pages.
3. A build check for a site whose playbook is elsewhere. The run writes a small playbook in its own temporary folder, for the checked-out component alone, with a UI bundle already on the machine. Antora then logs every link that leaves this checkout as an error, the right ones too. So the run reads the log (`--log-format=json`), fails the page's other errors, and lists its missing targets.
4. `docs-grounding` reads `.adoc` pages. Its test for a documentation folder is `find … -name '*.md'`, and the grounder asks `qmd` first. Find out what `qmd` indexes before the plan. Where it leaves `.adoc` out, an Antora repository takes the keyword search.

**Each task** carries its own docs entry, since `check-docs.sh` fails a reference without one. Batch 1 releases `docs-workflows`, `workflows-core` and `prose-style`: each gets a dated changelog section, and the release gets a bullet in `.claude/rules/plugin-updates-coupling.md`, since an older `workflows-core` lacks the reference. **Where the loader cannot find it, a run that meets an `.adoc` page stops and says which plugin to update.**

## Where `page-formats.md` lives, and who can open it

It is **`plugins/workflows-core/references/page-formats.md`**, cited `workflows-core:page-formats`. The rule is `CLAUDE.md`'s *Internal reference convention*: `${CLAUDE_PLUGIN_ROOT}` resolves to the plugin of the file being read, and a reference crosses a plugin boundary through the loader skill alone. `workflows-core:doc-fixer` repairs AsciiDoc pages, and `workflows-core` depends on no sibling, so a file in `docs-workflows` would be out of its reach. `docs-workflows` already depends on `workflows-core`, so this way round needs no new dependency. `doc-structure-conventions.md`, which the same agents read, lives there for the same reason.

| Reader | How it opens the table |
|---|---|
| `/document`, `doc-planner`, `doc-writer`, `doc-reviewer` | the loader skill, with the preamble `check-docs.sh` check 16 asks for |
| `workflows-core:doc-fixer` | its own plugin's path |
| `doc-location-finder`; in batch 2 `claim-reader`, `walkthrough-composer` and `drift-reader` | they hold no `Skill` tool, so the caller copies the rows they need into the brief |
| `prose-style:prose-style-checker` | not at all: its plugin depends on nothing. Its one sentence stands alone: comment lines, settings lines, code blocks and link targets of an `.adoc` file are not prose |

**How an agent is told.** In keyed mode the brief of the planner, the writer and the reviewer alike carries `page_format: asciidoc` where any of its pages is AsciiDoc, and each page its own `format`, since one run may write both. Each agent has one added paragraph that opens with that condition. In direct mode there is no brief: the command itself loads the table where a file it will edit ends `.adoc`. A brief without the field means Markdown.

**The rows:** page title, description, link to a page, to a section and to the web, navigation entry, note, table, code sample, partial, hidden note, text to show as it stands, a text in square brackets; an image, for the line a person pastes; from batch 2 the records, the marker and the image slot. It opens with the line `# Page formats`, by which a run knows that the loader found it.

**Where a hidden note goes:** directly under a step's text, with no blank line before it, and above any `+`. Never between two steps with a blank line before it, and never between `+` and a code block or a table. A code block, table or image inside a step is attached with a `+` line, never by indenting it: so where a screenshot's note stands under a step, the report gives two lines to paste, `+` and the image's. A deferred screenshot is a hidden note too. As `image::TODO…[]` it would be a missing image, which fails the stricter build.

## The page check, row by row

| It fails, on what the run wrote | Batch |
|---|---|
| an HTML comment, a Markdown link, image or table | 1 |
| a block that is opened and never closed | 1 |
| an indented block under a list step (after build point 4), but not a command behind a `$` prompt, AsciiDoc's own short form; any other line with one blank before it is reported | 1 |
| a `//` line that ends a list or moves a block out of its step | 1 |
| a link to a section of another page with no text of its own: Antora shows the link's target as it is written | 1 |
| a link to a section of a page it can see, where no such id is written and no title there would give it: Antora never checks this. Where a title would, it is reported | 1 |
| a `link:` to a page's own file, `link:orders/cancel.adoc[…]`: a dead link, of which the log says nothing | 1 |
| a text that AsciiDoc would cut, as build point 2 showed. Neither in double quotes nor in `pass:c[…]`, a link's text that holds an `=`: where it follows the first word, where a comma stands in the text too, or where the text opens with a quoted part. Not in double quotes, an image's description where an `=` follows its first word, where a comma stands in it, or where it opens with a quoted part. `[Set key=value]` is whole, and settings written on purpose, `[the shop,window=_blank]`, are right | 1 |
| a form that lets raw HTML through: a `++++` block, and a `+++…+++` or `pass:[…]` that holds a `<` | 1 |
| text directly under the header with no blank line: AsciiDoc reads it as the author's name | 1 |
| a heading, a list, a note or an image directly under a text, which shows as text | 1 |
| a table's row closed by a bar, which adds a cell | 1 |
| a page's own setting below the header, which is lost, and a `pass:c[…]` inside `:description:` or in a code sample, which shows | 1 |
| a link to a page of another component with one `:` for `::` | 1 |
| a marker alone on a line or in a table cell, or touching a web address before it, or `*`, `_`, `#` or a backtick after it | 2 |

| It only reports |
|---|
| a page, image or partial whose target is not in this checkout: another repository may hold it |
| a target that holds a `{name}`, and a `{name}` nothing here defines |
| a link to a section of a page that pulls in text from a file not in this checkout |
| a numbered list that starts at 1 again after what belongs to a step, a paragraph, a code sample, a table, an image or a note, that the run wrote |
| on a page that stood before the run, any failing row on a line the run did not write |

- **A file the run took no copy of** fails nothing, and the report names it, so that a forgotten copy is seen.
- **What the run wrote** is told from a copy of each file, which the run takes in its temporary folder before its first edit, in both modes. No git is needed for that. Should a verb ever need git, it goes through `scripts/git-read.py`.
- **Older names (`page-aliases`) and attachments** count as targets.
- **The writer links only to a target it has found**, and to a section only where its id is written. Otherwise it links to the page.
- **A partial** is a text file and no page: it takes every row but the one on the header. So does a file outside every component, less the rows on targets.
- **After a failure** in either mode: one `doc-fixer` pass, each row handed over in the style checker's shape, with a severity, one more check, then the question the style check asks in that mode. Where the person goes on, the ledger row ends `FAILED`, and in keyed mode the pull request opens as a draft (`finish-and-handoff.md` §3.3, new on `main` since revision 3). The reported lines go to `doc-reviewer` in keyed mode, and are printed in the report in both.

## The build, in detail

- **The level.** Antora's default lets a broken link pass. `/docs-profile` proposes `--log-failure-level=error`, and `--asciidoc-sourcemap` beside it. Where neither the recorded command nor a playbook the run can read sets a level, the run sets `ANTORA_LOG_FAILURE_LEVEL=error` for that call and leaves the command as recorded. The variable outranks the playbook's own key, and an option in the command outranks both. So where the run cannot read the playbook it may lower a stricter level there for that call, and the report says so. It sets `ANTORA_LOG_FORMAT=json` too, so that each error names its file. A broken link's line, and a missing image's, comes with `--asciidoc-sourcemap`, or with `asciidoc.sourcemap` in the playbook, and there is no variable for it: a command recorded without it is left as it is, and names the file alone (build point 11). It proposes nothing stricter: the next level, `warn`, would also fail a site for every placeholder it leaves undefined today.
- **An error in a file the run did not write** goes to no fixer, and the run asks, as today.
- **Whether Antora is here** is tested before the command runs, only in a repository that holds a component, and only for a command whose tool is Antora: `npx docusaurus build` asks for what it asks for today, in every command that reads the preflight. `npx`'s own presence says nothing, since `npx antora` installs into a cache what the project does not hold. So a command that starts with `npx` runs only where the tool it names stands in a `node_modules/.bin/` that the command's folder reaches, and one that starts a container only where its image is already on the machine. Otherwise Antora is the missing tool, whatever lockfile there is or is not, and the question says how a person installs it: `npm i -D -E antora`, in the folder the command runs from. (As built: *the folder that holds the playbook* is that folder only where the command runs there, so for a playbook below the top `/docs-profile` proposes `cd <folder> && npx antora … <playbook>`. Where `package.json` names Antora already, the question gives the project's own install in its place, so that its version stays. A copy installed for the whole machine counts as here, since `npx` runs it.)
- **The page-read proof** (`built`) is a difference the run made: words it added are absent, then there, or words it removed are there, then absent. They are looked for in the page's own file of the site alone, which has to be written since; and in every doubt nothing is proved. It looks in the folder the profile's `builds[].out` names, else the playbook's output folder, else `build/site`. Where no words tell the two builds apart, the build is unproven. A build proved once in a run stays proved for a later one of the same command on the same branch where the run wrote nothing new since, as long as that one wrote the page's file again and the words still show there. `render-verification.md` already calls a server's start a "build proof", so no text uses that name for this one.
- **Unproven** is `DEGRADED`, a meaning that row gains in `gate-ledger.md` §2, its reason in `not_run`: a remote copy, a `branches` value that does not match the branch the run stands on, or `worktrees: false`. Under Antora 3.1 a linked git worktree fails the build itself, exit 1 (build point 7). In batch 2, `gate-ledger.md` §9 moves a unit only on `RAN` or `NOT_APPLICABLE`, and many sites would never prove a build. **Whether a unit moves at `DEGRADED` is asked of the maintainer then.**
- **What the build runs** is what the playbook names, its extensions' JavaScript and its remote sources among them. `/docs-profile` says so, once, beside the command it proposes, and proposes none with `--fetch`. A playbook's own path goes into that command only where it is in the class of a folder's name: the command is recorded, and run by every later run. (As built it stands there with no quotes. `/docs-write` and `/docs-verify` stop at a recorded command that holds a `'`, and the class holds nothing that a shell reads.)
- **The web address** of a page depends on the playbook. Where the run cannot read it, the address is called likely.
- **Offline**, Antora runs once its UI bundle and sources are on the machine. No call passes `--fetch`.
- **Versions.** Antora 3.2 (Node 20, 22, 24 or 26) and 3.1 (Node 16 or later) are supported. On 3.1 a component needs its `modules/` folder. For Antora 2, `/docs-profile` says that it is not supported and proposes no build.

## The script

**It follows no link** at or below the repository's top, for the reason `workflows-core:read-only-repos` §10 gives, new on `main` since revision 3: a page, an `antora.yml` or a playbook reached through one reads as "cannot tell". **Nor does it leave the repository**: a `nav:` entry, an include, a path or an output folder that is absolute, holds `..` or resolves outside is refused, neither read nor written. **`adoc-page.py`** is the one reader of an AsciiDoc page. The programs inside the commands that read Markdown are not edited: for an AsciiDoc page the command runs the script in their place, with the same exit codes. `backlog-lines.py` and `drift-compare.py` are edited in batch 2, and call it.

| Verb | Does | Batch |
|---|---|---|
| `form` | from a path: format, component root, component, module, whether a build publishes a page there and which path would do; the version, or that the playbook or the branch's name gives it; the navigation files; the web address | 1 |
| `literal` | writes a text so that AsciiDoc shows every character: as it stands where each of its signs is one the script's list knows to be harmless in its place (`config/shop.json`, `Customer & site`), else, in a line, `pass:c[…]`, with each `]` written `\]`; in square brackets, the form build points 1 and 2 showed: a link's text as it is where the same list leaves it, a double quote besides; in double quotes where it holds an `=` and no `"`; in `pass:c[…]` where it holds more than that, a last `^` too; an image's description in double quotes where it holds a comma or an `=`, or opens with a quote mark, and a backslash before what would become a typographic sign there; `{name}` as `\{name}`; in a table cell, the form of a line with a backslash before each bar in it | 1 |
| `built` | the page-read proof | 1 |
| `check` | the page check | 1, marker rows in 2 |
| `records`, `marker`, `slot` | the `docs-meta` lines, held unchanged by an agent; the marker test and its removal; an image slot's state | 2 |
| `images`, `place` | every image reference of a page; where a new image goes in its module, and how the page names it | 2 |

**Its reader of `antora.yml` and playbooks is our own**, since no script here loads a YAML library. It reads `name`, `version` and `nav` from the first; `output.dir`, `runtime.log.failure_level`, and each content source's `url`, `branches`, `start_path`, `start_paths` and `worktrees`, and whether `antora.extensions` is set, from the second. On any form it does not know it answers "cannot tell", and the caller treats that as unread.

**Both layouts.** Pages lie under `modules/<module>/pages/`, or, since Antora 3.2, under `pages/` beside `antora.yml` where the root has no `modules/`. A name that opens with `_` or `.` is not published, so no page is placed under one, and none is proposed beside it: somebody kept that folder private.

## Where Markdown is assumed today

*Read* in the plugin at `5eb3814d7`, and batch 1's files again at `56cd08ef0`, by searching the large files and not by reading them whole. Each task searches its own files again. Ten commands, ten agents and 21 references name Markdown or frontmatter (`grep -rlE '[Ff]rontmatter|[Mm]arkdown'` over `commands`, `agents` and `references` of `plugins/docs-workflows`).

| Where | What it assumes | What it becomes | Batch |
|---|---|---|---|
| `doc-location-finder`, steps 1 and 2 | pages are `.md` files with YAML frontmatter | also indexes a component's pages, by title and `:description:`, and proposes only places a build publishes; writes Markdown alone where its caller names no format, as `/docs-write` does until batch 2 | 1 |
| `doc-planner`, steps 3, 4, 5 and 7 | frontmatter, `_snippets/`, sibling `.md` pages, links by path | header settings, partials, sibling `.adoc` pages, Antora's targets | 1 |
| `doc-writer`, steps 1 to 7 | frontmatter, snippets, Markdown links and images, HTML comments | the AsciiDoc form of each; reuses a partial, writes none, edits one only where the page it extends pulls it in; a screenshot for a component becomes a hidden note | 1 |
| `doc-reviewer`: structure, frontmatter, snippet and screenshot rows | the same | the same, with the page check's result as evidence | 1 |
| `document.md` Phase 5.5, the typed place | any path is taken | rule 3 of *How the format is chosen*: one question, *Write it at `<the right path>`*, *Another place*, *Leave this page out* | 1 |
| `document.md` Phase 6.3, *What the checks read* | a page ends in `.md`, `.mdx` or `.markdown` | a page is what `form` calls one; a navigation file and a partial are text files, and each edited partial goes to the style check by its own name, since Vale does not follow `include::` | 1 |
| `document.md` Mode B, Phases 2A, 3 and 3.5 | the validation list names Markdown links and frontmatter; the command writes, with no brief, no reviewer and no build | for an `.adoc` target the command loads the table; the page check runs after Phase 3, and its reported lines are printed; an existing file is edited where it stands, partials and navigation files too; a new page takes the question above | 1 |
| `document.md` Phases 5.6 and 5.7, `doc-writer` step 5 | three programs find, place and replace Markdown images | in batch 1 a screenshot for a component is listed, its file left where it lies, with the place it goes to and the line to paste, and an image already on the page stays; in batch 2 the verbs `images` and `place` | 1, then 2 |
| `docs-style-checker`, steps 1 to 3; `toolchain-preflight.md` §2 | a linter that returns parseable output has read the file | Vale counts only where a section of the configuration it reads matches the file and names a style, read from that file by the agent; where that cannot be told, it does not count. (`vale ls-config` would say the same, but no Vale is here to show its form.) step 2's script only where its text runs Vale and that holds; any other script is `failed`, `not run: <script> reads no .adoc`; Markdown linters are passed over; before 3.28.0 Vale also needs `asciidoctor`, whose absence the rung reports with Vale's own reason, since the preflight runs before a target is known; what a rung that does not count found is kept | 1 |
| `render-verification.md` §1, §2 and §5; `gate-ledger.md` §4, `build_check` | a server compiles what it serves, and a build that exits 0 read the page | for a component's space no server stands in for a build: no build command is `NOT_APPLICABLE`, a missing tool `UNAVAILABLE`; the smoke check runs only after a proven build, else each page goes to the manual table | 1 |
| `render-verification.md` §3 | a web address follows the path | Antora's form | 1 |
| `gate-ledger.md` §4, and §9 and §10 | the registered gates | one row more, `page_form_check`, precondition an `.adoc` page or partial written, else `NOT_APPLICABLE`; direct mode registers four gates; §9 and §10 gain it in batch 2 | 1, then 2 |
| `finish-and-handoff.md` §3.3, and `document.md` Phase 8.5 | what holds a pull request back: a BLOCKER left open, a `build_check` or `render_smoke_check` that ends `FAILED`, or a gap | a `page_form_check` that ends `FAILED` too, its fact `the page check fails: <row> in <file>, line <n>`; an unproven build holds nothing back, since it found nothing, and the body names it | 1 |
| `toolchain-preflight.md` §2 and §3 | a command's tool is its first word | in a repository that holds a component, the test for an installed Antora, above | 1 |
| `docs-profile.md` Phases 2 and 3 | `modules/` is the content root, and images are looked for in Markdown pages | records, in fields the schema has, one `spaces[]` entry for each component and the build and preview commands; prints the name, version and image folders, and records none of them; `images.root` is not used for a component | 1 |
| `anchor-conventions.md` | a link is a relative `.md` path; a section is found by its generated id | an Antora target; only a section with an id written on it | 1 |
| `workflows-core`: `doc-fixer`, `doc-structure-conventions.md` §1, `source-truth.md` §7.6 | frontmatter and HTML comments | one added sentence each | 1 |
| `evidence-contract.md` §3, `unit-brief.md` §3 and §4, `frontmatter-guidelines.md` | marker, slot and records in Markdown form | named elements, each with two forms | 2 |
| `backlog-run.md` §3, §6, §10 and §11 | a page path ends in `.md`; `unit:` opens a line; the marker test; an image path relative to the page | both endings; `// unit:` too; the script; Antora's target | 2 |
| `finish-and-handoff.md` §6.4 | removes the `unit:` frontmatter line of a page that did not commit | the `// unit:` line of the `docs-meta` lines, through the script | 2 |
| `docs-write.md` Phase 1, test 6 | an internal page is safe where the profile records an internal build | refuses an internal AsciiDoc page whatever builds are recorded, since two playbooks alone keep nothing private | 2 |
| `docs-write.md` Phase 2, the navigation files | fixed names, or a config's `nav:` key | the files `antora.yml` lists under `nav:`, whatever their names; one line, `* xref:<target>[<title>]`, with nothing else in the item | 2 |
| `docs-verify.md`: the image-slot, frontmatter and marker programs | a full Markdown reader, about 215 lines of it for image slots | the script, for an `.adoc` page | 2 |
| `backlog-lines.py` | page paths end in `.md`; navigation files are YAML, JSON or Markdown | `.adoc` pages and AsciiDoc lists | 2 |
| `drift-compare.py`, `drift-reader` | frontmatter between two `---` lines; Markdown images | the header and the `docs-meta` lines; `image::` | 2 |
| `backlog-lines.py release-page`, `drift-compare.py reassemble` | a *What's new* page is the drafts' own bytes | the drafts, converted by a program | 3 |
| `workflows-core:docs-grounding`, `docs-grounder` | looks at `.md` files alone | reads `.adoc` too | 3 |

**The content root of a component** is the component's root, in both layouts. The commit scan then takes its navigation files, images, partials, examples and attachments as documentation, with no change to `key-discovery.md`. **One exception:** where that root is the repository's top level, the content root would be `.`, the whole repository, which switches the scan's path rule off (`key-discovery.md` §1). There the profile records `modules`, as today, or `pages` in the other layout. In that second case `/docs-profile` names the folders beside `pages/` for the operator to add to `documentation_paths`.

**The frontmatter reminder hook and the `docs-frontmatter` skill** need nothing: they serve Markdown pages, and pass an `.adoc` page by.

**Seen by running it.** On a scratch Antora repository, today's navigation test refuses an `.adoc` page (`--page is outside the page-path class`), the marker test finds no frontmatter, and the search for `unit:` finds no page. With `// ` allowed before `unit:`, the search finds it.

## Batch 2: a page `/docs-write` drafts

A `/document` page has none of the `docs-meta` lines, the warning line or the slot line.

```adoc
= Place an order
:description: Place an order for one or more items, and see what happens after you send it.
// docs-meta:
// type: how-to
// audience: user
// visibility: public
// review_by: "2027-03-24"
// evidence:
//   - { kind: code, repo: example-webapp, path: src/orders/new.tsx, ref: 3f6c2a7 }
// unit: "U-014"

WARNING: [NEEDS CLARIFICATION: this page was drafted from the product's code and specifications and has not been checked against the product itself.]

. Open *Orders*, and select *Add item*.
. Select *Send*. For the limits, see xref:reference:limits.adoc#quotas[Order limits].

// docs-image-slot: step-1
image::U-014/step-1.png[The empty order form]

NOTE: An order you have sent cannot be changed.
```

**The records stand in comment lines** because they are then, with the `// ` taken off, the text the scripts read today, and because `evidence` is a list of entries with several fields. A page setting such as `:page-evidence:` holds that badly and is handed to the site's templates. YAML at the top of a page works only where the site turns it on. The price: a site's own template cannot show `review_by`. An empty line among them is written `//`, and a blank line follows them.

**Two more traps belong to the marker,** `[NEEDS CLARIFICATION: …]`:

- **Alone on a line it disappears**, also inside a paragraph, since AsciiDoc takes such a line for settings, and an unchecked page then looks checked. So the page-level marker follows `WARNING: `, which shows it as a warning box, and any other that would stand alone follows `{empty}`, which prints nothing.
- **Touching its neighbour it disappears too.** After a web address it becomes the link's text, and before `*bold*`, `_italic_`, `#mark#` or a code word it becomes that word's style. A space on each side prevents both.

Inside a step, an image is written as `+`, then the slot line, then `image::` (build point 9).

## What only a build settles

| # | Open point | What the design assumes | Built, 2026-12-25 | If it is otherwise | Waits for it |
|---|---|---|---|---|---|
| 1 | `pass:c[…]` on a text that ends in a backslash, and inside a description, a link text and an image's description | it shows the text as it stands | In a line `pass:c[…]` shows every character; a last backslash breaks it, and `pass:c[C:\temp]{backslash}` shows it. `\{name}` shows `{name}` in every place. In a link's text `pass:c[…]` shows any text, with each `]` written `\]`; one that ends in a backslash broke every form tried by hand but `&#92;`, and no case holds that. In an image's description it shows itself (`p1-*`, `p2-all`) | `literal` gets another form there, or refuses the text | batch 1, task 3 |
| 2 | A comma alone, an `=` alone, and both, in the text of an `xref:`, of a web address and of a navigation entry, and in an image's description, with and without double quotes | nothing, save that an image's description is cut at a comma. pandoc shows a link's text with a comma whole, and prints the quote marks of a quoted one | **A comma alone cuts no link's text.** An `=` does where it follows the text's first word, and a comma or an opening quoted part does where the text also holds an `=`; `[Set key=value]` is whole. Double quotes show a cut text whole, and **where the text holds no `=` they show as quote marks**. All three kinds of link alike, save that a `^` at the end of a web address's text is lost, in double quotes too. An image's description is cut by a comma, by an `=` after its first word, and after an opening quoted part (`"Send" button`), and is whole in double quotes. A double quote further on cuts neither (`p2-*`) | the row and `literal` follow what the build shows, for each place apart | batch 1, tasks 3 and 4 |
| 3 | A `//` line above a `+` that a code block follows; an image under a `+` | each stays in its step | As assumed (`p3-*`). With no `+`, the image's line shows as text | the note, or the image's line, goes outside the list | batch 1, tasks 2 and 4 |
| 4 | An indented block under a step, and a Markdown table | the one becomes literal text, the other shows as text | As assumed (`p4-*`) | the check drops that row | batch 1, task 4 |
| 5 | Whether `ANTORA_LOG_FAILURE_LEVEL` outranks the playbook's own key | **settled by the documentation: it does**, and the command's option outranks the variable | The variable outranks the key: exit 2 over a key of `fatal` (`f-broken-link`) | | nothing |
| 6 | `npx antora` where a copy is installed in the folder | **settled by the documentation**: it installs only what is missing from the project. The sample site shows it once, with the network off | As assumed, also from a folder below; without a copy, or where another version is asked for, exit 1 (`p6-npx`, by hand) | the run calls the installed copy only where the profile names it by its path | nothing |
| 7 | The site built from a linked git worktree, on 3.1.15 and 3.2.3 | 3.2.3 builds it, 3.1.15 does not | As assumed, but 3.1.15 is not silent there: it exits 1, *Local content source must be a git repository*, and builds nothing (`p7-worktree`; 3.1.15 by hand) | the reasons the proof names change | nothing |
| 8 | A marker alone in a table cell of the `a` style | it disappears | Not asked yet | the check drops that case | batch 2, task 1 |
| 9 | An image under `+` and a slot line | it stays in its step | Not asked yet | the slot line goes above the `+` | batch 2, tasks 1 and 2 |
| 10 | YAML frontmatter on a page, with and without `skip-front-matter` | it breaks the page where the site has not turned that on | Not asked yet | the user page's wording alone | nothing |
| 11 | What the log says of a broken link under `ANTORA_LOG_FORMAT=json` | an object with `level`, `msg`, `file.path` and `file.line` | **Otherwise: no `file.line`** (`f-log`). With the option `--asciidoc-sourcemap` the line is there (`f-log-sourcemap`); no variable sets it, only that option or the playbook's `asciidoc.sourcemap`. A broken link in a partial is logged under the page that includes it, and with the option under the partial, but for the partial's last paragraph (`f-log-partial`). A failed build can also say nothing: its log silent, in a file, or written for people (`f-log-off`) | **Answered by the maintainer on 2026-12-25:** `/docs-profile` proposes that option too, and a recorded command without it names the file alone | batch 1, tasks 10 and 11 of the plan |
| 12 | What the checks stand on besides: a page not committed, a build of another branch, a page outside `pages/`, the layout with no `modules/`, a link to a section that is not there, and one with no text | as *Each fact* has it, facts 4, 4a, 6, 6a and 8 | As assumed (the other `f-*`). A link with no text shows its target as it is written, `reference:limits.adoc#quotas`, where the section stands on another page, and the section's title where it stands on the same one | the maintainer decides | batch 1, tasks 3 to 5 of the plan |

## Risks

| Risk | Answer |
|---|---|
| An open point turns out otherwise | the sample site is the first task, and the table above says what changes |
| An agent slips back into Markdown | the page check looks for exactly that |
| A Markdown run changes | every added paragraph opens with its condition, an `.adoc` page; the plan lists each sentence it replaces; the finder writes Markdown alone where its caller names no format; one live run on a Markdown site before each release, its gate table compared with the last one's; a program that reads the diff, and refuses an added paragraph without its condition and a replaced sentence that is not on the plan's list; every brief of a Markdown run written out by the old text and the new, and compared; in batch 2 the two shared scripts still pass every Markdown case of their self-tests |
| A site already has broken links, so the stricter build fails | where each error is proved old, the run goes on, names them and opens an ordinary pull request; else an error in a file the run did not write goes to no fixer, and the run asks |
| Our reader misreads an `antora.yml` | it answers "cannot tell" on any form it does not know |

## Each fact, its verdict and its source

Checked on 2026-12-24 against the official documentation and public source. Nothing was installed or run that day; a verdict that names a build point as built rests on the sample site, 2026-12-25. *Doc* means that a documentation page says it, *source* that the code was quoted, *inferred* that it was worked out from the source. I also ran facts 1, 1a, 5 and 20, and both sample pages, through pandoc 3.12.1, a second reader of AsciiDoc. It agreed in all but one: it breaks an image under `+` and a slot line, which the source says works (build point 9).

| # | Fact, as the design uses it | Verdict | Source |
|---|---|---|---|
| 1 | A line that opens with `[` and ends with `]` is taken for settings, also inside a paragraph; `{empty}` or `WARNING: ` before it prevents that | Confirmed, doc and source | [paragraphs](https://docs.asciidoctor.org/asciidoc/latest/blocks/paragraphs/), [element attributes](https://docs.asciidoctor.org/asciidoc/latest/attributes/element-attributes/), [rx.rb](https://raw.githubusercontent.com/asciidoctor/asciidoctor/v2.0.x/lib/asciidoctor/rx.rb), [parser.rb](https://raw.githubusercontent.com/asciidoctor/asciidoctor/v2.0.x/lib/asciidoctor/parser.rb) |
| 1a | A marker directly before `*`, `_`, `#` or a backtick becomes that word's style | New, source | [asciidoctor.rb](https://raw.githubusercontent.com/asciidoctor/asciidoctor/v2.0.x/lib/asciidoctor.rb) |
| 1b | A marker alone in an `a` cell disappears | Inferred; build point 8 | parser.rb, as in 1 |
| 2 | Comment lines may stand in the header; a blank line must follow the last one | Confirmed, doc and source; the blank line is new | [comments](https://docs.asciidoctor.org/asciidoc/latest/comments/), [header](https://docs.asciidoctor.org/asciidoc/latest/document/header/) |
| 3 | YAML frontmatter is skipped only where the site sets `skip-front-matter`; Antora does not set it | Open in part; build point 10 | [skip-front-matter](https://docs.asciidoctor.org/asciidoctor/latest/html-backend/skip-front-matter/), [Antora's defaults](https://gitlab.com/antora/antora/-/raw/main/packages/asciidoc-loader/lib/config/resolve-asciidoc-config.js) |
| 4 | Pages are `.adoc` alone, under `modules/<module>/pages/`; names opening with `_` or `.` are not published | Confirmed, source | [classify-content.js](https://gitlab.com/antora/antora/-/raw/main/packages/content-classifier/lib/classify-content.js), [standard directories](https://docs.antora.org/antora/latest/standard-directories/) |
| 4a | `modules/` is always there | **Wrong**: since 3.2.0 the root may hold `pages/` itself. Corrected | [what's new](https://docs.antora.org/antora/latest/whats-new/) |
| 4b | Navigation files are named `nav.adoc` | **Wrong**: `nav:` in `antora.yml` names them, at any place. Corrected | [register navigation files](https://docs.antora.org/antora/latest/navigation/register-navigation-files/), [files and lists](https://docs.antora.org/antora/latest/navigation/files-and-lists/) |
| 5 | Where a comment line ends a list or moves a block | Confirmed, source; a comment above a `+` stays in its step, built (build point 3) | [separating lists](https://docs.asciidoctor.org/asciidoc/latest/lists/separating/), parser.rb |
| 6 | The forms of a target; an empty link text takes the page's title, but not for a link to a section | Confirmed, doc | [xref](https://docs.antora.org/antora/latest/page/xref/), [link content](https://docs.antora.org/antora/latest/page/link-content/), [images](https://docs.antora.org/antora/latest/page/image-resource-id-examples/), [partials](https://docs.antora.org/antora/latest/page/include-a-partial/) |
| 6a | Antora never checks the section a link names | Confirmed, source | [html5.js](https://gitlab.com/antora/antora/-/raw/main/packages/asciidoc-loader/lib/converter/html5.js) |
| 6b | An older name in `page-aliases` is a target too | New, doc | [page aliases](https://docs.antora.org/antora/latest/page/page-aliases/) |
| 7 | `--log-failure-level=error`, or `ANTORA_LOG_FAILURE_LEVEL`, fails the build on a missing target, from 3.0; the default does not; test for an exit that is not 0, since 3.2 exits 2; the option outranks the variable, and the variable the playbook's key | Confirmed, doc (the order read on 2026-12-25) | [failure level](https://docs.antora.org/antora/latest/playbook/runtime-log-failure-level/), [log format](https://docs.antora.org/antora/latest/playbook/runtime-log-format/), [environment variables](https://docs.antora.org/antora/latest/playbook/environment-variables/) |
| 8 | Antora builds uncommitted files | Confirmed, doc, **with three conditions**: a local source, a `branches` value that matches the branch checked out, and `worktrees` not `false`. Corrected by the page-read proof | [author mode](https://docs.antora.org/antora/latest/playbook/author-mode/), [content source](https://docs.antora.org/antora/latest/playbook/content-source-url/) |
| 8a | It builds a linked git worktree | **Wrong in part**: confirmed from 3.2.0; 3.1.15 exits 1 there and builds nothing, built (build point 7) | [worktrees](https://docs.antora.org/antora/latest/playbook/content-worktrees/) |
| 9 | A UI bundle may be a local folder, and needs `layouts/default.hbs` alone; bundles and sources are kept for offline use | Confirmed, doc; never pass `--fetch` offline | [UI bundle](https://docs.antora.org/antora/latest/playbook/ui-bundle-url/), [cache](https://docs.antora.org/antora/latest/playbook/runtime-cache-dir/) |
| 10 | A page's web address follows component, version, module and path; the playbook sets its style and may replace the version | Confirmed, doc and source | [URLs](https://docs.antora.org/antora/latest/how-antora-builds-urls/), [styles](https://docs.antora.org/antora/latest/playbook/urls-html-extension-style/) |
| 11 | A site can change how section ids are generated; an id written above the title wins | Confirmed, doc | [auto ids](https://docs.asciidoctor.org/asciidoc/latest/sections/auto-ids/), [custom ids](https://docs.asciidoctor.org/asciidoc/latest/sections/custom-ids/) |
| 12 | Vale needs Asciidoctor for `.adoc` | **Wrong from 3.28.0**, right before it. Corrected | [Vale on AsciiDoc](https://docs.vale.sh/formats/asciidoc), [3.28.0](https://github.com/vale-cli/vale/releases/tag/v3.28.0) |
| 12a | Vale skips a file no section matches, exits 0, and its JSON output does not show it; it does not follow `include::` | Confirmed, source | [lint.go](https://raw.githubusercontent.com/vale-cli/vale/v3/internal/lint/lint.go) |
| 13 | An undefined `{name}` stays in the text, and Antora warns; `pass:c[…]` shows a text as it stands | Confirmed, doc; its limits built (build point 1) | [unresolved references](https://docs.asciidoctor.org/asciidoc/latest/attributes/unresolved-references/), [intrinsic attributes](https://docs.antora.org/antora/latest/page/intrinsic-attributes/), [pass macro](https://docs.asciidoctor.org/asciidoc/latest/pass/pass-macro/) |
| 14 | Antora has no preview server; its documentation opens the built files, or serves them with `npx http-server` | Confirmed, doc; `/docs-profile` records that command only where the site already uses it, since `npx` may download | [preview](https://docs.antora.org/antora/latest/preview-site/) |
| 15 | No setting leaves one folder out of one of two builds | Confirmed, doc | [start paths](https://docs.antora.org/antora/latest/playbook/content-source-start-paths/) |
| 15a | So internal pages need a component of their own | **Wrong**: an extension in one playbook does it too. Question 5 corrected | [extension use cases](https://docs.antora.org/antora/latest/extend/extension-use-cases/) |
| 16 | Antora 3.2.3 is current and supports Node 20, 22, 24 and 26; 3.1.15 is the last 3.1 found, on Node 16 or later; Antora 2 ended on 2022-02-25; Antora brings Asciidoctor.js 2.2 and does not take 4 | Confirmed, doc | [release schedule](https://docs.antora.org/antora/latest/project/release-schedule/), [npm](https://registry.npmjs.org/antora/latest), [upgrade](https://docs.antora.org/antora/latest/install/upgrade-antora/) |
| 17 | A component is one folder | **Wrong**: several folders or repositories may share its name and version, and one of them holds `nav`. The page check now reports a missing target | [distributed components](https://docs.antora.org/antora/latest/distributed-component-version/) |
| 18 | Versions are branches, and `antora.yml` names the version | **Wrong in part**: also tags and folders; `version` may be absent, `true` or a map from branch names. Corrected | [versioning methods](https://docs.antora.org/antora/latest/content-source-versioning-methods/), [version key](https://docs.antora.org/antora/latest/component-version-key/) |
| 19 | A diagram service on the web cannot run offline | **Wrong in part**: by default the build does not call it, and each reader's browser does. Corrected | [Kroki configuration](https://docs.asciidoctor.org/kroki-extension/latest/configuration/) |
| 20 | HTML comments show as text; a Markdown link stays raw, its web address a live link; square brackets directly after a web address become its text | Confirmed, doc and source | [special characters](https://docs.asciidoctor.org/asciidoc/latest/subs/special-characters/), [URL macro](https://docs.asciidoctor.org/asciidoc/latest/macros/url-macro/) |
| 21 | Settings whose names start with `page-` are handed to the site's templates | Confirmed, doc | [page attributes](https://docs.antora.org/antora/latest/page/page-attributes/) |
| 22 | A link's text that holds a comma or `=` can be read as settings, unless it stands in double quotes | **Wrong for a comma alone**; right for an `=` after the text's first word, and for a comma where the text also holds an `=`; `[Set key=value]` is whole. An image's description is cut by a comma alone too: built (build point 2) | [link macro](https://docs.asciidoctor.org/asciidoc/latest/macros/link-macro-attribute-parsing/) |
| 23 | An indented block under a step becomes literal text, and a Markdown table shows as text | Confirmed, built (build point 4) | the sample site, `p4-*` |
| 24 | `npm i -D -E antora` installs Antora for one project; `npx antora` installs into a cache what the project does not hold | Confirmed, doc (read on 2026-12-25) | [install](https://docs.antora.org/antora/latest/install/install-antora/) |
