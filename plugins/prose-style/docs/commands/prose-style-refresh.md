# /prose-style-refresh

Regenerates your organization's overlay from the style-guide source you configure — a set of web pages, a git repository, or a local directory — distilled into the same eight files the baseline has. It never drops a rule of your overlay without asking, never writes into the shipped baseline, and knows no style guide of its own.

## Who runs it

You do, by typing it, whenever your style guide changes; it is typed-only. The two review commands and the plugins that run the checker then read the overlay it wrote. [Workflow](../workflow.md) shows where the overlay sits.

## Synopsis

```
/prose-style-refresh [--source <url>]... [--from <path>] [--rules <path>] [--dry-run]
```

| Argument | What it does |
|---|---|
| *(none)* | Reads the sources your overlay's `source.yml` declares |
| `--source <url>` | A web page to read this time, in place of `source.yml`; may be repeated |
| `--from <path>` | A local directory or file to read this time, in place of `source.yml` |
| `--rules <path>` | The overlay directory to write, in place of the discovered one |
| `--dry-run` | Print what would change and which rules it would ask about, and write nothing: it neither creates the overlay directory nor offers to save `source.yml` |

## What it needs

- **A source.** With no `--source` or `--from` and no `source.yml`, it asks where your rules come from — it never guesses a URL — and offers to save your answer as `source.yml`, so the next refresh needs no arguments.
- **The overlay in place, or a link that is yours.** Where `.prose-style/` in the repository, or `rules/` in it, is a symbolic link, the run says where it leads before it reads or writes anything there, and asks whether the link is yours; under `--dry-run` it ends there.
- **An overlay directory to write**, the first that resolves of `--rules <path>`, `<repo-root>/.prose-style/rules/` and `$PROSE_STYLE_PATH`. Where none exists yet, it names the directory it would create — by default `.prose-style/rules/` at the repository's top level — and asks before creating it.

## The `source.yml` file

It lives in the overlay directory, beside the rules, and the checker ignores it — only `.md` files there are rules.

```yaml
sources:
  - kind: web                    # pages read over HTTP, listed per baseline file
    pages:
      terminology: ["https://style.example.com/terms"]
      word-list:   ["https://style.example.com/word-list"]
  - kind: git                    # a repository of style documents
    repo: git@github.example.com:org/style-guide.git
    ref: main
    path: docs/style
  - kind: local                  # a directory or file already on disk
    path: ~/company-style-guide/
targets: [terminology, word-list]  # optional; all eight when omitted
mode: layer                        # optional; `replace` marks every file written to replace its baseline file
```

Several sources are read in order and merged, a later one winning on a conflict. The page keys are the eight baseline file names, listed in [References](../reference/references.md). A page is a source of the file it is listed under, and any other source, `--source` and `--from` included, is a source of every file. **A file is written only where every source of it was read whole and at least one of them states a rule for it.** Any other file of yours stays as it is, and under `replace` the baseline's rules for a subject without a file stay in force.

## The rules your sources do not state

A rule you wrote by hand, or one your style guide no longer states, is in your overlay and not in what the run read. So is what you added to a rule the guide does state: a severity, another banned form, an exception or a note. Where a file it writes would lose any of these, an entry under `## Allowed` that a source contradicts, or a `replace` marker, unless `source.yml` sets `mode: replace`, it lists them by file and asks once, before it writes anything. With `--source` or `--from`, the question also says that the sources your `source.yml` names were not read and may state them.

| Answer | What happens |
|---|---|
| *Keep them* (recommended) | They stay in the refreshed files, and later refreshes keep them without asking |
| *Remove them* | They are dropped from the refreshed files |
| *Write nothing* | Your overlay stays as it was |

You can also type which to keep and which to remove; one you do not name is kept. A rule your sources state differently is no loss: it is changed, and the report lists it. That holds for a rule of the guide you have changed by hand as well, unless you kept it before: `--dry-run` shows it first.

**What you keep is recorded in `kept.yml`**, beside the rules, with what your sources said of it then. You are asked about it again only where you have since edited the rule, or your sources state something new of it. The checker does not read the file; delete it to be asked about everything again. Commit it with the rules, and the answers hold for everyone who shares them. Where the run cannot read it, it says so and asks again, about each rule your sources state differently too.

## What it produces

The overlay files and `kept.yml`, written into the overlay directory — a file that would come out identical is left untouched — and a report, per file, of the rules and terms added, changed, removed and kept though no source states them, of each file left as it was and why, and of any source that failed — under `replace`, also of the baseline rules each file switches off — closing with the resolved source, overlay and baseline paths. **The shipped baseline is never a write target**: a `--rules` path inside the installed plugin is refused, since anything written there is lost on the next update.

## See also

- [The overlay](../reference/overlay.md) — how the files this command writes layer over the baseline.
- [Environment](../reference/environment.md) — `$PROSE_STYLE_PATH`, one of the places it writes.
