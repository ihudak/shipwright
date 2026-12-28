# What `/docs-profile` records of a component (Antora)

For a repository in which `/docs-workflows:docs-profile` Phase 2 found an Antora component; a run on any other site never opens this file. Phase 2 does what §1 says, Phase 3 §2, Phase 4 §3 and §4, and the Phase 6 report gives §5.

## 1. What was found, and the playbook

**Print for each component that `components` listed** `<component <name> | a component whose name was not read>, <version <value> | no version | its version set by the playbook | its version the branch's name | its version not known>, in <root>; images in <each module's image folder, or none yet>.`, and for each entry of `unread` that has no `key`, `<path> was not read (<why>): no space is recorded for it.`, and for each path under `unused`, `<path>: no playbook here takes its folder as a source, so no space is proposed for it. Where another repository's playbook builds it, add it to spaces in .dev-workflows/docs-profile.yml, with an id of its own and <its folder | at the top level, its modules or pages folder> as the content_root.`, or, where `components` lists it too, since the profile records it, `<path>: no playbook here takes its folder as a source, and the docs profile records it.` None of it is recorded, since each run reads it anew.

**The playbook.** A program finds each Antora playbook: a `.yml` or `.yaml` file that git tracks, outside `node_modules/`, whose top level holds `content` with a list of `sources`. It runs nothing of the repository's and writes nothing. `<repo-root>` stands in single quotes, each `'` in it written `'\''`:

```bash
python3 -I -X utf8 - "${CLAUDE_PLUGIN_ROOT}/scripts/adoc-page.py" '<repo-root>' <<'EOF'
import importlib.util, json, os, posixpath, re, subprocess, sys
script, top = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("adoc_page", script)
page = importlib.util.module_from_spec(spec)
spec.loader.exec_module(page)
tree, held, refused = page.Tree(top), [], 0
reader = os.path.join(os.path.dirname(script), "git-read.py")
listed = subprocess.run([sys.executable, reader, "-C", top, "grep", "-l", "-z", "-w", "-e", "sources", "--", "*.yml", "*.yaml"],
                        capture_output=True)
if listed.returncode not in (0, 1):  # 1: none holds the word
    sys.stderr.write("git grep exited %d\n" % listed.returncode)
    sys.exit(3)
def path_ok(p):  # the class of a folder images.root may name, and a file name that is no option
    return (re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]*", p, re.ASCII) is not None and not posixpath.basename(p).startswith("-")
            and all(s not in ("", ".", "..") and s.lower() != ".git" for s in p.split("/")))
def antora(folder):  # the version of Antora that the nearest package.json to name one asks for
    while True:
        try:
            said = json.loads(tree.read(posixpath.join(folder, "package.json"), 1048576).decode("utf-8"))
            for key in ("dependencies", "devDependencies"):
                for name in ("antora", "@antora/cli"):
                    asked = (said.get(key) or {}).get(name)
                    if isinstance(asked, str):
                        return asked[:40]
        except (page.Unread, ValueError, AttributeError, RecursionError):
            pass
        if not folder:
            return None
        folder = posixpath.dirname(folder)
for name in sorted(os.fsdecode(n) for n in listed.stdout.split(b"\0") if n):
    if "node_modules" in name.split("/"):
        continue
    try:
        said = page.playbook_answer(tree.playbook(name))
    except page.Unread:
        continue
    if said["sources"] is None:
        continue
    if not path_ok(name):
        refused += 1
        continue
    held.append({"path": name, "extensions": said["extensions"], "remote": said["remote"], "antora": antora(posixpath.dirname(name))})
print(json.dumps({"playbooks": held, "refused": refused}))
EOF
```

It prints one line of JSON. `playbooks` holds each one's `path`; `extensions`, whether it names JavaScript to run; `remote`, each address it reads; and `antora`, the version that the nearest `package.json` to name one asks for, or `null`. `refused` counts the playbooks whose path a build command is not to hold (§3). On any exit but 0 no build is proposed.

## 2. The entries

These are this command's own. Take out of the draft what the synthesis made of an `antora.yml`, its `spaces[]` entry and its build command, and put in, by the schema's *An Antora component*:

- **One `spaces[]` entry for each component**, tagged `detected`: an `id` no other entry has, and the component's `root` as its `content_root`. A root of `.` would make the whole repository documentation: there it is `modules`, or `pages` where the `layout` is `pages`. Then print which of `images`, `partials`, `attachments`, `examples` and `assets` stand at the top level in that second layout, and each file of `nav` outside the content root, as what the operator may name in `documentation_paths`, which this command never writes. The entry has no `snippet_root` and no `base_path`: a page's address holds the component's name and version, and each run works it out.
- **The build command**, tagged `needs-confirmation` and settled by §3: `commands.build` where every space is a component's, else `commands.per_space.<id>.build` for each of them, since `commands.build` runs for every space.
- **A preview**: the synthesis's `dev_servers.servers[]` entry for a component's space, its `space` the `id` above, without a `base_path`, and only where the `package.json` that holds its script names the server's package among its dependencies, `http-server` for one. Any other is left out, and the report names the script.
- **No image root**: a component's images lie in its modules. *The image layout* of Phase 3 is not run over a component's content root, one an existing profile records for it included, and not at all where no other is left, which counts as `none`.

## 3. The build

It is settled here, on a refresh only where the existing profile records no build for that space.

1. **Which playbook.** The one the program printed. Where it printed several, ask, the question's own text naming each by its path: `choices: ["<path>", "<path>", "<path>", "None of these"]`, three paths at most, those in the fewest folders first, a typed one counting only where the program printed it. With no playbook, no build is recorded, and the report says why:
   - `no Antora playbook was found in this repository: no build is recorded`;
   - where `refused` is not 0, `the playbook's path is one this command does not write into a build command: no build is recorded`, never the path;
   - after *None of these*, `no playbook was chosen: no build is recorded`;
   - where the program ended otherwise than with 0, `the playbooks could not be listed (exit <n>): no build is recorded`.
2. **Antora 2 is not supported.** Where the playbook's `antora` opens, after any `^`, `~`, `=` or `v`, with `2` and then nothing or a `.`, no build is recorded, and the report says `Antora 2 is not supported: no build is recorded`.
3. **The command** is the first of these, or, for a playbook below the top level, the second, which runs in the playbook's folder:

   ```
   npx antora --log-failure-level=error --asciidoc-sourcemap antora-playbook.yml
   cd website && npx antora --log-failure-level=error --asciidoc-sourcemap antora-playbook.yml
   ```

   The first option has a broken link fail the build, the second has it named with its line. **Where a script the Phase 2 report quotes runs `antora` on that playbook, and nothing else**, the command is that script's own call: `npx` before it where it has none, `--fetch` left out, since a check fetches nothing, and each of the two options added where the call does not set it, run in the folder of its `package.json`. It is taken so only where each of its words holds nothing but letters, digits and `. _ / = : @ , + -`; a script that does more, or other words, is shown and can be kept, and the command proposed is the one above.
4. **Ask which command builds the site**, the text saying that a broken link then fails the build and is named with its line, and that one which stands on the site today holds back no pull request of `/document` where the run can prove it old, and giving, where there is such a script, its text and the new command one under the other. Where the playbook's `extensions` is true or `remote` holds an address, the text adds the half that is so of `This build runs the JavaScript the playbook names, and reads <url>, ….` Where `refused` is not 0, it adds `<n> more playbook(s) were found whose path this command does not write into a build command.`

   ```
   choices: ["Use `<the command>` (Recommended)", "Keep `<the script, as the synthesis recorded it>`", "Enter the correct command (you'll be prompted)", "Leave unset"]
   ```

   *Keep* is left out where no script runs Antora. A script that is kept is recorded as it is, and a line is printed with it, left out where its call holds that option: `Without --asciidoc-sourcemap, or asciidoc.sourcemap in the playbook, a broken link is reported with its file and no line.` A typed command that holds a `'` is asked for again, to be written with double quotes or none.

**The playbook's path stands in the command with no quotes, and no `--fetch` beside it, and nobody is to add either**: `/docs-workflows:docs-write` and `/docs-workflows:docs-verify` stop at a recorded command that holds a `'`. The path needs none. The program prints a path only where it opens with a letter, a digit or `_`, holds nothing but ASCII letters, digits and `. _ / -`, with no empty, `.`, `..` or `.git` segment, and its file name does not open with `-`, so that no shell reads anything in it. It refuses and counts every other.

## 4. On a refresh

An existing `spaces[]` entry whose `content_root` is `<root>/modules`, as earlier releases recorded a component, is that component's: propose `<root>/modules → <root>` for its `content_root` and keep its `id` and every other key, never a second entry. The build an existing profile records for it stands. **An entry whose `content_root` is the folder of an `antora.yml` under `unused`, or `modules` or `pages` in it**, is one that an earlier release made for a test's or an example's component, or that somebody wants for one that another repository's playbook builds. The run cannot tell, so ask about each, before the diff:

```
"<path>: no playbook in this repository takes its folder as a source, and the docs profile records it."
choices: ["Take it out — a test's or an example's", "Keep it — another repository's playbook builds it"]
```

*Take it out* puts into the diff that the entry goes, with its build and its server; *Keep it* leaves the three as they are.

## 5. The report

- `components`: each one Phase 2 found, as it was printed, with the folders and files printed for `documentation_paths`, and that their images are not measured.
- `build`: the command recorded, with the line printed beside it, if any; or why none is, in §3's words; or `left unset`.
- Each script kept out of `dev_servers`: `<script> not recorded: package.json does not hold <the server's package>`.
