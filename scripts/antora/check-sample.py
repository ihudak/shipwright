#!/usr/bin/env python3
"""Build the sample Antora site beside this file, and hold what docs-workflows assumes of Antora to the pages built.

  check-sample.py --antora <path of the antora program> [--case <id>] [--record] [--keep <new folder>]
  check-sample.py --selftest

Each case puts pages of its own over the sample, in a new git repository in a temporary folder, has Antora build it, and
reads the answer out of the HTML and the log. answers.json holds the answers, one entry a case:

  holds   true where Antora does what the case's assumption says, the sentence beside the case below
  shows   the text or markup built; an object where the case tries several, by what was written or by place
  form    on a case that looks for one, the AsciiDoc that shows the text, null where none did. A case that tries several
          places has an object by place: link-text (an xref:), web-text (a web address), nav-text (a navigation entry),
          alt (an image's description), description (the page's :description:). A case that tries several texts has an
          object by text, each value a form or such an object by place. For a place in square brackets the form is what
          stands between them.
  by_hand true on an answer a person looked at once, which no case here builds; .claude/rules/antora.md says how

The case forms holds the table of forms the plugins write, workflows-core's page-formats.md, to forms.json: a page built from
the one `adoc` block of each element shows every fragment of markup its entry has under has, and none under hasnt. Five cases
hold docs-workflows' adoc-page.py to what Antora built: form-agrees, where it says a page is published, and at which address;
forms-pass, that its page check fails none of those forms; traps-show, that it fails each page of traps/ by the row the page
is named for, whose fault the page built shows by its entry under traps in forms.json; built-agrees, whether it knows a
build that read a page from one that did not; and literal-agrees, that a page shows each text as it stands in the form
literal gives for it.

Exit 0 where every case gives the answer recorded, 1 where one differs or no answer could be read out of its build, and 2
where the Antora program did not run at all. Each case is printed as it ends. --record writes the answers instead of
comparing them, but none that could not be read, and no table that does not fit its build: first read the pages built, which
--keep leaves in the folder it names, one folder a build. --selftest needs no Antora: a stand-in program writes the pages.

A build reads nothing outside its temporary folder but the Antora installation, and never fetches.
"""
import argparse
import html
import html.parser
import importlib.util
import json
import os
import random
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ANSWERS = os.path.join(HERE, "answers.json")
FORMS = os.path.join(HERE, "forms.json")
TRAPS = os.path.join(HERE, "traps")
TABLE = os.path.join(HERE, "..", "..", "plugins", "workflows-core", "references", "page-formats.md")
SCRIPT = os.path.join(HERE, "..", "..", "plugins", "docs-workflows", "scripts", "adoc-page.py")
SAMPLE = ("antora-playbook.yml", "ui", "site", "site-flat")
with open(os.path.join(HERE, "antora-playbook.yml"), encoding="utf-8") as fh:
    PLAYBOOK = fh.read()
ROOT = "site/modules/ROOT/"  # the sample's own module, whose pages are built under shop/2.1/
URL = "shop/2.1/"
RUN = {"antora": None, "work": None, "case": "build", "count": 0}


class NotRun(Exception):
    """Antora gave no build to read an answer from."""


class Unfit(Exception):
    """The table of forms and the pages built from it disagree: a list of sentences, one a fault."""


class Site(dict):
    """{url path: html} of the pages built; files holds the path of every file built, a page or not."""
    files = ()


def git(top, *args):
    done = subprocess.run(["git", "-C", top, "-c", "user.name=Sample", "-c", "user.email=sample@example.com",
                           "-c", "commit.gpgsign=false", "-c", "maintenance.auto=false", *args],
                          env=environment(), stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    if done.returncode:
        raise NotRun("git %s: %s" % (args[0], done.stderr.decode("utf-8", "replace").strip()))


def environment(more=None):
    """Nothing of the caller's reaches a build but PATH: no home, no git configuration, no ANTORA_ variable, no CI."""
    env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": os.path.join(RUN["work"], "home"), "LANG": "C.UTF-8",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_LITERAL_PATHSPECS": "1",
           "GIT_DEFAULT_HASH": "sha1", "GIT_DEFAULT_REF_FORMAT": "files", "ANTORA_LOG_FORMAT": "json"}
    env.update(more or {})
    return env


def write(top, rel, content):
    if os.path.isabs(rel) or ".." in rel.split("/"):
        raise ValueError("a file of a build lies in its repository: %r" % rel)
    path = os.path.join(top, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as out:
        out.write(content if isinstance(content, bytes) else content.encode("utf-8"))


def build(files, committed=None, playbook=None, args=(), env=None, branch="main", worktree=False):
    """Build the sample with files, {path from the repository's top: text}, over it -> (exit, Site, [log object]).

    The sample is committed on main, where the repository stands unless branch names another, cut from it. The paths
    committed names, or all of files where it is None, are committed there; the rest are only written. playbook is a text
    that stands in for the sample's. With worktree the build runs in a linked git worktree that stands on branch, which
    then is not main. The log is Antora's, one object a line; a line that is none comes as {"text": <the line>}.
    """
    RUN["count"] += 1
    place = os.path.join(RUN["work"], "%s-%d" % (RUN["case"], RUN["count"]))
    top = os.path.join(place, "repository")
    os.makedirs(top)
    os.makedirs(os.path.join(RUN["work"], "home"), exist_ok=True)
    for name in SAMPLE:
        source = os.path.join(HERE, name)
        (shutil.copytree if os.path.isdir(source) else shutil.copyfile)(source, os.path.join(top, name))
    git(top, "init", "-q", "-b", "main")
    git(top, "add", "-A")
    git(top, "commit", "-q", "-m", "The sample")
    if worktree:
        linked = os.path.join(place, "linked")
        git(top, "worktree", "add", "-q", "-b", branch, linked)
        top = linked
    elif branch != "main":
        git(top, "switch", "-q", "-c", branch)
    for rel, content in files.items():
        write(top, rel, content)
    if playbook is not None:
        write(top, "antora-playbook.yml", playbook)
    paths = list(files if committed is None else committed)
    if paths:
        git(top, "add", "--", *paths)
        git(top, "commit", "-q", "--allow-empty", "-m", "The pages of a case")
    return antora(top, args, env)


def antora(top, args=(), env=None):
    """Antora run once in a repository of a build, a second time where the case wants one -> (exit, Site, [log object])."""
    try:
        done = subprocess.run([RUN["antora"], "--cache-dir", os.path.join(os.path.dirname(top), "cache"), *args, "antora-playbook.yml"],
                              cwd=top, env=environment(env), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as problem:
        raise NotRun("antora: %s" % problem)
    log = []
    for line in done.stdout.decode("utf-8", "replace").splitlines():
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            entry = None
        log.append(entry if isinstance(entry, dict) else {"text": line})
    site, out = Site(), os.path.join(top, "build", "site")
    found = sorted(os.path.relpath(os.path.join(folder, name), out).replace(os.sep, "/")
                   for folder, _, names in os.walk(out) for name in names)
    site.files = tuple(found)
    for rel in found:
        if rel.endswith(".html"):
            with open(os.path.join(out, rel), encoding="utf-8") as page:
                site[rel] = page.read()
    return done.returncode, site, log


# --- reading a page -------------------------------------------------------------------------------------------------

class Node:
    def __init__(self, tag, attrs=()):
        self.tag, self.attrs, self.kids = tag, dict(attrs), []

    def all(self, tag, cls=None):
        for kid in self.kids:
            if isinstance(kid, Node):
                if kid.tag == tag and (cls is None or cls in (kid.attrs.get("class") or "").split()):
                    yield kid
                yield from kid.all(tag, cls)

    def text(self):
        return "".join(kid if isinstance(kid, str) else kid.text() for kid in self.kids)


class Reader(html.parser.HTMLParser):
    VOID = ("img", "br", "hr", "meta", "link", "col", "input")

    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.top = Node("")
        self.open = [self.top]
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.open[-1].kids.append(Node(tag, attrs))
        if tag not in self.VOID:
            self.open.append(self.open[-1].kids[-1])

    def handle_endtag(self, tag):
        for at in range(len(self.open) - 1, 0, -1):
            if self.open[at].tag == tag:
                del self.open[at:]
                break

    def handle_data(self, data):
        self.open[-1].kids.append(data)


def tree(markup):
    return Reader(markup).top


def tight(markup):
    return re.sub(r">\s+<", "><", markup.strip())


def article(page):
    """The page's own contents, as markup."""
    return page.partition("<article>")[2].rpartition("</article>")[0].strip()


def page_of(site, url):
    if url not in site:
        raise NotRun("no page %s was built" % url)
    return site[url]


def pages(files, **how):
    """The site built with files, a build that has to work."""
    code, site, log = build(files, **how)
    if code or not site:
        raise NotRun("exit %d: %s" % (code, json.dumps(log, ensure_ascii=False)[:600]))
    return site


def one(text):
    """The contents of a page that holds text, as markup."""
    return tight(article(page_of(pages({ROOT + "pages/try.adoc": "= Try\n\n%s\n" % text}), URL + "try.html")))


def paragraph(markup):
    """What stands in the one paragraph of markup."""
    found = re.fullmatch(r'<div class="paragraph"><p>(.*)</p></div>', markup, re.S)
    return found.group(1) if found else markup


def as_text(markup):
    """The text a reader sees, where markup holds no tag, else markup itself."""
    return markup if "<" in markup else html.unescape(markup)


def link_text(markup):
    """The text of the one link markup is, else markup itself."""
    found = re.fullmatch(r"<a [^>]*>((?:(?!</?a\b).)*)</a>", markup.strip(), re.S)
    return as_text(found.group(1)) if found else markup.strip()


# --- the cases ------------------------------------------------------------------------------------------------------

CASES = {}  # {id: (what the design assumes, the function that builds and answers)}


def case(name, assumed):
    def add(function):
        CASES[name] = (assumed, function)
        return function
    return add


MACROS = (("link-text", "xref:orders/cancel.adoc[%s]"), ("web-text", "https://example.com/orders[%s]"),
          ("alt", "image::form.png[%s]"))


def try_forms(tries):
    """{place: [form, …]} -> {place: {form: the text the page shows there}}, all in one build, a page for each form."""
    files, entries = {}, []
    for at in range(max(len(forms) for forms in tries.values())):
        here = {place: forms[at] for place, forms in tries.items() if at < len(forms)}
        head = ":description: %s\n" % here["description"] if "description" in here else ""
        body = "".join("\n[#%s]\n%s\n" % (place, macro % here[place]) for place, macro in MACROS if place in here)
        files[ROOT + "pages/try%d.adoc" % at] = "= Try\n%s\nText.\n%s" % (head, body)
    for form in tries.get("nav-text", ()):
        entries.append("* xref:orders/cancel.adoc[%s]\n" % form)
    if entries:
        files[ROOT + "menu.adoc"] = "".join(entries)
    site = pages(files)
    shows = {place: {} for place in tries}
    for place, forms in tries.items():
        for at, form in enumerate(forms):
            page = page_of(site, URL + "try%d.html" % at)
            if place == "description":
                shown = as_text(re.search(r'<p id="description">(.*?)</p>', page, re.S).group(1))
            elif place == "nav-text":
                items = re.findall(r"<li>(.*?)</li>", page.partition("<nav>")[2].partition("</nav>")[0], re.S)
                if len(items) != len(forms):
                    raise NotRun("%d navigation entries written, %d built" % (len(forms), len(items)))
                shown = link_text(items[at])
            elif place == "alt":
                images = [node for block in tree(article(page)).all("div") if block.attrs.get("id") == "alt"
                          for node in block.all("img")]
                shown = images[0].attrs.get("alt", "") if len(images) == 1 else "no image"
            else:
                shown = link_text(re.search(r'<div id="%s" class="paragraph">\s*<p>(.*?)</p>' % place, page, re.S).group(1))
            shows[place][form] = shown
    return shows


def pick(text, shows):
    """{place: the first form that shows text, or null}"""
    return {place: next((form for form, shown in tried.items() if shown == text), None) for place, tried in shows.items()}


BRACKETS = ("link-text", "web-text", "nav-text")
PLACES = BRACKETS + ("alt", "description")


@case("p1-line", "pass:c[…] in a line shows every character of the text as it stands")
def p1_line():
    text, form = "{name} & *Add* <<x>> a_b_c <b>", "pass:c[{name} & *Add* <<x>> a_b_c <b>]"
    shown = as_text(paragraph(one("The panel says %s." % form)))
    return {"holds": shown == "The panel says %s." % text, "shows": shown, "form": form}


@case("p1-backslash", "a text that ends in a backslash breaks pass:c[…], and shows with {backslash} after it")
def p1_backslash():
    text, forms = "The folder is C:\\temp\\.", ("pass:c[C:\\temp\\]", "pass:c[C:\\temp]{backslash}")
    shows = {form: as_text(paragraph(one("The folder is %s." % form))) for form in forms}
    good = [form for form in forms if shows[form] == text]
    return {"holds": good == [forms[1]], "shows": shows, "form": good[0] if good else None}


@case("p1-places", "one of \\{name}, pass:c[{name}] and +{name}+ shows {name} in each place")
def p1_places():
    inside = ["\\{name}", "pass:c[{name}]", "pass:c[{name}\\]", "+{name}+"]
    tries = {place: inside for place in BRACKETS + ("alt",)}
    tries["description"] = ["\\{name}", "pass:c[{name}]", "+{name}+"]
    shows = try_forms(tries)
    form = pick("{name}", shows)
    return {"holds": None not in form.values(), "shows": shows, "form": form}


def by_text(texts, places):
    """{text: [form, …]} over places, all in one build -> ({text: {place: {form: shown}}}, {text: {place: form or null}}).

    In a :description: each text stands as it is."""
    every = [form for forms in texts.values() for form in forms]
    tried = try_forms({place: list(texts) if place == "description" else every for place in places})
    shows = {text: {place: {form: tried[place][form] for form in ([text] if place == "description" else forms)}
                    for place in places} for text, forms in texts.items()}
    return shows, {text: pick(text, shows[text]) for text in texts}


def quoted(text):
    return '"%s"' % text.replace('"', '\\"')


LINKS = BRACKETS + ("description",)


@case("p2-comma", "nothing; the form that shows a comma is recorded for each place")
def p2_comma():
    text = "Orders, open"
    shows, form = by_text({text: [text, quoted(text)]}, LINKS)
    return {"holds": None not in form[text].values(), "shows": shows[text], "form": form[text]}


@case("p2-equals", "a link's text is lost where an equals sign follows its first word, and whole in double quotes; an equals "
                   "sign further on cuts nothing")
def p2_equals():
    cut, whole = "a=b", "Set key=value"
    shows, form = by_text({text: [text, quoted(text)] for text in (cut, whole)}, LINKS)
    return {"holds": all(form[cut][place] == quoted(cut) and form[whole][place] == whole for place in BRACKETS),
            "shows": shows, "form": form}


@case("p2-both", "a link's text that holds a comma and an equals sign is cut, and shows whole in double quotes")
def p2_both():
    text = "Orders, open=yes"
    shows, form = by_text({text: [text, quoted(text)]}, LINKS)
    return {"holds": all(form[text][place] == quoted(text) for place in BRACKETS), "shows": shows[text], "form": form[text]}


@case("p2-quote", "a double quote in a link's text shows as it is, but where the text opens with one and holds an equals sign")
def p2_quote():
    whole, cut = ('say "hi" now', 'say "hi", now'), '"Send" x=1'
    shows, form = by_text({text: [text, quoted(text)] for text in whole + (cut,)}, LINKS)
    return {"holds": all(form[text][place] == text for text in whole for place in LINKS)
            and all(form[cut][place] == quoted(cut) for place in BRACKETS), "shows": shows, "form": form}


@case("p2-caret", "a ^ at the end of a web address's text is lost, and pass:c[…] shows it")
def p2_caret():
    shows = try_forms({"web-text": ["2^", "pass:c[2^]"]})
    form = pick("2^", shows)
    return {"holds": form == {"web-text": "pass:c[2^]"}, "shows": shows, "form": form}


@case("p2-settings", "settings written on purpose do their work and do not show; in double quotes they show as text; a text before "
                     "them that holds a comma or an equals sign is cut, or lost, unless it stands in double quotes of its own")
def p2_settings():
    web, page = "https://example.com/orders[%s]", "xref:orders/cancel.adoc[%s]"
    texts = {"the shop,window=_blank": "the shop", '"the shop,window=_blank"': "the shop,window=_blank",
             "Orders, open,window=_blank": "Orders", '"Orders, open",window=_blank': "Orders, open"}
    linked = {form % text: {"text": shown, "target": None if text == '"the shop,window=_blank"' else "_blank"}
              for text, shown in texts.items() for form in (web, page)}
    linked[web % "a=b,window=_blank"] = {"text": "https://example.com/orders", "target": "_blank"}
    images = {"image::form.png[Form,400]": {"alt": "Form", "width": "400"},
              'image::form.png[alt="Orders, open",width=400]': {"alt": "Orders, open", "width": "400"}}
    written = list(linked) + list(images)
    top = tree(one("\n\n".join(written)))
    links, pictures = [node for node in top.all("a")], [node for node in top.all("img")]
    shows = dict(zip(written, [{"text": node.text(), "target": node.attrs.get("target")} for node in links]
                     + [{"alt": node.attrs.get("alt"), "width": node.attrs.get("width")} for node in pictures]))
    return {"holds": shows == dict(linked, **images), "shows": shows}


@case("p2-alt", "an image's description is cut at a comma, after a first word an equals sign follows, and after an opening "
                "quoted part, and shows whole in double quotes")
def p2_alt():
    cut, whole = ("Orders, open", "a=b", '"Send" button'), ('say "hi"',)
    shows, form = by_text({text: [text, quoted(text)] for text in cut + whole}, ("alt",))
    shows, form = ({text: found["alt"] for text, found in every.items()} for every in (shows, form))
    return {"holds": all(form[text] == quoted(text) for text in cut) and all(form[text] == text for text in whole),
            "shows": shows, "form": form}


@case("p2-all", "one form a place shows a text that holds *, ], {name}, =, a comma and double quotes together")
def p2_all():
    text = '*x* a]b {name}=1, "y"'
    link = ['pass:c[*x* a\\]b {name}=1, "y"]']
    tries = dict({place: link for place in BRACKETS},
                 alt=['"*x* a]b \\{name}=1, \\"y\\""', '"*x* a\\]b \\{name}=1, \\"y\\""'],
                 description=['*x* a]b \\{name}=1, "y"', 'pass:c[%s]' % text, 'pass:c[*x* a\\]b {name}=1, "y"]'])
    shows = try_forms(tries)
    form = pick(text, shows)
    return {"holds": None not in form.values(), "shows": shows, "form": form}


def one_list(markup, steps, inside=None):
    """Whether markup holds one numbered list of so many steps, with the block inside names in the first alone."""
    top = tree(markup)
    lists = list(top.all("ol"))
    items = [kid for kid in lists[0].kids if isinstance(kid, Node)] if lists else []
    if len(lists) != 1 or len(items) != steps:
        return False
    return inside is None or (len(list(top.all("div", inside))) == 1 and len(list(items[0].all("div", inside))) == 1)


@case("p3-note-above-plus", "a // line between a step and the + of its block leaves one list, the block in its step")
def p3_note_above_plus():
    shown = one(". Open *Orders*.\n// TODO: add the screenshot of the empty form here\n+\n----\norders list\n----\n"
                ". Select *Send*.")
    return {"holds": one_list(shown, 2, "listingblock") and "TODO" not in shown, "shows": shown}


@case("p3-note-under-step", "a // line directly under a step leaves one list")
def p3_note_under_step():
    shown = one(". Open *Orders*.\n// TODO: add the screenshot of the empty form here\n. Select *Send*.")
    return {"holds": one_list(shown, 2) and "TODO" not in shown, "shows": shown}


@case("p3-note-above-list", "a // line between a step's text and its bullets leaves them in the step, and an image put in its "
      "place belongs to the step, where one put after them belongs to the last bullet")
def p3_note_above_list():
    text, bullets, last = ". Open *Orders*, and choose one:\n", "* *New*, for an order.\n* *Copy*, for a copy.\n", ". Select *Send*."
    image = "+\nimage::form.png[x]\n"
    shows = {written: one(written) for written in (text + "// TODO: add the screenshot of the form here\n" + bullets + last,
                                                   text + image + bullets + last, text + bullets + image + last)}
    note, above, below = shows.values()
    step = [next(tree(shown).all("li")) for shown in (note, above, below)]
    images = [len(list(node.all("div", "imageblock"))) for node in step]
    in_bullets = [sum(len(list(item.all("div", "imageblock"))) for item in node.all("li")) for node in step]
    return {"holds": all(len(list(node.all("div", "ulist"))) == 1 for node in step) and "TODO" not in note
            and images == [0, 1, 1] and in_bullets == [0, 0, 1], "shows": shows}


@case("p3-image-in-step", "an image under a + stays in its step; with no + its line shows as text")
def p3_image_in_step():
    shows = {written: one(written) for written in (". Open *Orders*.\n+\nimage::form.png[x]\n. Select *Send*.",
                                                   ". Open *Orders*.\nimage::form.png[x]\n. Select *Send*.")}
    joined, bare = shows.values()
    return {"holds": one_list(joined, 2, "imageblock") and "<img" not in bare and "image::form.png[x]" in tree(bare).text(),
            "shows": shows}


@case("p4-indent", "a line indented by four spaces under a step is a literal block, not prose")
def p4_indent():
    shown = one(". Open *Orders*.\n\n    Wait for the *list* to load.\n\n. Select *Send*.")
    blocks = [node.text().strip() for node in tree(shown).all("div", "literalblock")]
    return {"holds": blocks == ["Wait for the *list* to load."], "shows": shown}


@case("p4-table", "a Markdown table shows as text, its |---| too")
def p4_table():
    shown = one("| Order | State |\n|---|---|\n| 1 | open |\n| 2 | sent |")
    return {"holds": "|---|" in tree(shown).text() and "<table" not in shown, "shows": shown}


ENTRIES = ("* xref:orders/cancel.adoc[Cancel an order] (new)", "* xref:limits.adoc[Order limits]",
           "* xref:reference:limits.adoc[Order limits]")  # of the navigation file, which lies in ROOT
OTHER = {"site/modules/reference/partials/most.adoc": "An order holds 200 items at most.\n"}  # another module's partial
NOTE = "// TODO: add the screenshot here"
ASTRAY = {  # what a page holds, as page-formats.md has it lost, cut, shown as text or right as it stands: whether the markup built shows that
    # the header
    "= Try\nWords.": lambda shown: "Words" not in shown,
    "= Try\n:description: What it is.\nWords.": lambda shown: "What it is." in shown and "Words" not in shown,
    "= Try\n\n:description: What it is.\n\nWords.": lambda shown: "What it is." not in shown and "<p>Words.</p>" in shown,
    "= Try\n:description: Call pass:c[{name}] now.\n\nWords.": lambda shown: ">Call pass:c[{name}] now.<" in shown,
    "= Try\n:description: Select *Send* or `cancel`.\n\nWords.": lambda shown: ">Select *Send* or `cancel`.<" in shown,
    # a block with no blank line above it
    "Words.\n== Heading": lambda shown: "<h2" not in shown and "== Heading" in shown,
    "Words.\n* Item": lambda shown: "<ul" not in shown and "* Item" in shown,
    "Words.\nNOTE: Item": lambda shown: "admonition" not in shown and "NOTE: Item" in shown,
    "Words.\nimage::form.png[x]": lambda shown: "<img" not in shown and "image::form.png[x]" in shown,
    "* Item\nWords.": lambda shown: "<li><p>Item\nWords.</p></li>" in shown,
    "NOTE: You need:\n\n* Item": lambda shown: shown.index("</table>") < shown.index("<ul"),
    # signs
    "<!-- TODO: add the screenshot here -->": lambda shown: "&lt;!-- TODO" in shown,
    "The `limit`'s value of *order*s.": lambda shown: "<code" not in shown and "<strong" not in shown and "*order*s" in shown,
    "Press *Ctrl*+*S* or *Ctrl*+*C*.": lambda shown: "+" not in shown,
    "Press *Ctrl+S* or *Ctrl+C*.": lambda shown: "<strong>Ctrl+S</strong> or <strong>Ctrl+C</strong>" in shown,
    "https://example.com/shop.html#order.__init__[its page]": lambda shown: "order.<em>init</em>" in shown,
    "----\npass:c[{name}]\n----": lambda shown: "pass:c[{name}]" in shown,
    "----\necho done <1>\n----": lambda shown: "<b>(1)</b></pre>" in shown and "&lt;" not in shown,
    "----\necho done \\<1>\n----": lambda shown: "<pre>echo done &lt;1&gt;</pre>" in shown,
    "Words:: more of them.": lambda shown: "<dt" in shown,
    "Words;; more of them.": lambda shown: "<dt" in shown,
    "pass:c[Words:: more of them.]": lambda shown: "<dt" in shown,
    "pass:c[Words;; more of them.]": lambda shown: "<dt" in shown,
    "pass:c[Words:]pass:c[: more of them.]": lambda shown: "<p>Words:: more of them.</p>" in shown,
    "pass:c[Words;]pass:c[; more of them.]": lambda shown: "<p>Words;; more of them.</p>" in shown,
    "image::form.png[Don't wait -- a--b... (C) a -> b => c]": lambda shown: not any(sign in shown for sign in ("n't", "--", "...", "(C)", "-&gt;", "=&gt;")),
    "image::form.png[\"Don\\'t wait \\-- a\\--b\\... \\(C) a \\-> b \\=> c\"]": lambda shown: "\"Don't wait -- a--b... (C) a -&gt; b =&gt; c\"" in shown,
    # a file of another component, or of another module
    "xref:help:index.adoc[]": lambda shown: "unresolved" in shown,
    "include::partial$most.adoc[]": lambda shown: "Unresolved include directive" in shown,
    "include::reference:partial$most.adoc[]": lambda shown: "<p>An order holds 200 items at most.</p>" in shown,
    # a table
    "|===\n| Order\n| 1\n|===": lambda shown: "<th" not in shown,
    "|===\n| Order\n\n| 1\n|===": lambda shown: "<th" in shown,
    "|===\n| Order | State |\n\n| 1 | open |\n|===": lambda shown: shown.count("<col ") == 3,
    "|===\n| Order | State |\n\n| 1 | open\n| 2 | sent\n|===": lambda shown: ">2<" in shown and "sent" not in shown,
    # a list
    ". Open.\n\nWords.\n\n. Send.": lambda shown: shown.count("<ol") == 2,
    ". Open.\n\n%s\n. Send." % NOTE: lambda shown: shown.count("<ol") == 2,
    ". Open.\n+\n%s\n----\nlist\n----\n. Send." % NOTE: lambda shown: shown.count("<ol") == 2,
    ". Open.\n+\n%s\n|===\n| Order\n|===\n. Send." % NOTE: lambda shown: shown.count("<ol") == 2,
    ". Open.\n\n $ shop orders\n\n. Send.": lambda shown: shown.count("<ol") == 1 and "<pre>$ shop orders</pre></div></div></li>" in shown,
    # an entry of the navigation
    ENTRIES[0]: lambda shown: "Cancel an order (new)" in shown and "<a " not in shown,
    ENTRIES[1]: lambda shown: 'href="#limits.adoc"' in shown,
    ENTRIES[2]: lambda shown: 'href="/shop/2.1/reference/limits.html"' in shown,
}


@case("p5-astray", "what page-formats.md says is lost, cut, shown as text or out of its place is so, each beside what its page shows")
def p5_astray():
    files = {ROOT + "pages/try%d.adoc" % at: ("" if text.startswith("= ") else "= Try\n\n") + text + "\n"
             for at, text in enumerate(ASTRAY)}
    site = pages(dict(files, **OTHER, **{ROOT + "menu.adoc": "\n".join(ENTRIES) + "\n"}))
    shows = {}
    for at, text in enumerate(ASTRAY):
        page = page_of(site, URL + "try%d.html" % at)
        items = re.findall(r"<li>.*?</li>", page.partition("<nav>")[2].partition("</nav>")[0], re.S)
        shows[text] = tight("<ul>%s</ul>" % items[ENTRIES.index(text)] if text in ENTRIES
                            else page.partition("</h1>")[2].partition("</article>")[0] if text.startswith("= ") else article(page))
    return {"holds": all(so(shows[text]) for text, so in ASTRAY.items()), "shows": shows}


@case("f-description-raw", "a template that writes the description out raw cuts it at a double quote, and no other sign of a sentence")
def f_description_raw():
    layout = os.path.join("ui", "layouts", "default.hbs")
    with open(os.path.join(HERE, layout), encoding="utf-8") as fh:
        text = fh.read()
    shows = {}
    for said in ("Press \"Send\", and wait.", "Press *Send*, and don't wait; it's done (now) -- at last."):
        site = pages({ROOT + "pages/try.adoc": "= Try\n:description: %s\n\nWords.\n" % said,
                      layout: text.replace("<article", '<meta name="raw" content="{{{page.description}}}">\n<article', 1)})
        shows[said] = html.unescape(re.search(r'<meta name="raw" content="([^"]*)"', page_of(site, URL + "try.html")).group(1))
    first, second = shows.items()
    return {"holds": first[1] == "Press " and second[0] == second[1], "shows": shows}


NEW = {ROOT + "pages/new.adoc": "= A new page\n\nThe words of the new page.\n"}
BROKEN = {ROOT + "pages/new.adoc": "= A new page\n\nSee xref:nowhere.adoc[x].\n"}
STRICT = "--log-failure-level=error"


def is_built(site, url):
    return "%s is %s" % (url, "built" if url in site else "not built")


@case("f-uncommitted", "with branches: HEAD a page that is not committed is built")
def f_uncommitted():
    code, site, _ = build(NEW, committed=[])
    return {"holds": code == 0 and "The words of the new page." in site.get(URL + "new.html", ""),
            "shows": "exit %d; %s" % (code, is_built(site, URL + "new.html"))}


@case("f-other-branch", "a page on branch work is missing from a build of branches: main, which exits 0")
def f_other_branch():
    code, site, log = build(NEW, committed=[], branch="work", playbook=PLAYBOOK.replace("branches: HEAD", "branches: main"))
    return {"holds": code == 0 and URL + "index.html" in site and URL + "new.html" not in site,
            "shows": "exit %d; %s; %s; %d log lines" % (code, is_built(site, URL + "index.html"),
                                                         is_built(site, URL + "new.html"), len(log))}


@case("f-broken-link", "a broken link passes by default, and fails at level error, from the option or from the variable, "
                       "which outranks the playbook's own key")
def f_broken_link():
    lenient = PLAYBOOK + "runtime:\n  log:\n    failure_level: fatal\n"
    codes = [build(BROKEN)[0], build(BROKEN, args=[STRICT])[0],
             build(BROKEN, playbook=lenient, env={"ANTORA_LOG_FAILURE_LEVEL": "error"})[0]]
    return {"holds": codes[0] == 0 and 0 not in codes[1:],
            "shows": {"no level set": "exit %d" % codes[0], STRICT: "exit %d" % codes[1],
                      "ANTORA_LOG_FAILURE_LEVEL=error over failure_level: fatal": "exit %d" % codes[2]}}


@case("f-not-published", "a page with another ending, outside pages/, or with a name or a folder that opens with _ or . is left "
                         "out in silence; any other name is published")
def f_not_published():
    text, out = "= A page\n\nThe words of the page.\n", ("pages/a.md", "b.adoc", "pages/_c.adoc", "pages/_drafts/d.adoc", "pages/.e.adoc")
    code, site, log = build({ROOT + name: text for name in out + ("pages/Größe #1.adoc",)})
    known = {"help/index.html", URL + "index.html", URL + "orders/cancel.html", URL + "reference/limits.html", URL + "_images/form.png"}
    more = sorted(set(site.files) - known)
    return {"holds": code == 0 and known <= set(site.files) and more == [URL + "Größe #1.html"] and not log,
            "shows": "exit %d; built of the six: %s; %d log lines" % (code, ", ".join(more) or "none", len(log))}


@case("f-flat", "a component with pages/ beside its antora.yml and no modules/ is built")
def f_flat():
    code, site, _ = build({})
    return {"holds": code == 0 and "Ask the person who runs your order desk." in site.get("help/index.html", ""),
            "shows": "exit %d; %s" % (code, is_built(site, "help/index.html"))}


@case("f-no-section", "a link to a section that is not there passes at level error, and the log is silent")
def f_no_section():
    code, site, log = build({ROOT + "pages/new.adoc": "= A new page\n\nSee xref:reference:limits.adoc#nowhere[x].\n"},
                            args=[STRICT])
    return {"holds": code == 0 and URL + "new.html" in site and not log,
            "shows": "exit %d; %s; %d log lines" % (code, is_built(site, URL + "new.html"), len(log))}


@case("f-section-no-text", "a link with no text to a section of another page shows no title; to one of its own page it shows the title")
def f_section_no_text():
    links = ("xref:reference:limits.adoc#quotas[]", "xref:#own[]", "xref:try.adoc#own[]")
    top = tree(one("%s\n\n[#own]\n== Own title\n\nWords." % "\n\n".join(links)))
    shows = dict(zip(links, (node.text() for node in top.all("a") if "anchor" not in (node.attrs.get("class") or ""))))
    return {"holds": shows == dict(zip(links, ("reference:limits.adoc#quotas", "Own title", "Own title"))), "shows": shows}


def entries(log):
    """What the log says, each path from the repository's top: [{level, msg, file, line, stack}], line and stack where given."""
    top = os.path.join(RUN["work"], "%s-%d" % (RUN["case"], RUN["count"]), "repository") + os.sep

    def place(where):
        path = str((where or {}).get("path"))
        kept = {"path": path[len(top):] if path.startswith(top) else path}
        return dict(kept, line=where["line"]) if (where or {}).get("line") else kept

    found = []
    for entry in log:
        kept = {"level": entry.get("level"), "msg": str(entry.get("msg", entry.get("text"))).replace(top.rstrip(os.sep), "<top>")}
        if entry.get("file"):
            kept["file"] = place(entry["file"])
        if entry.get("stack"):
            kept["stack"] = [place(step.get("file")) for step in entry["stack"]]
        found.append(kept)
    return found


def not_found(kind, target, path, line=None, stack=None):
    kept = {"level": "error", "msg": "target of %s not found: %s" % (kind, target), "file": {"path": path}}
    if line:
        kept["file"]["line"] = line
    return dict(kept, stack=[stack]) if stack else kept


SOURCEMAP = "--asciidoc-sourcemap"
# CI=true alone would have Antora write its log for people to read
IN_CI = {"CI": "true"}


@case("f-log", "with ANTORA_LOG_FORMAT=json a broken link is a log object with level, msg, file.path and file.line")
def f_log():
    shows = entries(build(BROKEN, env=IN_CI)[2])
    return {"holds": shows == [not_found("xref", "nowhere.adoc", ROOT + "pages/new.adoc", 3)], "shows": shows}


@case("f-log-sourcemap", "with --asciidoc-sourcemap, or asciidoc.sourcemap in the playbook, that object has its file.line")
def f_log_sourcemap():
    key = "asciidoc:\n  sourcemap: true\n"
    shows = {SOURCEMAP: entries(build(BROKEN, args=[SOURCEMAP], env=IN_CI)[2]),
             "asciidoc.sourcemap: true": entries(build(BROKEN, playbook=PLAYBOOK + key, env=IN_CI)[2])}
    right = [not_found("xref", "nowhere.adoc", ROOT + "pages/new.adoc", 3)]
    return {"holds": list(shows.values()) == [right, right], "shows": shows}


@case("f-log-partial", "a broken link in a partial is logged under the page that includes it; with --asciidoc-sourcemap under the "
                       "partial, but for its last paragraph's; a missing include under the partial, with its line, either way")
def f_log_partial():
    page, partial = ROOT + "pages/new.adoc", ROOT + "partials/note.adoc"
    files = {partial: "See xref:gone1.adoc[x].\n\ninclude::partial$gone2.adoc[]\n\nSee xref:gone3.adoc[x].\n",
             page: "= A new page\n\nWords.\n\ninclude::partial$note.adoc[]\n"}
    shows = {name: sorted(entries(build(files, args=args)[2]), key=lambda entry: entry["msg"][-10:])
             for name, args in (("no option", ()), (SOURCEMAP, (SOURCEMAP,)))}
    at = {"path": page, "line": 5}
    include = not_found("include", "partial$gone2.adoc", partial, 3, at)
    return {"holds": shows == {"no option": [not_found("xref", "gone1.adoc", page), include, not_found("xref", "gone3.adoc", page)],
                               SOURCEMAP: [not_found("xref", "gone1.adoc", partial, 1, at), include,
                                           not_found("xref", "gone3.adoc", page, 5)]}, "shows": shows}


@case("f-log-off", "a build can fail and say nothing a program can read: its log silent, or written for people; and an error of "
                   "the playbook's names no file")
def f_log_off():
    level = {"ANTORA_LOG_FAILURE_LEVEL": "error"}
    silent = build(BROKEN, env=level, playbook=PLAYBOOK + "runtime:\n  log:\n    level: silent\n")
    people = build(BROKEN, env=level, args=["--log-format=pretty"])
    astray = build({}, env=level, playbook=PLAYBOOK.replace("start_path: site-flat", "start_path: nowhere"))
    said = entries(astray[2])
    shows = {"runtime.log.level: silent": "exit %d; %d log lines" % (silent[0], len(silent[2])),
             "--log-format=pretty": "exit %d; %d log lines, %d of them objects"
                                    % (people[0], len(people[2]), len([entry for entry in people[2] if "level" in entry])),
             "a start path that is not there": {"exit": astray[0], "log": said}}
    return {"holds": 0 not in (silent[0], people[0], astray[0]) and not silent[2] and bool(people[2])
            and not any("level" in entry for entry in people[2])
            and [(entry["level"], "file" in entry) for entry in said] == [("fatal", False)], "shows": shows}


@case("f-log-source", "a source or a UI bundle that Antora cannot get fails the build with one fatal object that names no file; its text "
                      "tells which of the two it was, and gives away the bundle's name and password, a source's token and a path")
def f_log_source():
    away = "http://user:word@127.0.0.1:9/%s?token=secret"  # a port nothing listens on
    source = PLAYBOOK.replace("ui:\n", "  - url: %s\n    branches: main\nui:\n")
    bundle = PLAYBOOK.replace("url: ./ui", "url: %s")
    shows, holds = {}, True
    for name, playbook, opens, ends in (
            ("a source on a server", source % (away % "other.git"), "connect ECONNREFUSED", "(url: http://127.0.0.1:9/other.git?token=secret)"),
            ("a source in a folder that is not there", source % "./gone", "Local content source does not exist: <top>/gone", "(url: ./gone)"),
            ("the same, by its whole path", source % "/nowhere/gone", "Local content source does not exist: /nowhere/gone", "/nowhere/gone"),
            ("the UI bundle on a server", bundle % (away % "ui.zip"), "Failed to download UI bundle: ", "http://user:word@127.0.0.1:9/ui.zip?token=secret"),
            ("the UI bundle, a file that is not there", bundle % "./gone.zip", "Specified UI bundle does not exist: <top>/gone.zip", "(resolved from url: ./gone.zip)")):
        code, _, log = build(BROKEN, env={"ANTORA_LOG_FAILURE_LEVEL": "error"}, playbook=playbook)
        said = shows[name] = entries(log)
        holds = holds and code != 0 and [(entry["level"], "file" in entry) for entry in said] == [("fatal", False)] \
            and said[0]["msg"].startswith(opens) and said[0]["msg"].endswith(ends)
    return {"holds": holds, "shows": shows}


@case("p7-worktree", "a page not committed in a linked git worktree is built")
def p7_worktree():
    code, site, _ = build(NEW, committed=[], branch="work", worktree=True)
    return {"holds": code == 0 and "The words of the new page." in site.get(URL + "new.html", ""),
            "shows": "exit %d; %s" % (code, is_built(site, URL + "new.html"))}


# --- the table of forms ---------------------------------------------------------------------------------------------

NAVIGATION = "Navigation entry"  # the element whose block is a navigation file, not a page


def adoc_blocks(text):
    """{element: [the text of each fenced block marked adoc in its section]}; a `### ` heading names an element."""
    found, element, fence, block = {}, None, None, None
    for line in text.splitlines():
        ticks = re.match(r" *(`{3,}|~{3,})(.*)", line)
        if fence is not None:
            if ticks and ticks.group(1).startswith(fence) and not ticks.group(2).strip():
                if block is not None:
                    found.setdefault(element, []).append("\n".join(block) + "\n")
                fence = block = None
            elif block is not None:
                block.append(line)
        elif ticks:
            fence, block = ticks.group(1), [] if ticks.group(2).strip() == "adoc" else None
        elif line.startswith("### "):
            element = line[4:].strip()
            found.setdefault(element, [])
        elif re.match(r"##? ", line):
            element = None
    return found


def misfits(blocks, known):
    """Where the elements of the table and the entries of forms.json do not answer each other."""
    faults = [] if any(blocks.values()) else ["the table holds no adoc block"]
    for element, own in blocks.items():
        if element is None:
            faults.append("an adoc block stands under no element")
        elif len(own) != 1:
            faults.append("%s: %d adoc blocks, where one is held to a build" % (element, len(own)))
        if element is not None and not known.get(element, {}).get("has"):
            faults.append("%s: forms.json names nothing its page must show" % element)
    return faults + ["%s: in forms.json, and no element of the table" % element for element in known if element not in blocks]


def unlike(element, shown, entry):
    """Where the markup shown is not what the entry of forms.json says."""
    return (["%s: the page does not show %s" % (element, part) for part in entry["has"] if part not in shown]
            + ["%s: the page shows %s" % (element, part) for part in entry.get("hasnt", ()) if part in shown])


def form_pages(blocks):
    """({path: text} of a page for each block, with what the blocks link to and pull in and the sample does not hold,
    {element: its path})."""
    files = {ROOT + "pages/orders/place.adoc": "= Place an order\n\nThe words of the page.\n",
             ROOT + "partials/limits.adoc": "An order holds 200 items at most.\n"}
    where = {}
    for at, (element, (block,)) in enumerate(blocks.items()):
        where[element] = ROOT + ("menu.adoc" if element == NAVIGATION else "pages/form-%d.adoc" % at)
        files[where[element]] = block if element == NAVIGATION or block.startswith("= ") else "= A form\n\n" + block
    return files, where


@case("forms", "each form of page-formats.md shows what forms.json says of it, nothing of what it must not, and no log line")
def forms():
    try:
        with open(TABLE, encoding="utf-8") as fh:
            blocks = adoc_blocks(fh.read())
    except FileNotFoundError:
        raise Unfit(["page-formats.md is not there"])
    known = {name: entry for name, entry in read_answers(FORMS).items() if name != "traps"}
    faults = misfits(blocks, known)
    if faults:
        raise Unfit(faults)
    files, where = form_pages(blocks)
    code, site, log = build(files)
    for entry in entries(log):
        path = entry.get("file", {}).get("path")
        faults.append("%s: Antora says %s" % (next((name for name in where if where[name] == path), path), entry["msg"]))
    for at, element in enumerate(blocks):
        if element == NAVIGATION:
            shown = page_of(site, URL + "index.html").partition("<nav>")[2].partition("</nav>")[0]
        else:
            shown = "<h1>" + page_of(site, URL + "form-%d.html" % at).partition("<h1>")[2].partition("</article>")[0]
        faults += unlike(element, tight(shown), known[element])
    if code or faults:
        raise Unfit(faults or ["exit %d" % code])
    return {"holds": True, "shows": "each form shows what forms.json says"}


# --- the plugin's own reader of a page ------------------------------------------------------------------------------

def reader():
    """adoc-page.py as a module."""
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("adoc_page", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def repository():
    """The repository of the last build, whose root is not removed before the check ends."""
    return os.path.join(RUN["work"], "%s-%d" % (RUN["case"], RUN["count"]), "repository")


PLACES_TRIED = ("site/modules/ROOT/", ("pages/a.md", "b.adoc", "pages/_c.adoc", "pages/_drafts/d.adoc", "pages/.e.adoc", "pages/.f/f.adoc",
                                       "pages/Größe #1.adoc", "pages/x_y/g_.adoc", "pages/H.ADOC", "pages/i.asciidoc", "pages/_partials/j.adoc",
                                       "pages/deep/_partials/k.adoc", "partials/l.adoc", "examples/m.adoc", "attachments/n.adoc", "listed.adoc",
                                       "pages/listed.adoc", "pages/index/index.adoc"))


@case("form-agrees", "adoc-page.py calls a file published exactly where Antora built a page from it, and gives that page's path")
def form_agrees():
    files = {PLACES_TRIED[0] + name: "= %s\n\nWords.\n" % name for name in PLACES_TRIED[1]}
    files.update({name: "= %s\n\nWords.\n" % name for name in (
        "site/modules/_odd/pages/o.adoc", "site/pages/p.adoc", "site/q.adoc", "site-flat/pages/_r.adoc", "site-flat/pages/s.adoc", "site-flat/t.adoc",
        "site-flat/partials/u.adoc", "more/pages/index.adoc", "more/pages/v.adoc", "README.adoc")})
    files["site/antora.yml"] = "name: shop\nversion: '2.1'\nnav: [modules/ROOT/menu.adoc, modules/ROOT/listed.adoc, modules/ROOT/pages/listed.adoc]\n"
    files["more/antora.yml"] = "name: ROOT\nversion: 2.10\n"  # a number, which Antora writes out as 2.1
    site = pages(files, playbook=PLAYBOOK.replace("ui:\n", "  - url: .\n    branches: HEAD\n    start_path: more\nui:\n"))
    top, script, shows, wrong = repository(), reader(), {}, []
    tree_ = script.Tree(top)
    for folder, _, names in os.walk(top):
        for name in names:
            rel = os.path.relpath(os.path.join(folder, name), top)
            if rel.split(os.sep)[0] not in ("site", "site-flat", "more", "README.adoc"):
                continue
            found = script.form(tree_, rel, "antora-playbook.yml")
            address = found["address"] or {}
            if found["published"]:
                with open(os.path.join(top, rel), encoding="utf-8") as fh:
                    title = fh.readline().strip().partition("= ")[2]
                if "<h1>%s</h1>" % title not in site.get(address["path"], "") or not address["certain"]:
                    wrong.append(rel)
            shows[rel] = address["path"] if found["published"] else str(found["published"]).lower()
    wrong += sorted(set(site) - set(shows.values()))
    return {"holds": not wrong, "shows": dict(sorted(shows.items()), **({"wrong": wrong} if wrong else {}))}


def page_check(paths):
    """What adoc-page.py's check says of these files of the last build's repository, each taken for a run's own: {path: page}"""
    script = reader()
    answer = script.check(script.Tree(repository()), {"files": dict.fromkeys(paths), "folder": ""}, paths)
    return {page["path"]: page for page in answer["pages"]}


@case("forms-pass", "adoc-page.py's page check fails nothing in any form of page-formats.md")
def forms_pass():
    with open(TABLE, encoding="utf-8") as fh:
        files, where = form_pages(adoc_blocks(fh.read()))
    pages(files)
    failed = {element: [(row["row"], row["text"]) for row in page["failed"]] for element, page in
              zip(where, page_check(list(where.values())).values()) if page["failed"]}
    return {"holds": bool(where) and not failed, "shows": failed or "nothing fails"}


@case("traps-show", "each page of traps/ shows the fault it is named for, and adoc-page.py's page check gives that row and no other")
def traps_show():
    held, known = {}, read_answers(FORMS)["traps"]
    for name in sorted(os.listdir(TRAPS)):
        with open(os.path.join(TRAPS, name), encoding="utf-8") as fh:
            held[name[:-len(".adoc")]] = fh.read()
    _, site, log = build(dict({ROOT + "pages/trap-%s.adoc" % name: text for name, text in held.items()}, **{ROOT + "partials/loop.adoc": reader().LOOP}))
    faults = ["%s: %s" % (name, "a page and no entry in forms.json" if name in held else "an entry and no page")
              for name in sorted(set(held) ^ set(known))]
    faults += ["%s: a row that fails, and no page here" % name for name in reader().FAILING if name not in held]
    rows = page_check([ROOT + "pages/trap-%s.adoc" % name for name in held])
    for name in held:
        page = rows[ROOT + "pages/trap-%s.adoc" % name]
        said = [row["row"] for row in page["failed"] + page["reported"]]
        if said != [name]:
            faults.append("%s: the page check says %s" % (name, ", ".join(said) or "nothing"))
        shown = page_of(site, URL + "trap-%s.html" % name)
        shown = (shown.partition("</h1>")[2] or shown.partition("<article")[2]).partition("</article>")[0]
        faults += unlike(name, tight(shown), known.get(name, {"has": []}))
    # Antora says nothing of a section that is not there: the page check alone does
    faults += ["section-id: Antora says %s" % entry["msg"] for entry in entries(log) if "trap-section-id" in entry.get("file", {}).get("path", "")]
    if faults:
        raise Unfit(faults)
    return {"holds": True, "shows": "each fault shows, and is named"}


def proof(files, more=None, playbook="antora-playbook.yml"):
    """What adoc-page.py's built says of each of files, {path: text}, that the run wrote over the last build's repository, whose
    site stands there or not: the look before a build, that build, and the look after it. more is what another hand changes
    in between."""
    script, top = reader(), repository()
    state = os.path.join(RUN["work"], "state-%d" % RUN["count"])
    script.keep(script.Tree(top), state, list(files))
    for rel, text in files.items():
        write(top, rel, text)
    script.built_before(script.Tree(top), script.state(state), "build/site", playbook, list(files))
    for rel, text in (more or {}).items():
        write(top, rel, text)
    code, _, log = antora(top)
    if code:
        raise NotRun("exit %d: %s" % (code, json.dumps(log)[:300]))
    answer = script.built_after(script.Tree(top), script.state(state), "build/site", playbook, list(files))
    return ["earlier" if answer.get("proved-earlier") else "proved" if page["proved"] else page["why"] for page in answer["pages"]]


USUAL = "To take an order back, see the page on cancelling."  # a sentence that a page of main holds too


@case("built-agrees", "adoc-page.py's built proves a page where Antora read it as it stands, and no page where it did not, though the site shows "
                      "the page's words elsewhere")
def built_agrees():
    page, partial, menu, index = ROOT + "pages/new.adoc", ROOT + "partials/help.adoc", ROOT + "menu.adoc", ROOT + "pages/index.adoc"
    new = {page: "= A new page\n\n%s\n\nThe words of the new page.\n" % USUAL}
    shows = {}
    build({ROOT + "pages/usual.adoc": "= Usual\n\n%s\n" % USUAL})
    texts = {}
    for name in (menu, index):
        with open(os.path.join(repository(), name), encoding="utf-8") as fh:
            texts[name] = fh.read()
    shows["a page, a partial and a navigation file"] = proof(dict(new, **{partial: "Ask the person who runs your order desk today.\n",
                                                                          menu: texts[menu] + "* xref:new.adoc[What this new page is all about]\n"}))
    shows["the same page built once more"] = proof(new)
    shows["a sentence taken out"] = proof({index: texts[index].replace("You place, change and cancel orders on the *Orders* page.", "")})
    shows["one word of a sentence"] = proof({page: new[page].replace("The words of", "The text of")})
    shows["a page in Japanese"] = proof({page: "= 注文\n\n注文ページで、まだ*発送*されていない注文をキャンセルできます。\n"})
    shows["the page left out by another playbook"] = proof({page: "= A new page\n\nAnother sentence of the new page.\n"}, more={
        "antora-playbook.yml": PLAYBOOK.replace("  - url: .\n    branches: HEAD\n    start_path: site\n", "")})
    for name, playbook in (("a build of main into a new folder", PLAYBOOK.replace("branches: HEAD", "branches: main")),
                           ("addresses with latest and no .html", PLAYBOOK + "urls:\n  html_extension_style: indexify\n  latest_version_segment: latest\n")):
        build({ROOT + "pages/usual.adoc": "= Usual\n\n%s\n" % USUAL}, playbook=playbook)
        git(repository(), "switch", "-q", "-c", "work")
        shutil.rmtree(os.path.join(repository(), "build"))
        shows[name] = proof(new)
    wanted = [["proved"] * 3, ["earlier"], ["proved"], ["proved"], ["proved"], ["not-built"], ["other-branch"], ["proved"]]
    return {"holds": list(shows.values()) == wanted, "shows": shows}


@case("old-page-proves-nothing", "adoc-page.py's built takes no edit of a page for built where Antora read the page of main, which shows the same words, "
                                 "though the run stands on another branch, and takes it for built where Antora read the page itself")
def old_page_proves_nothing():
    script, shows = reader(), {}
    more = "asciidoc:\n  attributes:\n    product: Order Desk\n    desk: partial$help.adoc\n"
    old, new = ({ROOT + "pages/old-%d.adoc" % at: "= T\n\n%s\n" % texts[which] for at, texts in enumerate(script.OLD_SHOWS.values())} for which in (0, 1))
    for which, held in enumerate((old, new)):
        held.update({ROOT + rel: both[which] for texts in script.OLD_SHOWS.values() for rel, both in dict(*texts[2:]).items()})
    old.update({ROOT + rel: text for rel, text in script.OLD_BESIDE.items()}, **{ROOT + "partials/help.adoc": "Ask the person who runs your order desk.\n"})
    for branch in ("main", "HEAD"):
        for given in (None, "antora-playbook.yml"):
            playbook = PLAYBOOK.replace("    branches: HEAD\n    start_path: site-flat\n", "").replace("branches: HEAD\n    start_path: site\n  - url: .\n", "branches: %s\n    start_paths: site*\n" % branch)
            build(old, [*old, "antora-playbook.yml"], playbook + more)
            top = repository()
            git(top, "switch", "-q", "-c", "work")
            shutil.rmtree(os.path.join(top, "build"))
            shows["branches: %s, %s" % (branch, "its playbook given" if given else "no playbook given")] = dict(zip(script.OLD_SHOWS, proof(new, playbook=given)))
    # nothing that a reader sees is changed where a condition that never held is gone, so no build can be told by it
    wanted = {"branches: main, its playbook given": "other-branch", "branches: HEAD, its playbook given": "proved"}
    return {"holds": all(why == ("no-words" if name == "a condition gone" and "HEAD" in key else wanted.get(key, "no-words"))
                         for key, said in shows.items() for name, why in said.items()), "shows": shows}


def after_a_run(before, run, args=(), playbook=PLAYBOOK, versions=None):
    """What a run is told of a build at level error: before is what stands there first, {path: text}, versions a branch v1 with
    files of its own; run what the run then changes on a branch of its own, None for a file it takes away. Returns [how built
    answers for the pages it wrote, what faults says, the errors that faults calls old and the build of main did not log]."""
    script, strict = reader(), {"ANTORA_LOG_FAILURE_LEVEL": "error"}
    _, _, first = build(before, [*before, "antora-playbook.yml"], playbook, args, strict)
    top, written = repository(), [rel for rel, text in run.items() if text is not None and rel.endswith(".adoc")]
    if versions:
        git(top, "switch", "-q", "-c", "v1")
        for rel, text in versions.items():
            write(top, rel, text)
        git(top, "commit", "-q", "-a", "-m", "The first version")
        git(top, "switch", "-q", "main")
        _, _, first = antora(top, args, strict)
    git(top, "switch", "-q", "-c", "work")
    state = os.path.join(RUN["work"], "state-%s-%d" % (RUN["case"], RUN["count"]))
    script.keep(script.Tree(top), state, written)
    for rel, text in run.items():
        if text is None:
            os.unlink(os.path.join(top, rel))
        else:
            write(top, rel, text)
    script.built_before(script.Tree(top), script.state(state), "build/site", "antora-playbook.yml", written)
    _, _, log = antora(top, args, strict)
    pages = script.built_after(script.Tree(top), script.state(state), "build/site", "antora-playbook.yml", written)["pages"]
    text = "".join((entry["text"] if "text" in entry else json.dumps(entry)) + "\n" for entry in log)
    said = script.faults(script.Tree(top), "refs/heads/main", text.encode("utf-8"), "npx antora antora-playbook.yml", "antora-playbook.yml")
    logged = [html.unescape(entry.get("msg", "")).partition(" not found: ")[2] for entry in first]
    wrong = [one["target"] for one in said["errors"] if one["old"] and one["target"] not in logged]
    return [["proved" if page["proved"] else page["why"] for page in pages],
            "old" if said["old"] else [said["why"]] + [[one["path"], one["line"], one["why"]] for one in said["errors"] if not one["old"]], wrong]


@case("components-agree", "adoc-page.py's components names those that the playbook's start paths bring into the site and no other, and of a "
                          "component at the top of the repository, what stands beside its modules/ is none of the site's")
def components_agree():
    source = "  - url: .\n    branches: HEAD\n    start_path: site\n  - url: .\n    branches: HEAD\n    start_path: site-flat\n"
    test = {"tests/one/antora.yml": "name: one\nversion: ~\n", "tests/one/modules/ROOT/pages/index.adoc": "= One\n", "tests/no.txt": "x\n",
            ".hidden/two/antora.yml": "name: two\nversion: ~\n", ".hidden/two/modules/ROOT/pages/index.adoc": "= Two\n"}
    top = {"antora.yml": "name: top\nversion: ~\nnav: [nav.adoc]\n", "nav.adoc": "* xref:index.adoc[]\n", "modules/ROOT/pages/index.adoc": "= Top\n",
           "README.adoc": "= Read me\n", "guide/a.adoc": "= A\n", "pages/a.adoc": "= A\n"}
    shows = {}
    for start in ("start_path: site", "start_paths: site*", "start_paths: '{site,site-flat}'", "start_paths: s{ite,ite-flat}, tests/*", "start_paths: ['site*', '!site-flat']", "start_paths: tests/*, site-flat/", "start_paths: '*/{one,two}'"):
        site = pages(test, playbook=PLAYBOOK.replace(source, "  - url: .\n    branches: HEAD\n    %s\n" % start))
        shows[start] = [sorted({url.partition("/")[0] for url in site if "/" in url}), sorted(one["name"] for one in reader().Tree(repository()).listed())]
    site = pages(top, playbook=PLAYBOOK.replace(source, "  - url: .\n    branches: HEAD\n"))
    tree = reader().Tree(repository())
    shows["at the top"] = [sorted(site), [rel for rel in sorted(top) if tree.form(rel)["component"]]]
    held = [["shop"], ["help", "shop"], ["help", "shop"], ["help", "one", "shop"], ["shop"], ["help", "one"], ["one"]]
    return {"holds": list(shows.values()) == [[one, one] for one in held] + [[["top/index.html"], ["antora.yml", "modules/ROOT/pages/index.adoc", "nav.adoc"]]], "shows": shows}


@case("rings-agree", "adoc-page.py's page check names a text that takes itself in again where Antora stops at its deepest include, and nowhere else")
def rings_agree():
    script = reader()
    files = {ROOT + rel: text for rel, text in script.PARTS.items()}
    files.update({ROOT + "pages/%s.adoc" % name: text for name, (text, _) in script.RINGS.items()})
    shows = {}
    for name in script.RINGS:  # one by one: the log names the text that is at fault, not the page
        _, site, log = build({rel: text for rel, text in files.items() if "/pages/" not in rel or rel.endswith("/%s.adoc" % name)})
        named = [row["row"] for row in page_check([ROOT + "pages/%s.adoc" % name])[ROOT + "pages/%s.adoc" % name]["failed"]]
        shows[name] = [URL + name + ".html" in site, any(entry["msg"].startswith("maximum include depth") for entry in entries(log)), named == ["include-ring"]]
    return {"holds": all(built and deep == named == script.RINGS[name][1] for name, (built, deep, named) in shows.items()), "shows": shows}


@case("html-tags", "a tag of HTML in a page's text shows as it is typed wherever adoc-page.py's page check names one")
def html_tags():
    texts = reader().HTML_TAGS
    _, site, log = build({ROOT + "pages/tag-%d.adoc" % at: "= T\n\n%s\n" % text for at, text in enumerate(texts)})
    works = [text for at, (text, fault) in enumerate(texts.items()) if fault and "&lt;" not in tight(article(site[URL + "tag-%d.html" % at]))]
    return {"holds": not works, "shows": works, "log": entries(log)}


@case("old-faults", "adoc-page.py's faults calls an error old only where a build of main, which the run left, logged it too, and calls old a dead "
                    "link, a missing image and an extended page's own dead link that stood there before")
def old_faults():
    new, index, cancel, help_ = ROOT + "pages/new.adoc", ROOT + "pages/index.adoc", ROOT + "pages/orders/cancel.adoc", ROOT + "partials/help.adoc"
    fresh, then = {new: "= A new page\n\nThe words of the new page, which nothing else says.\n"}, ROOT + "pages/then.adoc"
    dead = {then: "= Then\n\nSee xref:nowhere.adoc[x], and more.\n\nimage::lost.png[a]\n"}
    with open(os.path.join(HERE, cancel), encoding="utf-8") as fh:
        text = fh.read()
    runs = {
        "an old dead link and an old missing image elsewhere": (dead, fresh),
        "the same, and a dead link of the run's own": (dead, {new: fresh[new] + "\nSee xref:nowhere.adoc[x].\n"}),
        "a page the run moved, which another links to": (dead, {ROOT + "pages/list/cancel.adoc": text + "\nThe words that the run put on this page.\n", cancel: None}),
        "a partial the run changed, which another page takes in": (dead, dict(fresh, **{help_: "Ask the person who runs your order desk, or see xref:nowhere.adoc[x].\n"})),
        "a page with a dead link, which the run extended": (dead, {then: dead[then] + "\nThe words that the run put on this page.\n"}),
        "a build of another branch": (dead, fresh, PLAYBOOK.replace("branches: HEAD", "branches: main")),
        "a dead link of an older version": ({}, fresh, PLAYBOOK.replace("branches: HEAD\n    start_path: site\n", "branches: [HEAD, v1]\n    start_path: site\n"), {
            index: "= Orders\n\nSee xref:nowhere.adoc[x].\n", "site/antora.yml": "name: shop\nversion: '1.0'\nnav: [modules/ROOT/menu.adoc]\n"}),
    }
    shows = {}
    for args in ((), ("--asciidoc-sourcemap",)):
        for name, (before, run, *more) in runs.items():
            shows[" ".join((name,) + args)] = after_a_run(before, run, args, *more)
    proved, moved = ["proved"], [[index, 8, "taken-away"], [ROOT + "menu.adoc", 2, "taken-away"]]
    wanted = [[proved, "old"], [proved, ["not-old", [new, 5, "changed"]]], [proved, ["not-old"] + moved], [proved * 2, ["not-old", [index, 10, "changed"]]],
              [proved, "old"], [["other-branch"], "old"], [proved, "old"]]
    unnamed = [[pages, said if said == "old" else said[:1] + [[path, None, why] for path, _, why in said[1:]]] for pages, said in wanted]  # with no line asked for
    return {"holds": [told[:2] for told in shows.values()] == unnamed + wanted and not any(told[2] for told in shows.values()), "shows": shows}


# --- a text that has to show as it stands ---------------------------------------------------------------------------

WORD = "Kxqk"  # a text no place acts on: what a place shows with it is what it has to show with any other in its stead
PLACED = {  # {place: {what a run writes round a form of literal: the lines, %s wherever the form stands in them}}
    "line": {"in a line": "Q %s Z", "bold": "Q *%s* Z", "code": "`%s`", "a whole line": "%s", "bold code": "*`%s`*, Z", "before a sign": "%s, %s.",
             "a step": ". %s", "a term": "%s:: Z", "a block's title": ".%s\nQ", "a heading": "[discrete]\n== %s", "in brackets": "(%s)",
             "in quotes": 'Q "%s" Z', "beside a link": "%s xref:orders/cancel.adoc[Q] %s", "two that meet": "%s%s", "two in code": "`%s`,`%s`",
             "before curved quotes": 'Q `%s`. Q "`Z`"', "before a menu": 'Q %s > "Z"', "in curved quotes before one": 'Q "`%s`" > "Z"'},
    "cell": {"a cell": "|===\n| %s | Z\n|===", "bold": "|===\n| *%s* | Z\n|===", "code": "|===\n| `%s` | Z\n|===", "no blanks": "|===\n|%s|%s\n|===",
             "in brackets": "|===\n| Q (%s) | Z\n|===", "a cell of blocks": '[cols="1a,1"]\n|===\n| %s | Z\n|===',
             "a term in one": '[cols="1a,1"]\n|===\n| %s:: Z | Z\n|===', "two that meet": "|===\n| %s%s\n|===", "no blank behind": "|===\n| %s|Z\n|===",
             "bold, no blank behind": "|===\n| *%s*|Z\n|===",
             "before curved quotes": '|===\n| `%s`. Q "`Z`" | Z\n|===', "before a menu": '|===\n| Q %s > "Z" | Z\n|===',
             "in curved quotes before one": '|===\n| Q "`%s`" > "Z" | Z\n|==='},
    "link-text": {"a link": "Q xref:orders/cancel.adoc[%s] Z", "bold": "xref:orders/cancel.adoc[*%s*]", "code": "xref:orders/cancel.adoc[`%s`]",
                  "before another": "xref:orders/cancel.adoc[%s], xref:orders/cancel.adoc[Q]",
                  "before curved quotes": 'xref:orders/cancel.adoc[`%s`]. Q "`Z`"', "before a menu": 'xref:orders/cancel.adoc[Q %s] > "Z"'},
    "web-text": {"a link": "Q https://example.com/orders[%s] Z", "bold": "https://example.com/orders[*%s*]", "code": "https://example.com/orders[`%s`]",
                 "before another": "https://example.com/orders[%s], xref:orders/cancel.adoc[Q]",
                 "before curved quotes": 'https://example.com/orders[`%s`]. Q "`Z`"', "before a menu": 'https://example.com/orders[Q %s] > "Z"'},
    "nav-text": {"a link": "* xref:orders/cancel.adoc[%s]", "bold": "* xref:orders/cancel.adoc[*%s*]", "code": "* xref:orders/cancel.adoc[`%s`]",
                 "no link": "* %s"},
    "alt": {"an image": "image::form.png[%s]"},
    "description": {"a page": "%s"},
}
WHOLE = ("a link", "before another", "an image")  # where double quotes hold the whole of what stands in the brackets
MENUS, COMPAT = ":experimental:\n", ":compat-mode:\n"  # settings of a page under which AsciiDoc acts on more signs


def ways(place, form):
    """The names in PLACED[place] of where this form can stand: one in double quotes is the whole text of its brackets."""
    whole = place in BRACKETS + ("alt",) and re.fullmatch(r'".*[,=].*"', form)
    return [how for how in PLACED[place] if not whole or how in WHOLE]


def stand(rows, settings=MENUS):
    """[(place, way, form, text)] -> [None where the place shows text as it stands, else the markup it shows]: the markup has to
    be that of WORD in the same place, with text in its stead. The navigation, which every page repeats, is a build of its own."""
    menu = [row for row in rows if row[0] == "nav-text"]
    if menu and len(menu) < len(rows):
        apart = {True: iter(stand(menu, settings)), False: iter(stand([row for row in rows if row[0] != "nav-text"], settings))}
        return [next(apart[row[0] == "nav-text"]) for row in rows]
    asked = [(place, PLACED[place][how], form, text) for place, how, form, text in rows]
    asked += [(place, lines, WORD, WORD) for place, lines in sorted({row[:2] for row in asked})]
    files, menu, on_pages, shown = {}, [], [], {}
    for at, (place, lines, form, _) in enumerate(asked):
        written = lines.replace("%s", form)
        if place == "description":
            files[ROOT + "pages/told-%d.adoc" % at] = "= Try\n:description: %s\n\nText.\n" % written
        elif place == "nav-text":
            menu.append("* r%d\n%s\n" % (at, written))
        else:
            on_pages.append('++++\n<hr id="r%d">\n++++\n\n%s\n\n' % (at, written))
    for at in range(0, len(on_pages), 400):
        files[ROOT + "pages/try-%d.adoc" % at] = "= Try\n:!sectids:\n%s\n%s" % (settings, "".join(on_pages[at:at + 400]))
    files[ROOT + "menu.adoc"] = settings + "\n" + ("".join(menu) or "* Orders\n")
    site = pages(files)
    for url, page in site.items():
        name = url[len(URL):]
        if name.startswith("told-"):
            shown[int(name[5:-5])] = re.search(r'<p id="description">(.*?)</p>', page, re.S).group(1)
        elif name.startswith("try-"):
            parts = re.split(r'<hr id="r([0-9]+)">', article(page))
            shown.update((int(at), tight(part)) for at, part in zip(parts[1::2], parts[2::2]))
    parts = re.split(r"<li><span>r([0-9]+)</span></li>", page_of(site, URL + "index.html").partition("<nav>")[2].partition("</nav>")[0])
    shown.update((int(at), tight(part.replace("</ul>", ""))) for at, part in zip(parts[1::2], parts[2::2]))
    plain = {row[:2]: shown.get(at, "") for at, row in enumerate(asked) if at >= len(rows)}
    if not all(WORD in markup for markup in plain.values()):
        raise NotRun("a place does not show the word it holds: %s" % [row for row, markup in plain.items() if WORD not in markup])
    found = []
    for at, (place, lines, _, text) in enumerate(asked[:len(rows)]):
        markup, wanted = shown.get(at, "nothing"), plain[place, lines].replace(WORD, html.escape(text, quote=place == "alt"))
        same = html.unescape(markup) == html.unescape(wanted) if place == "alt" else markup == wanted  # a form can name a sign by its number there
        found.append(None if same else markup)
    return found


AS_IT_STANDS = (  # texts no sign of which AsciiDoc acts on where it stands, whatever a run writes round them
    "config/shop.json", "/orders/new", "Open the .env file", "drafts.keepDays", "KEEP_DAYS", "PO-2026-17", "v1.2.3-beta", "2026-12-25, 14:30", "-5 °C",
    "Customer & site", "Customer / site", "Orders - open", "Name + address", "Ctrl+S", "R&D costs", "20 % (of 10)", "Prices (EU)", "$5.99", "€ 1,200.00",
    "The order was not sent. Try again.", "Write <gate>, <your name>.", "Status: sent", '"Send" button', 'The "/orders" page', "save() is done.", "Loading…", "It’s sent – now",
    "keepDays=14", "size = 5 mm")
WITH_A_MARK = {  # texts with a sign AsciiDoc acts on, by the places where a build shows that it does
    ("line", "cell") + BRACKETS: ("Loading...", "a -- b", "a--b", "a -> b", "a => b", "(C) Shop", "it's", "'Send' now", "&lt;", "a *b*", "_id_", "`a`", "#a#",
                                  "2^3^", "~a~", "+a+", "a++b++", "$$a$$", "((a))"),
    ("line", "cell"): (".env", "1. Open", "A. Smith", "(optional)", "Status:", "TM", '"Send"', "2^3", "~/a", "C++", "{empty}", "<<a>>", "me@shop.test", "https://shop.test"),
    ("line",): ("Orders > Open", "NOTE: a", "- a", "# a", "//a", "[a]", "a;;", "image:form"),
    ("line", "link-text", "web-text"): ("image:",),
    ("line", "cell", "link-text", "web-text"): ("a:: b", '"Saved."', '"5 m²"', 'say "hi'),
    ("cell",): ("a|b", "Size m", "Release 2", "Release 2.0+b"),
    BRACKETS: ("a]b",),
}


@case("p8-signs", "a text each sign of which stands where AsciiDoc does not act on it shows as it stands wherever a run writes it, in bold, in "
                  "code and where two meet too; any other needs its mark, which shows it")
def p8_signs():
    places = ("line", "cell") + LINKS
    tried = [(text, place) for text in AS_IT_STANDS for place in places]
    held = len(tried)
    tried += [(text, place) for those, texts in WITH_A_MARK.items() for text in texts for place in those]
    forms = {}
    for text, place in tried:
        # `::` and a blank in one mark still make a list of terms of the line: the mark ends between the colons
        passed = "pass:c[%s]" % text.replace("]", "\\]").replace(":: ", ":]pass:c[: ")
        forms[text, place] = ([text] + ([quoted(text)] if place in BRACKETS and "=" in text else [])
                              + [passed.replace("|", "\\|") if place == "cell" else passed])
    rows = [(place, how, written, text) for (text, place), every in forms.items() for written in every for how in ways(place, written)]
    otherwise = {}  # {(text, place, form): the ways in which it does not show the text as it stands}
    for (place, how, written, text), menus, compat in zip(rows, stand(rows), stand(rows, COMPAT)):
        if menus is not None or compat is not None and written == text:
            otherwise.setdefault((text, place, written), []).append(how)
    shows, form = {}, {}
    for (text, place), every in forms.items():
        form.setdefault(text, {})[place] = next((written for written in every if (text, place, written) not in otherwise), None)
        if (text, place, text) in otherwise:
            shows.setdefault(text, {})[place] = ", ".join(otherwise[text, place, text])
    holds = all(form[text][place] == (quoted(text) if place in BRACKETS and "=" in text else text) for text, place in tried[:held]) \
        and all(form[text][place] not in (text, None) for text, place in tried[held:])
    for text, by_place in form.items():
        if len(set(by_place.values())) == 1 and set(places) - set(by_place) <= {"description"}:
            form[text] = next(iter(by_place.values()))
    return {"holds": holds, "shows": {"not as it stands": shows}, "form": form}


WORDS = ("order", "Orders", "a", "s", "draft", "Save draft", "config", "json", "x1", "keep_days", "keepDays", "Größe", "PDF", "TM", "NOTE", "image", "lt")
KINDS = (  # what a product shows and what its files hold; {w} is a word, {n} a number
    "{w}", "{w} {n}", "{w} & {w}", "{w} / {w}", "{w} ({w})", "({w})", "{w}: {w}", "{w} - {w}", "{w} > {w}", "{w}…", "{w}...", "{w}:", "{w} *", "{n}. {w}",
    "+ {w}", "{w} [{n}]", "{w} #{n}", "[ ] {w}", "The {w} was not sent. Try again.", "It's {w}: {n} {w}.", 'The "{w}" field is empty!', "Cannot open '{w}.{w}'.",
    "{w}, {w}; {w}?", "{n} of {n} {w} -- {w}", "Write <{w}>, <{w}>.", "Hello {{{w}}}!", "It’s “{w}” – {w}", "*{w}* and _{w}_", "{w}/{w}.{w}", "/{w}/{w}",
    "./{w}/{w}.{w}", "../{w}", "~/.{w}/{w}", "C:\\{w}\\{w}", "https://{w}.test/{w}?{w}={n}&{w}={n}", "/{w}/{{{w}}}", "{w}/*.{w}", "{w}//{w}", "{w}@{w}.test",
    "{w}.{w}", "{w}_{w}", "{w}-{w}", "{w}.{w}={n}", "--{w}-{w}", "-{w}", "{w}:{w}", "${w}", "{w}[{n}]", "{w} = {n}", "{w}::{w}", "__{w}__", "{w}()", "{w}({n})",
    "#{w}", "@{w}", "`{w}`", "v{n}.{n}.{n}", "{n}.{n}", "{n}.{n}-{w}+{n}", "{n}.x", ">= {n}.{n}", "^{n}.{n}", "~{n}.{n}", "{w}@{n}.{n}", "2026-{n}-{n}",
    "{n}:{n}", "{n}.{n}.2026", "{n}/{n}/26", "2026-{n}-{n}T{n}:{n}Z", "{n} – {n}", "{w} {n}, 2026", "${n}.{n}", "€{n}", "{n},{n}.{n} €", "{n} %", "+{n}%",
    "-{n}.{n}", "({n}.{n})", "{n}/{w}", "$${n}$$", "{w}|{w}", "{w} | {w}")
SIGNS = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"


def invented(count, seed):
    """count texts: one in three is of one kind, one of two or three kinds together, one of words and signs as they fall."""
    chance = random.Random(seed)

    def one_of(things):
        return things[int(chance.random() * len(things))]  # random() alone gives the same row under every Python

    def of_a_kind():
        return re.sub(r"\{([wn])\}", lambda found: one_of(WORDS) if found.group(1) == "w" else str(int(chance.random() * 60)),
                      one_of(KINDS)).replace("{{", "{").replace("}}", "}")

    texts = []
    while len(texts) < count:
        kind = len(texts) % 3
        texts.append(of_a_kind() if kind == 0 else one_of((" ", ", ", "")).join(of_a_kind() for _ in range(2 + int(chance.random() * 2))) if kind == 1
                     else "".join(one_of((one_of(WORDS), one_of(SIGNS), " ", str(int(chance.random() * 60)))) for _ in range(1 + int(chance.random() * 7))))
    return texts


BACKSLASHES = ("C:\\\\{name}", "\\\\{server}\\share", "\\\\\\{a\\}", "\\\\{set:a}", "a\\\\--b", "a\\\\'b \\\\&lt;")  # an image's description takes them otherwise than a line


def beside():
    """Each sign, alone and doubled, at a text's start, in its middle and at its end, beside a letter, a digit and a blank."""
    return [before + sign * times + after for sign in SIGNS + "…–’€" for times in (1, 2)
            for before in ("", "ab", "12", "ab ") for after in ("", "cd", "34", " cd")]


@case("literal-agrees", "whatever form adoc-page.py's literal gives for a text, with a mark or without, the place shows the text as it stands")
def literal_agrees():
    script, rows, refused = reader(), [], 0
    tried = [(at, place, text) for text in beside() for at, place in enumerate(PLACED)]
    tried += [(at, place, text) for text in BACKSLASHES for at, place in enumerate(PLACED)]
    tried += [(0, place, text) for place, text in zip(list(PLACED) * 500, invented(500 * len(PLACED), 7)) if text.strip()]
    for at, (to, place, text) in enumerate(tried):
        form, _ = script.literal(place, text)
        if form is None:
            refused += 1
        else:
            how = ways(place, form)
            rows.append((place, how[(at // len(PLACED) + to) % len(how)], form, text))
    wrong = ["%s, %s: %s: %s" % (row[0], row[1], row[2], shown) for row, shown in zip(rows, stand(rows)) if shown is not None]
    return {"holds": not wrong, "shows": wrong or {"forms": len(rows), "as it stands": sum(row[2] == row[3] for row in rows), "refused": refused}}


# --- running them ---------------------------------------------------------------------------------------------------

def read_answers(path):
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def pretty(value):
    return json.dumps(value, ensure_ascii=False, indent=2)


def answer_of(name, function):
    """(the case's answer, whether one could be read): a build that fails, or markup of another shape, is this case's alone."""
    RUN["case"] = name
    try:
        return function(), True
    except Unfit as problem:
        return {"holds": False, "shows": problem.args[0]}, False
    except (NotRun, AttributeError, IndexError, KeyError, TypeError) as problem:
        return {"holds": False, "shows": "no answer could be read: %s: %s" % (type(problem).__name__, problem)}, False


def version(antora):
    """What antora -v prints, or None where the program does not run; its words are printed either way."""
    try:
        said = subprocess.run([antora, "-v"], env=environment(), cwd=RUN["work"], stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as problem:
        print("check-sample: Antora could not run: %s" % problem)
        return None
    print(said.stdout.decode("utf-8", "replace").strip())
    if said.returncode:
        print("check-sample: Antora could not run: antora -v gave exit %d" % said.returncode)
        return None
    return said


def run(antora, only=None, record=False, keep=None, cases=None, answers=ANSWERS):
    cases = CASES if cases is None else cases
    known = read_answers(answers)
    if only is not None and only not in cases:
        print("check-sample: %s" % ("%s is looked at by hand, as .claude/rules/antora.md says" % only
                                    if known.get(only, {}).get("by_hand") else "no case is named %s" % only))
        return 2
    if keep is not None:
        try:
            os.makedirs(keep)  # new, so that nothing of anybody's is written over
        except OSError as problem:
            print("check-sample: --keep takes a folder that is not there yet: %s" % problem)
            return 2
    wrong, built = 0, {}
    with tempfile.TemporaryDirectory(prefix="antora-sample-") as temporary:
        RUN.update(antora=os.path.abspath(antora), work=os.path.realpath(keep or temporary), count=0)
        if version(RUN["antora"]) is None:
            return 2
        for name, (assumed, function) in cases.items():
            if only not in (None, name):
                continue
            answer, read = answer_of(name, function)
            if record and read:
                built[name] = answer
                print("recorded %s, holds: %s" % (name, str(answer["holds"]).lower()), flush=True)
            elif not record and known.get(name) == answer:
                print("ok   %s" % name, flush=True)
            else:
                wrong += 1
                print("%s %s\n  assumed: %s\n  recorded: %s\n  built: %s"
                      % ("NOT RECORDED" if record else "DIFFERS", name, assumed,
                         pretty(known[name]) if name in known else "no answer", pretty(answer)), flush=True)
    if record:
        kept = {name: built.get(name, known.get(name)) for name in cases if name in built or name in known}
        kept.update({name: answer for name, answer in known.items() if answer.get("by_hand") and name not in kept})
        with open(answers, "w", encoding="utf-8") as out:
            out.write(pretty(kept) + "\n")
    elif only is None:
        for name in known:
            if name not in cases and not known[name].get("by_hand"):
                wrong += 1
                print("DIFFERS %s\n  answers.json holds it, and no case has this name" % name)
    return 1 if wrong else 0


# --- its own test ---------------------------------------------------------------------------------------------------

STAND_IN = r'''#!%s
import json, os, sys
if "-v" in sys.argv:
    print("a stand-in for antora")
    sys.exit(0)
out = os.path.join("build", "site", "shop", "2.1")
os.makedirs(out)
head = open(os.path.join(".git", "HEAD")).read().strip() if os.path.isdir(".git") else "linked"
for folder, _, names in os.walk("site/modules/ROOT/pages"):
    for name in names:
        if name.endswith(".adoc"):
            with open(os.path.join(folder, name)) as page, open(os.path.join(out, name[:-5] + ".html"), "w") as built:
                built.write("<article><div class=\"paragraph\">\n<p>" + page.read().split("\n\n")[1].strip() + "</p>\n</div></article>")
print(json.dumps({"level": "error", "msg": head, "ci": os.environ.get("CI"), "home": os.environ["HOME"], "args": sys.argv[1:]}))
print("no object")
sys.exit(3 if "--fail" in sys.argv else 0)
'''


def selftest():
    failed = []

    def check(name, good):
        print("%s %s" % ("ok  " if good else "FAIL", name))
        if not good:
            failed.append(name)

    def captured(*args, **how):
        import contextlib
        import io
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = run(*args, **how)
        return code, said.getvalue()

    with tempfile.TemporaryDirectory(prefix="antora-sample-selftest-") as folder:
        program, answers = os.path.join(folder, "antora"), os.path.join(folder, "answers.json")
        with open(program, "w", encoding="utf-8") as out:
            out.write(STAND_IN % sys.executable)
        os.chmod(program, os.stat(program).st_mode | stat.S_IXUSR)
        seen = {}

        def right():
            return {"holds": True, "shows": paragraph(one("The words built."))}

        def states():
            seen["plain"] = build(NEW, committed=[])
            top = os.path.join(RUN["work"], "%s-%d" % (RUN["case"], RUN["count"]), "repository")
            seen["status"] = subprocess.run(["git", "-C", top, "status", "--porcelain", "-uall", "--", "site"],
                                            env=environment(), capture_output=True).stdout.decode()
            seen["branch"] = build(NEW, branch="work", args=["--fail"], env={"CI": "true"})
            top = os.path.join(RUN["work"], "%s-%d" % (RUN["case"], RUN["count"]), "repository")
            seen["log"] = subprocess.run(["git", "-C", top, "log", "--format=%s", "main..work"], env=environment(),
                                         capture_output=True).stdout.decode()
            seen["linked"] = build(NEW, committed=[], branch="work", worktree=True)
            return {"holds": True, "shows": "three builds"}

        planted = {"t-right": ("a page shows its words", right), "t-states": ("a build stands where it is told", states)}
        with open(answers, "w", encoding="utf-8") as out:
            json.dump({"t-right": {"holds": True, "shows": "The words built."},
                       "t-states": {"holds": True, "shows": "three builds"},
                       "t-hand": {"holds": True, "shows": "seen once", "by_hand": True}}, out)
        code, said = captured(program, cases=planted, answers=answers)
        check("every answer right: exit 0", code == 0 and "DIFFERS" not in said)
        good = read_answers(answers)

        def answering(name, value):
            with open(answers, "w", encoding="utf-8") as out:
                json.dump({key: found for key, found in dict(good, **{name: value}).items() if found}, out)
            return captured(program, cases=planted, answers=answers)

        code, said = answering("t-right", {"holds": True, "shows": "Other words."})
        check("one answer wrong: exit 1, and the case is named alone",
              code == 1 and "DIFFERS t-right" in said and "DIFFERS t-states" not in said)
        code, said = answering("t-right", None)
        check("a case with no answer: exit 1", code == 1 and "DIFFERS t-right" in said)
        code, said = answering("t-gone", {"holds": True, "shows": ""})
        check("an answer with no case: exit 1", code == 1 and "DIFFERS t-gone" in said)
        answering("t-right", {"holds": False, "shows": "Other words."})
        code, _ = captured(program, only="t-right", record=True, cases=planted, answers=answers)
        check("--record writes the case built, and keeps the rest", code == 0 and read_answers(answers) == good)
        check("a name that is no case: exit 2", captured(program, only="t-none", cases=planted, answers=answers)[0] == 2)
        code, said = captured(program, only="t-hand", cases=planted, answers=answers)
        check("a case looked at by hand: exit 2, saying so", code == 2 and "by hand" in said)
        code, said = captured(os.path.join(folder, "none"), cases=planted, answers=answers)
        check("no program there: exit 2", code == 2 and "could not run" in said)
        broken = os.path.join(folder, "broken")
        with open(broken, "w", encoding="utf-8") as out:
            out.write("#!/bin/sh\necho 'this Node is too old'\nexit 1\n")
        os.chmod(broken, 0o755)
        code, said = captured(broken, cases=planted, answers=answers)
        check("a program that does not start: exit 2, with what it said", code == 2 and "this Node is too old" in said)

        def unreadable():
            return {"holds": True, "shows": re.search("no such markup", one("Words.")).group(1)}

        def failing():
            return {"holds": True, "shows": sorted(pages(NEW, args=["--fail"]))}

        def unfit():
            raise Unfit(["Heading: the page does not show <h2"])

        more = dict({"t-unreadable": ("markup of another shape", unreadable), "t-failing": ("a build that fails", failing),
                     "t-unfit": ("a table that does not fit", unfit)}, **planted)
        code, said = captured(program, cases=more, answers=answers)
        check("a case whose build fails, or whose page reads otherwise, is named, and the rest still run",
              code == 1 and "DIFFERS t-unreadable" in said and "DIFFERS t-failing" in said and "ok   t-right" in said)
        check("a table of forms that does not fit its build is named with its faults",
              "DIFFERS t-unfit" in said and "Heading: the page does not show <h2" in said)
        code, said = captured(program, cases=more, answers=answers, record=True)
        check("--record keeps an answer that could not be read, and a table that does not fit, out of the file: exit 1",
              code == 1 and "NOT RECORDED t-failing" in said and "NOT RECORDED t-unfit" in said and read_answers(answers) == good)
        kept = os.path.join(folder, "kept")
        captured(program, only="t-right", keep=kept, cases=planted, answers=answers)
        check("--keep leaves the pages built", os.path.isfile(
            os.path.join(kept, "t-right-1", "repository", "build", "site", "shop", "2.1", "try.html")))
        code, said = captured(program, only="t-right", keep=kept, cases=planted, answers=answers)
        check("--keep on a folder that is there: exit 2, saying so", code == 2 and "not there yet" in said)

        code, site, log = seen["plain"]
        check("a page written and not committed is one git does not know", code == 0 and URL + "new.html" in site
              and seen["status"] == "?? %spages/new.adoc\n" % ROOT and log[0]["msg"] == "ref: refs/heads/main")
        check("a log line that is no object comes as its text", log[1:] == [{"text": "no object"}])
        check("nothing of the caller's reaches a build", log[0]["ci"] is None and log[0]["home"] != os.environ.get("HOME"))
        code, _, log = seen["branch"]
        check("a branch of its own holds what the case committed", code == 3 and log[0]["msg"] == "ref: refs/heads/work"
              and log[0]["ci"] == "true" and seen["log"] == "The pages of a case\n")
        check("a linked worktree is built", seen["linked"][2][0]["msg"] == "linked" and URL + "new.html" in seen["linked"][1])

    broken = tree(one_markup)
    check("a list broken in two is no list of two steps", not one_list(tight(one_markup), 2) and len(list(broken.all("ol"))) == 2)
    check("a block beside the list is in no step", not one_list(tight(beside_markup), 2, "listingblock"))
    check("a block in the first step is", one_list(tight(inside_markup), 2, "listingblock"))
    planted_blocks = adoc_blocks(planted_table)
    check("each adoc block is cut out under its element, and no other fence", planted_blocks == {
        "Page title": ["= A\n"], "Table": ["|===\n```\n\n### Not one\n|===\n"], "Two": ["a\n", "b\n"], "None": [], None: ["c\n"]})
    entry = {"has": ["<h1>A</h1>"], "hasnt": ["= A"]}
    check("a table and entries that answer each other have no fault", misfits({"Page title": ["= A\n"]}, {"Page title": entry}) == [])
    check("an element with no entry, or an empty one, an entry with no element, two blocks, none, and one under no element are faults",
          [fault.partition(":")[0] for fault in misfits(planted_blocks, {"Page title": entry, "Table": {"has": []}, "Gone": entry})]
          == ["Table", "Two", "Two", "None", "None", "an adoc block stands under no element", "Gone"])
    check("a table with no adoc block is a fault", misfits({}, {}) == ["the table holds no adoc block"])
    check("a fragment that is missing, and one that must not show, are faults", unlike("Page title", "<p>= A</p>", entry)
          == ["Page title: the page does not show <h1>A</h1>", "Page title: the page shows = A"]
          and unlike("Page title", "<h1>A</h1>", entry) == [])
    check("the texts put together by chance are the same on every run and under every Python", invented(6, 7) == INVENTED)
    check("a form in double quotes is the whole text of its brackets, and stands in no mark there",
          ways("link-text", '"a=b"') == ["a link", "before another"] and ways("link-text", "a, b") == list(PLACED["link-text"]))
    check("each case has its own sentence", len({assumed for assumed, _ in CASES.values()}) == len(CASES))
    print("check-sample selftest: %s" % ("%d failed" % len(failed) if failed else "all passed"))
    return 1 if failed else 0


planted_table = """# Page formats

### Page title

```markdown
# A
```

```adoc
= A
```

### Table

````adoc
|===
```

### Not one
|===
````

### Two

```adoc
a
```

```adoc
b
```

### None

## Another part

```adoc
c
```
"""
INVENTED = ["It’s “a” – Größe", "/order/x1 json / Orders json - NOTE", " ", "~/.lt/order", "a:Hello {TM}!", "  "]
one_markup = "<div><ol><li><p>a</p></li></ol></div><div><ol><li><p>b</p></li></ol></div>"
beside_markup = '<ol><li><p>a</p></li><li><p>b</p></li></ol><div class="listingblock"><pre>x</pre></div>'
inside_markup = '<ol><li><p>a</p><div class="listingblock"><pre>x</pre></div></li><li><p>b</p></li></ol>'


def main():
    parser = argparse.ArgumentParser(description=__doc__.partition("\n")[0])
    parser.add_argument("--antora")
    parser.add_argument("--case")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--keep")
    parser.add_argument("--selftest", action="store_true")
    given = parser.parse_args()
    for name in ("SIGTERM", "SIGHUP"):  # so that a check somebody stops removes its temporary folder
        signal.signal(getattr(signal, name), lambda number, _: sys.exit(128 + number))
    if given.selftest:
        return selftest()
    if not given.antora:
        parser.error("--antora is needed")
    return run(given.antora, only=given.case, record=given.record, keep=given.keep)


if __name__ == "__main__":
    sys.exit(main())
