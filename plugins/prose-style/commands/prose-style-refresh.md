---
name: prose-style-refresh
description: >
  Refreshes your organization's prose style overlay from the source you configured —
  a set of style-guide URLs, a git repository, or a local directory. Distils the
  source into the plugin's eight reference-file structure and writes the result into
  your overlay directory. Never modifies the shipped vendor-neutral baseline, and
  carries no hardcoded style-guide URL.
allowed-tools: Read Write Edit WebFetch Bash Glob Grep Skill
disable-model-invocation: true
---

# Refresh the prose style overlay

Regenerates the overlay rules from **your** configured style-guide source. The plugin
ships no vendor's style guide and this command fetches from no fixed site: the source
is whatever your `source.yml` declares, or whatever you pass on the command line.

## Arguments

| Argument | Example | Behaviour |
|---|---|---|
| *(none)* | `/prose-style-refresh` | Uses the configured `source.yml` |
| `--source <url>` | `--source https://style.example.com/docs` | One-off web source; may be repeated |
| `--from <path>` | `--from ~/company-style-guide/` | One-off local directory or file source |
| `--rules <path>` | `--rules ~/style/rules` | Write to this overlay directory instead of the discovered one |
| `--dry-run` | `--dry-run` | Report what would change; write nothing |

## Procedure

### 0. Resolve the baseline directory

Invoke the `prose-style-rules` skill (Skill tool, `skill: "prose-style:prose-style-rules"`), which states where the shipped baseline lives, and take from it the absolute path of the shipped baseline directory — the one holding `terminology.md`, `word-list.md`, and the other six reference files. The path is taken from the skill rather than restated here because the skill states it together with the rule that nothing writes into it, and this command — the one that writes overlays — is the one that has to honour that rule.

Everything below calls that resolved path **`<baseline>`**. It is a read-only input to
this command: the structure to map onto, and the one path that must never be written to.

### 1. Resolve the overlay directory (the write target)

Take the FIRST that resolves:

1. `--rules <path>`, when given.
2. `<repo-root>/.prose-style/rules/` — `<repo-root>` from
   `git rev-parse --show-toplevel`, falling back to the working directory.
3. `$PROSE_STYLE_PATH`.

If none exists yet, tell the user which path you would create — default
`<repo-root>/.prose-style/rules/` — and ask for confirmation before creating it. Do not
create a directory tree unasked. Under `--dry-run`, name the path and go on, asking nothing.

**Where the second is taken and `.prose-style`, or `rules` in it, is a symbolic link** — `test -L` succeeds
on `'<repo-root>/.prose-style'` or on `'<repo-root>/.prose-style/rules'`, whether or not anything stands
behind it — say where it leads, as
`python3 -I -X utf8 -c 'import os, sys; print(ascii(os.path.realpath(sys.argv[1])))' '<repo-root>/.prose-style/rules'`
prints, before anything there is read or written, since whoever can commit to the repository chose that
place. Then ask, `choices: ["Stop (Recommended)", "Go on — the link is mine"]`. *Stop* ends the run with
nothing read there and nothing written. Under `--dry-run`, say where it leads and end the run, asking nothing.

**The shipped baseline at `<baseline>` is never a write target.**
It is the vendor-neutral fallback, it is reinstalled with the plugin, and anything
written there is lost on the next update. Refuse a `--rules` path that resolves inside
`<baseline>` or its parent plugin directory, and say why.

### 2. Resolve the source

Take the FIRST that resolves:

1. `--source` / `--from` arguments, when given.
2. `<overlay directory>/source.yml`.

If neither resolves, do not guess a URL. Ask the user:

> "This plugin has no built-in style-guide source. Where should the rules come from —
> a set of URLs, a git repository, or a local directory?"

Then, except under `--dry-run`, offer to write their answer to `<overlay directory>/source.yml` so
the next refresh needs no arguments.

#### `source.yml` schema

```yaml
# Where your style guide lives. Exactly one `kind` per source entry.
sources:
  - kind: web                    # fetch pages over HTTP
    pages:
      terminology:      ["https://style.example.com/terms", "https://style.example.com/trademarks"]
      word-list:        ["https://style.example.com/word-list"]
      voice-and-tone:   ["https://style.example.com/voice"]
      grammar:          ["https://style.example.com/grammar"]
      formatting:       ["https://style.example.com/numbers", "https://style.example.com/punctuation"]
      ui-interactions:  ["https://style.example.com/ui"]
      accessibility:    ["https://style.example.com/inclusive-language"]
      top-10-tips:      ["https://style.example.com/tips"]

  - kind: git                    # clone or pull a repo of style docs
    repo: git@github.example.com:org/style-guide.git
    ref: main
    path: docs/style             # subdirectory within the repo

  - kind: local                  # read a directory or a single file already on disk
    path: ~/company-style-guide/

# Optional. Defaults to all eight when omitted.
targets: [terminology, word-list, voice-and-tone, grammar, formatting,
          ui-interactions, accessibility, top-10-tips]

# Optional. `layer` (default) keeps the baseline underneath each generated file;
# `replace` writes the `<!-- prose-style: replace -->` marker into every generated file
# so it supersedes the baseline outright.
mode: layer
```

Multiple `sources` entries are read in order and merged; a later entry wins on conflict.

### 3. Fetch

- **web** — fetch each URL with `WebFetch`, asking for every rule and example on the page, word for
  word. Where the result says that the page goes on, fetch it again with the `offset` it gives, until
  the page ends. A URL that fails is reported and skipped; it never aborts the run.
- **git** — clone into a temporary directory, or `git -C '<clone>' pull --ff-only` if it
  is already there, then read from `path`. Never write into the source repository.
- **local** — read the directory or file directly. Read-only; never modify the source.

If every source fails, report the failure and leave the existing overlay unchanged.
Exit without writing.

### 4. Distil into the reference structure

**Generate a target only where every source of it was read whole and at least one of them states a rule
for it.** A page listed in `source.yml` is a source of the target it is listed under; every other source —
git, local, `--source`, `--from` — is a source of every target. Leave the file of a target you do not
generate as it stands, under either `mode`, and create none.

For each target you generate:

- Read the **existing overlay file** if there is one, to see the current structure and
  what has already been captured.
- Read the corresponding **baseline** file under `<baseline>` to see
  the section headings and table shapes the checker expects.
- Map the fetched content onto that structure: same file name, same heading levels, same
  `✅` / `❌` table shape. `terminology.md` and `word-list.md` have documented entry
  schemas at the end of their baseline files — follow them exactly, because the checker
  reads those tables structurally.
- **Distil, never transcribe.** Turn prose guidance into concrete, checkable rules with
  examples. A rule a checker cannot test against a line of text does not belong in the
  output.
- **Write only what the source actually says.** Never carry a rule over from the
  baseline into the overlay, and never invent one to fill a section. An empty section is
  correct when the source is silent — under `mode: layer` the baseline still covers it underneath.
  What only the existing overlay file holds is step 5's to settle.
- When `mode: replace`, put `<!-- prose-style: replace -->` on the first line of each
  generated file.
- Preserve any `## Allowed` entry already present in the overlay file unless the
  source contradicts it; those are deliberate local exceptions.

### 5. Write

**What the user added is theirs to drop, never this run's.** Compare each generated file with the overlay
file it would replace, and list by file what the old one holds and the new one does not: each rule, each
term, each `## Allowed` entry, each note and, unless `mode: replace` is set, a `replace` marker on the
first line. A rule or a term that the sources state in another form is changed, not lost, and is not
listed — but what only the old form holds, and nothing in the new one takes the place of, is: a
`Severity`, a further ❌ form, an exception, a condition or a note.

**What the user chose to keep once is not asked about again.** `<overlay directory>/kept.yml` records it,
beside the rules and read by this command alone:

```yaml
kept:
  - file: terminology.md
    rule: |-            # the whole entry as the file holds it, word for word
      | workspace | tenant, org | One workspace per customer environment |
    source: |-          # what the sources stated of that rule or term; empty where nothing
      workspace, not tenant
```

Look up each record of a file this run generates, taking the first of these that applies:

1. The old file holds the rule in no form, or in one that the sources now state whole, wording aside: drop
   the record.
2. The old file holds the rule in another form: the user has edited it, and that form is on the list, a
   changed value as much as an addition, even where the sources would make it changed and not lost.
3. The sources state something of the rule that `source` does not record: the rule is on the list, even
   where they would make it changed and not lost.
4. Otherwise the record holds: put the rule into the new file as *Keep them* does below, and leave it off
   the list.

A `kept.yml` you cannot read may have recorded any rule, so a rule the sources state in another form is
then on the list too. The question and the report say that the file could not be read, so that rules kept
before are asked about again, and that *Keep them* writes it anew.

Under `--dry-run`, print the diff and that list, ask nothing and write nothing. Otherwise, where the
list is not empty, ask once for all the files, with AskUserQuestion. Its text gives the list and says
that nothing this run read states these as they stand; where `--source` or `--from` stood in for a
`source.yml`, that the sources it names were not read and may state them; and, beside each that a source
states otherwise or contradicts, what it states. A question holds about 2,000 characters: for a longer
list, give the number per file and the path of a scratch file (`command mktemp`) that holds it whole,
removed once the question is answered.

```
choices: ["Keep them (Recommended)", "Remove them", "Write nothing"]
```

- *Keep them* — put each back into the new file where it stood, a part of a rule into that rule, and in
  place of what the sources state otherwise. Record each in `kept.yml`, `rule` as the new file holds it,
  in place of any record the rule had.
- *Remove them* — leave them out, and drop any record they had.
- *Write nothing* — leave the overlay as it was, and go on to step 6, whose report says so.

A typed answer that keeps some and removes others is followed entry by entry, and an entry it does not
name is kept.

Then write the files, and `kept.yml` where it changed, into the overlay directory — never under
`--dry-run`, nor on *Write nothing*. Files that would be identical are left untouched, so timestamps and
version control stay meaningful.

### 6. Report

Summarise per file:

- Rules added
- Rules changed
- Rules removed
- Rules kept that nothing this run read states, and which of them unasked, by `kept.yml`
- A `kept.yml` that could not be read, and whether this run wrote it anew
- Terminology entries added or removed
- Sources that failed and were skipped
- Each target left as it was, and why: the source that could not be read whole, or that none states a
  rule for it — where the style guide has dropped that subject, deleting the file drops its rules
- Under `mode: replace`, the baseline rules the file switches off without restating them

If nothing would have changed and no source failed, say the overlay is already up to date.

Close with the resolved paths, so the next run is unambiguous:

```
Source:  <resolved source description>
Overlay: <absolute path to the overlay directory>
Baseline: <baseline>  (unchanged — always)
```

## Hard rules

- **No hardcoded style-guide source.** This command knows no vendor's URL. If the user
  has configured nothing and passed nothing, it asks — it never guesses.
- **Never write into `<baseline>` or anywhere else under the installed plugin.** The
  baseline is the fallback; a refresh
  writes only the overlay.
- **Never write into the source.** A git source is cloned read-only; a local source is
  read, never edited.
- **Never invent a rule.** Every line written traces to the fetched source, or stood in the
  overlay before. A silent source produces an empty section, not a guess.
- **Never drop what the user added unasked** (step 5), a part of a rule as little as a rule.
- **Keep the eight file names and their structure.** `prose-style-checker` and
  `prose-style-rules` both read them by name.
- **A failed source is reported, not fatal.** The targets it is a source of stay as they
  were, and the others are refreshed; a total failure leaves the overlay exactly as it was.
- **Credentials are the user's.** Use whatever git or network auth is already
  configured; never prompt for, store, or echo a secret.
