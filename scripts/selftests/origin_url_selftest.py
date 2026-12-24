#!/usr/bin/env python3
"""Self-test of every command in the plugins' texts that reads origin's URL: none prints a credential the URL holds, and each
that prints a repository's slug is workflows-core:components section 1's, character for character.

git prints origin's URL whole, and it can hold a token: in its user part, or in a web URL's query. So a text never runs
`git remote get-url origin` with its output shown; it pipes it into a program that prints a part of it alone. Each such
program is taken out of its text and run on URLs that hold a made-up token in each place, on this machine's own sed.

What it reads: each markdown file of each plugin but CHANGELOG.md, for `remote get-url origin` followed on its line by a
pipe, and for what stands behind the pipe: a sed, which is run; `python3 -I -X utf8 -c`, whose one program,
/product-workflows:prd-ground's, prints a digest alone; or specs-git.py's redact-url, which has a self-test of its own.
Anything else fails: teach it here. What it cannot see: a command that keeps the URL in a shell variable first, as
workflows-core:phase-handoff section 2.6.1's rule does, which specs-git.py's owner-repo carries out.

A site that keeps an older form of the slug's command would give a clone another slug than the other texts do, so each is
held to one form; docs-workflows' key-discovery.py derives it in Python, and its own --selftest holds it to that form.

Standard library only, Python 3.11 or newer. Usage: python3 scripts/selftests/origin_url_selftest.py [<repository>]
Exit 0 where every command passes.
"""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PIPED = re.compile(r"remote get-url origin(?: 2>/dev/null)? \| *(.*)")
SED = re.compile(r"sed -E -n '([^']*)'")
KNOWN = re.compile(r"""python3 -I -X utf8 -c '|python3 "\$\{CLAUDE_PLUGIN_ROOT\}/scripts/specs-git\.py" redact-url""")
SLUG = "s#.*[/:@]##; p"  # how the slug's command ends, in any form it has had
WEB = [("%s://%s%s%s" % (scheme, user, host, path)) for scheme in ("https", "http", "HTTPS", "x::https")
       for user in ("", "git@", "u:FAKETOKEN@", "FAKETOKEN@", "u?FAKETOKEN@", "u#FAKE/TOKEN@", "u:FAKE:TOKEN@")
       for host in ("git.example.com", "git.example.com:8443")
       for path in ("", "/", "/team/api.git", "/a/b/api.git/", "/team/api.git?private_token=FAKETOKEN", "/team/api?t=FAKE/TOKEN",
                    "/team/api.git/?t=FAKE:TOKEN#x", "/team/api.git?t=FAKE@TOKEN", "/team/api#FAKETOKEN", "?t=FAKETOKEN")]
# (URL, its slug, None where the command prints nothing)
SLUGS = (("https://github.com/team/api.git", "api"), ("https://github.com/team/api/", "api"), ("git@github.com:team/api.git", "api"),
         ("git@server:api.git", "api"), ("ssh://git@git.example.com:7999/team/api.git", "api"), ("https://u:FAKETOKEN@git.example.com", "git.example.com"),
         ("https://git.example.com/team/api.git?private_token=FAKETOKEN", "api"), ("https://git.example.com/team/api.git?t=FAKE@TOKEN", None),
         ("ssh://git@nas/git/C#/api.git", "api"), ("file:///srv/C#/api.git", "api"), ("/srv/git/what?/api.git", "api"),
         ("https://u:FAKE\nTOKEN@git.example.com/team/api.git", None))


def printed(program, url):
    r = subprocess.run(["sed", "-E", "-n", program], input=(url + "\n").encode(), capture_output=True, timeout=30)
    return r.returncode, r.stdout.decode(), r.stderr.decode()


def main():
    wrong, seds, others = [], {}, 0
    for path in sorted(glob.glob(os.path.join(ROOT, "plugins", "**", "*.md"), recursive=True)):
        if os.path.basename(path) == "CHANGELOG.md":
            continue
        with open(path, encoding="utf-8") as fh:
            for n, line in enumerate(fh, 1):
                for m in PIPED.finditer(line):
                    where = "%s:%d" % (os.path.relpath(path, ROOT), n)
                    # the match runs to the line's end, so a second command on it is read from there
                    for rest in re.split(r"remote get-url origin(?: 2>/dev/null)? \| *", m[0])[1:]:
                        sed = SED.match(rest)
                        if sed:
                            seds.setdefault(sed[1], []).append(where)
                        elif KNOWN.match(rest):
                            others += 1
                        else:
                            wrong.append("%s: pipes origin's URL into a program this test does not know: %s" % (where, rest[:80]))
    with open(os.path.join(ROOT, "plugins", "workflows-core", "references", "components.md"), encoding="utf-8") as fh:
        own = SED.findall(fh.read().split("\n## 2.", 1)[0])
    if len(own) != 1:
        wrong.append("components.md section 1 holds %d seds, not the slug's one" % len(own))
    for program, sites in sorted(seds.items()):
        if program.endswith(SLUG) and own != [program]:
            wrong.append("%s: another command for the slug than components.md section 1's: %s" % (", ".join(sites), program))
        for url in WEB:
            code, out, err = printed(program, url)
            if code or err or re.search("FAKE|TOKEN", out):
                wrong.append("%s: on %s it exits %d and prints %r %s" % (", ".join(sites), url, code, out, err))
                break
        else:
            code, out, err = printed(program, "https://u:FAKE\nTOKEN@git.example.com/team/api.git")
            if out or code:
                wrong.append("%s: on a URL holding a line break it prints %r" % (", ".join(sites), out))
    for url, want in SLUGS if len(own) == 1 else ():
        code, out, err = printed(own[0], url)
        if (code, out.rstrip("\n") or None, err) != (0, want, ""):
            wrong.append("the slug of %r: %r, not %r" % (url, out, want))
    if len(seds) < 2 or not others:
        wrong.append("only %d seds and %d other programs were found: has the texts' form changed?" % (len(seds), others))
    for line in wrong:
        print("FAIL " + line)
    print("origin URL selftest: %s (%d commands, %d programs, %d URLs)" % (
        "FAIL (%d)" % len(wrong) if wrong else "PASS", sum(map(len, seds.values())) + others, len(seds), len(WEB)))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
