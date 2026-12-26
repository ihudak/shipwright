---
name: address
description: Runs workflows-core's address.py — which folder a specs-tree address names, what stands under a folder, whether a name is safe, a new folder's slug — and names the file that holds a cited rule of workflows-core:addressing.
user-invocable: false
allowed-tools: Bash, Read, Skill
---

# address — what `workflows-core:addressing` settles

The sentence that calls this skill names an entry point, a call or a section right after the call, whose argument stays empty: with another argument this whole text comes again. **The call brings this text and runs nothing.** Where it brings no more than a line or a note, the text stands in this conversation already: work from it; where your copy was cut or is a summary, read `${CLAUDE_PLUGIN_ROOT}/skills/address/SKILL.md` first. Make the Bash call below each time your text asks for one: no earlier answer stands in for it.

| Your text asks for | Call |
|---|---|
| `resolve-address`, `resolve-key`; a folder's key, place or old layout | `resolve` |
| `read-key`, before the folder is resolved | `read-key`; for an `@<path>`, `resolve` |
| `key-valid`, of a key for a new folder | none: valid is what matches `^[A-Z][A-Z0-9_]*(-[0-9]+)+$` whole |
| `key-summary` | `key-summary --specs "${SPECS_PATH-}"`; print its lines |
| `specs-root-check` | none of its own: `resolve` makes it |
| the folders or files under a folder, and the test of their names | `children` |
| §2's class, or its program, on a name you hold | `class` |
| a new folder's slug | `slug` |
| `locate`, `ask-origin`, a look on the refs | the `specs-git` skill's, not here |

## `resolve` and `read-key`

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/address.py" resolve --specs "${SPECS_PATH-}" --command /<name> --arg='<ADDRESS>'
```

`<ADDRESS>` is the token as it was typed, its `@` included, in the `=` form and single quotes, each `'` it holds written `'\''`; `/<name>` the command now running, without its plugin. Where your run took `$SPECS_PATH` from an answer, open the call with `export SPECS_PATH='<the value>';`. Add `--kind brd|prd|epic` only where your text asks for one kind. `read-key` takes the same words in `resolve`'s place.

The answer is one JSON object. Act on it in this order:

1. **Print each entry of `print`**, verbatim, once a run; a step that only tells whether a token is an address prints none.
2. **Where `stop` is not null, print it whole and stop as your command stops, whatever `status` says.** It is the message your text calls §3's `SPECS_PATH_INSIDE_TREE` or `ADDRESS_FOLDER_NAME`, the `ambiguous` stop, or §1's stop on a whole name; it takes the place of any other. On `misrooted` the run carries `specs_git: misrooted` and writes nothing under `$SPECS_PATH`. Two texts go before this: one that makes the call for certain stops *alone* takes no other, and one saying that a resolution never stops its run prints none and takes every status but `found` as no match.
3. Otherwise go by `status`:

| `status` | Do |
|---|---|
| `found` | Carry `path`, `key`, `level` and `parent` forward. |
| `key` | `read-key` alone: `key` is the key read. |
| `absent` | No folder of this checkout has the key: what your text says of `absent`, its `locate` first. |
| `invalid` | The token is no address: your command's own stop, naming `token`. |
| `needs-tree` | `$SPECS_PATH` is unset or no directory. Where your command takes a sentence in the address's place too, a token without a `key` is no address: go on with the sentence and stop nothing. Else your command's stop on that; where it has none, the `key` is kept and goes on as your text says of `absent`, with no `locate`, and a token without one is no address. |

**What `found` gives:**

- **`key`** is the run's key from here on, in every step, message, branch and file, never the token typed. Empty, on an `@<path>` alone: no document there asserts one, and a run that needs it stops (`resolution.md`, §3.1 step 1).
- **`level`** is where §4.1 places the folder: `container`, a BRD, whose work belongs to its slices, `prd` or `epic`. **Go by it, never by `kind`**, what a document asserts: a BRD's slice asserts `brd`, and its level is `prd`. Null: nothing places the folder, `carries` says what it holds, and the words of your stop are in `placement.md`, §4.1.
- **`parent`** is the unit folder above, an Epic's PRD folder or a slice's BRD, with its own `path`, `key` and `level`, or `unread` where it could not be read; null at the top.
- **`address`** is what a command you print for this folder carries in its key's place, whatever name your text gives the key: an `@<path>` typed stays, since two folders may assert its key. One to be run from another directory takes `@` and `path`. A branch, a commit and a document's field take `key`.
- **`legacy`**: the folder bears no kind prefix; `print` says so. **`directory`** and **`tree`**, of an `@<path>`: whether it names a directory, and whether that lies in the specs tree.

**`again`**, where not null, is the call for the same address once your run's start is done, which can have moved the checkout. Where your text resolves it then, run `again` exactly as given in place of a call of your own: it stops where the folder that was named is gone.

## `children`, `class` and `slug`

The same script, one Bash call each, every name, title and path in single quotes as above:

- `children --specs "${SPECS_PATH-}" --under='<folder>' [--ref '<default-ref>'] [--files]` lists what stands right under a folder, `--ref` adding what the default branch holds; one outside `$SPECS_PATH` takes its whole path and no `--ref`. `there` is false where there is no such folder. `folders` (or `files`) are the names in the class: `name`, `path` as `--under` counts it, `on`, and a folder's `kind`, `key` and `level`. `refused` are the others, each by the `position` and the `remedy` your text names it by, never by its name; where you list Epics or slices, one whose `may_be_epic` or `may_be_slice` is false is passed over. `links` are symbolic links, which nothing is read through. What `unread` names, or a folder with `unread`, could not be read: never take it as empty.
- `class '<name>' ['<name>'…]` is §2's program, wherever a text names it: exit 0, every name is in the class; 1, the number printed is the place of the first outside it; any other exit shows none in it.
- `slug '<title>' ['<title>'…]` prints the slug of the first title that leaves one; exit 1, none does.

## A rule your text cites

Most citations of `workflows-core:addressing` only say where a rule comes from, and this text and the answers above serve them: read nothing. Where a step needs a rule's words, read that section's lines alone, which the line under the file's title gives, in the file beside this one, `${CLAUDE_PLUGIN_ROOT}/skills/address/<file>`:

| It holds | File |
|---|---|
| the text before §1, §1, §6 and §7 | `keys.md` |
| §2 | `names.md` |
| §3.1, §3.3, §3.4 and §3.5 | `resolution.md` |
| §3.2 | `root-check.md` |
| §3.6 | `locate.md` |
| §4 and §5 | `placement.md` |

A bare §3 is §3.1, its step 5 §3.3's, and a look on the refs §3.6. The whole reference, `${CLAUDE_PLUGIN_ROOT}/references/addressing.md`, is read only where your text asks for *the whole reference*, never for one of its rules.

## Where a call fails

A line `address: not run (usage: …` is a wrong call: correct it and make it again. On any other exit but the ones above, or without the JSON, `children` has listed nothing, which is no empty folder, and `class` has shown no name in the class: say so with the line it wrote. After `resolve` or `read-key` nothing was resolved: never look for the folder by hand, print `ADDRESS_FOLDER_NAME: the folder the address names could not be resolved — address.py, which needs python3, exited <exit> — so this run reads nothing under it and stops. Re-run where python3 runs.`, and stop.
