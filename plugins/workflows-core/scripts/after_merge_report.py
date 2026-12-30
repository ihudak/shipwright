"""after_merge_report.py — the words of /workflows-core:after-merge: its questions, its report and its next step.

after-merge.py finds out what happened and keeps it in its plan, a dict; this module puts the plan in words and changes
nothing. It knows no git and reads no file, so after-merge.py's selftest holds each line it prints.

report(plan) is the whole report as far as the plan goes, one string a line. A line says what a user can use: no count of
zero, nothing twice, a repository's path once, ~ for the home folder. It ends with Next: and, where there are roles to
compare, Context:, save where next_step(plan) gives the facts by which next-phase-offer's *After the merge* finds the
step. asked(plan) are the questions to ask now, {"ask", "text", "stop"} each: ask names the command file's options, and
stop is the report of a run that ends there, where one of the options does.

A unit is the key of a merged item whose folder is known, or one whose newest code in a repository has still to merge (units).
Every command of the family leaves a resume pointer, so its step is the first of these there is:
  - while its newest code in a repository has still to merge, whatever else of it has merged: _to_merge's, the first check that
    has not run there, which belongs before that merge, or else what that pull request needs. Not where the unit's own
    pointer, below, opens with other work on its key, such as the fix a conformance run asked for or a check in a mode of its
    own (resume_pointers.py's _MODE), and is no older than that code: it is not ready to merge. Nor where such work stands in
    a note of any open pointer there (_noted), which a run that took the unit's own over left it in. A unit of which nothing has merged gets no step for the merge alone: the lines on what is
    open say that, and Next: does where no unit has another (_nothing_merged);
  - its own newest open resume pointer's, the one whose title ends on its key. A Next step line that opens with a command
    is the step, as it is written there, without a clause of CLAUSES known to be settled. Where that command is a check
    of work that has merged, the first that has not run stands for it, in the form that still works. Not where it has run
    since (_ran): a check by its records, any other by a branch this run holds for it on that key, or by a pointer it left,
    later than this one; nor where it is this command. Any other line can ask for the very merge this run found, so it stands
    in the pointer's own line, and the step sends there;
  - _above, where the folder holds any open pointer: another's step is not this unit's;
  - what next-phase-offer's routing graph gives, which a run reads and this module does not: None here.
"""
import os
import re
import shlex

COMMAND = "/workflows-core:after-merge"
CONFORM, SCAN = "/dev-workflows:conformance", "/security-workflows:scan"
NOTES = "/docs-workflows:release-notes"
BUILT_BY = ("/dev-workflows:implement", "/dev-workflows:fix")
LANES = {"PM": ("idea", "create-prd", "update-prd"), "PA": ("create-ard",), "PE": ("epics", "specify", "update-spec")}
# command: (the next-phase-offer part that holds its routing graph, the role who runs it)
ROLES = {"/product-workflows:" + name: (role.lower(), role) for role, names in LANES.items() for name in names}
ROLES.update({"/product-workflows:" + name: ("brd", "PM") for name in (
    "brd-build", "brd-intake", "brd-split", "prd-ground", "brd-interview", "brd-package", "brd-reconcile")})
ROLES.update({"/product-workflows:" + name: ("proposals", "PM") for name in ("prd-proposal", "brd-proposal")})
ROLES.update({name: ("dev", "Dev") for name in (
    *BUILT_BY, "/dev-workflows:design", "/dev-workflows:ready", "/docs-workflows:document", CONFORM, SCAN, NOTES)})
VERIFY = "--verify-fixes"  # the mode of a scan that reads the default branch, so that it comes after the merge
WITHOUT = " (without the security-workflows plugin, pass over it)"  # behind a scan: which plugins there are, nobody here sees
UNKNOWN = "cannot be told: no record names the command this work came from"
TITLED = {"pm": "PM", "pa": "PA", "pe": "PE", "dev": "Dev"}  # the lane a pointer's title ends on, as a role
ASKABLE = ("answered", "gitlab")  # the host_answers by which a cleanup pull request can be offered
SHOWN = 600  # characters of a pointer's next step
# The way on that settle gives for a stopped checkout, %s, in words that need no line before them; LOOK for any other.
UNBLOCK = {"put them aside, or commit them on another branch":
           "put the uncommitted changes in %s aside, or commit them on another branch",
           "finish it or abort it": "finish or abort the git operation in progress in %s",
           "wait until it has finished": "wait until the other git command in %s has finished",
           "let it finish, or, where it is over, run this in a new session":
           "let the other run in %s finish, or, where it is over, start a new session"}
LOOK = "put right what the line on %s names"
# Where a merge request that git does not show allows the delete of its branch: one that merged can have dropped a commit.
SAFE = "merged with all your commits, or was closed and you no longer need them"
# The commands that the report may name, git's, gh's or any other, each with what must stand before it: a closed list. The
# report names no other, since none may delete, move or overwrite: what a command does is settled when it is typed, and no line
# knows what the user has done by then. So it says what stands where, and the next run, which judges anew, does the work. Two
# take something, and say what in the words before them: worktree remove, only for one that is not there, and submodule deinit.
# reset touches no file: it takes back what git staged of one before it broke a move off. The last is no command to type but a
# call of the run's own, named in the reason why it failed.
_WORD = r"""(?:[^\s'"()]|'[^']*'|"[^"]*")+"""
FORMS = [re.compile(form.replace("AT", "git -C " + _WORD).replace("WORD", _WORD)) for form in (
    r"AT status(?: -u)?(?![\w-])", r"git status(?![\w-])", r"AT log -p --cc WORD(?: --not [0-9a-f]{12})?",
    r"AT switch --detach(?=, which takes )", r"git --git-dir WORD update-ref --no-deref HEAD HEAD(?=, which takes )",
    r"AT log -p --output=/dev/null WORD", r"AT worktree repair(?: <where it is now>)?(?=[,;.]|$)",
    r"git still has what was staged there, its commits on no branch and its submodules' commits: if you need none of that, run "
    r"(?:AT worktree unlock WORD, since it is locked, and then )?AT worktree remove WORD",
    r"save what you need of it, the files git ignores there too(?:(?!\bgit -|\bgit [a-z-]+ -).)*?, then run AT submodule deinit -- "
    r"WORD",
    r"Put each back with AT reset -- <file>, which touches no file, only what is staged of that one",
    r"AT fetch --refmap= --no-prune origin '\+refs/heads/\*:refs/remotes/origin/\*' && AT remote set-head origin -a",
    r"AT config --remove-section branch\.WORD", r"gh auth status", r"glab auth status",
    r"git [a-z][a-z-]*(?:(?!\bgit )[^;()])*?(?: exited \d+|, which runs the filter that applies to it, could not store it)?: "
    r"(?:fatal: |error: |git exited \d|the \d+ seconds for writing )")]
# What a command writes behind the next step of its pointer: each value next-phase-offer's table gives <merge-clause>, word for
# word, and what shows that all it waits for has happened: OWN, the merge of the request its own run opened; BROUGHT, only that
# the default branch has the pointer with work, since a run that wrote this one pushed nothing, so that a request of that branch
# is an earlier push's; None where nothing here does.
OWN, BROUGHT = "own", "brought"
CLAUSES = {
    "(once the pull request above is merged)": OWN,
    "(once you open the pull request for <branch> and it is merged)": OWN,
    "(once <default> is pushed to origin, the pull request for <branch> opened into it, and merged)": OWN,
    "(once <branch> is pushed, its pull request opened, and merged)": BROUGHT,
    "(once <branch> is pushed \u2014 this identity may not push to origin \u2014 its pull request opened, and merged)": BROUGHT,
    "(once <branch> is merged into the default branch \u2014 this specs repo has no remote, so no pull request will do it)": BROUGHT,
    "(once origin can be reached and <branch> is pushed, its pull request opened, and merged)": BROUGHT,
    "(once the deliverable staged on <branch> is committed, pushed and its pull request merged)": None,
    "(its inputs sit on <current>, unmerged \u2014 it waits until <current> reaches the default branch)": BROUGHT,
    "(the default branch changed its inputs after <current> was cut \u2014 merge the default branch into <current>, or run it "
    "from the default branch)": BROUGHT,
    "(the default branch changed its inputs since your local copy of it \u2014 pull <default>, then run it)": None,
    "(its inputs are already on the default branch \u2014 you can run it now)": None,
    "(once this run's artifacts reach the default branch \u2014 they are written but not there)": None,
    "(once this run's artifacts reach the default branch \u2014 the handoff did not finish)": None,
    "(once <branch>'s pull request, opened where it has none, is merged, or it is closed and <branch> deleted, and this run's "
    "artifacts reach the default branch)": None,
    "(once this phase's artifacts are on the default branch)": None}
_WAITS = re.compile(r"\b(?:once|until|after|when|if|before|merged?)\b")  # a word by which a step can hang on something
UNANSWERED = {"no-answer": "The hosting service did not answer, so git alone was asked. Where gh serves it: gh auth status",
              "capped": "The hosting service did not answer in time, so git alone was asked.",
              "malformed": "The hosting service's answer could not be read, so git alone was asked.",
              "cut": "There are 100 or more pull requests from branches of that name, forks' among them, and the newest 100 do "
                     "not settle it, so git alone was asked.",
              "gitlab": "GitLab gave no answer that settles it, so git alone was asked: it shows what has reached the default "
                        "branch, not whether a merge request is open or closed. GitLab answers through glab, its own client, logged in there: glab auth "
                        "status"}
# Behind the last of these, where the environment holds a token: forge.py's _others says for which server it is.
TOKENED = ("The GitLab token in this session's environment goes only to the server that GITLAB_HOST names, or else gitlab.com: where "
           "it is for another, set GITLAB_HOST beside it.")
# What a terminal obeys rather than shows: control characters, the marks that turn or join text, and lone surrogates.
_UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff\ud800-\udfff]+")


def short(path):
    """<path> with ~ for the home folder."""
    for home in (os.path.expanduser("~"), os.path.realpath(os.path.expanduser("~"))):
        if path == home or path.startswith(home + "/"):
            return "~" + path[len(home):]
    return path


def word(path):
    """<path> as one word of a shell command, short."""
    name = short(path)
    return "~/" + shlex.quote(name[2:]) if name.startswith("~/") else shlex.quote(path)


def _tilde(text):
    """<text> with ~ for the home folder in each path of it that no quote opens, since ~ is no path in quotes."""
    for home in (os.path.realpath(os.path.expanduser("~")), os.path.expanduser("~")):
        text = re.sub(r"(?<![\w'\"./-])%s(?=/)" % re.escape(home), "~", text)
    return text


def _shown(text):
    """A pointer's next step: whole up to SHOWN characters, and without the backticks a fenced block would show."""
    text = text.replace("`", "")
    if len(text) > SHOWN:
        text = (text[:SHOWN + 1].rpartition(" ")[0].rstrip() or text[:SHOWN]) + "\u2026 (the rest is in the file)"
    return text


def _command(plan):
    """This command, on the key the user typed."""
    return " ".join(filter(None, (COMMAND, plan["key"])))


def _last(folder):
    """<folder> by its last component, which names it."""
    return folder.rpartition("/")[2]


def _and(names):
    names = list(names)
    return " and ".join(filter(None, [", ".join(names[:-1])] + names[-1:]))


def _name(item):
    """What the report calls <item>: its pull request's number, else its branch."""
    return ("!%d" if item.get("gitlab") else "#%d") % item["pr"] if item["pr"] else item["branch"]


# ---- one item ----

def _unsure(item):
    """Whether <item>'s request was closed, and the hosting service did not say whether another replaced it: a later run asks
    again."""
    return item["state"] == "none" and item["evidence"] == "host" and item["host_answer"] != "answered"


def _state(item, got=None):
    """What became of <item>, and what it asks of the user; <got> is settle's entry for its branch."""
    state, default, branch, url = item["state"], item["default"], item["branch"], item["url"]
    gone = " (not named again)" if got and got["record"] == "removed" else ""
    late = ", on refs as last fetched" if item["offline"] and item["evidence"] == "git" else ""
    if state == "merged":
        if item["evidence"] == "git":
            return "merged, as git shows it%s%s" % (
                late, ": there is no pull request" if item["host_answer"] == "answered" else "")
        return "merged" if item["merged_into"] == default else "merged into %s, and its work is on %s%s" % (
            item["merged_into"], default, ", on refs as last fetched" if item["offline"] else "")
    if state == "open":
        return "OPEN%s \u2014 %s" % (", a draft" if item["draft"] else "", url)
    if state == "merged-elsewhere":
        return ("merged into %s; whether its work is on %s by now is not known, since origin did not answer \u2014 %s"
                if item["offline"] else "merged into %s, but its work is not on %s yet \u2014 %s") % (
                    item["merged_into"], default, url)
    if state == "closed" and item["host_answer"] == "gitlab":
        return "git does not show its work on %s, and %s stands neither here nor on origin: nothing is left to do%s%s" % (
            default, branch, gone, ". %s says whether it merged" % url if url else "")
    if state == "closed" and not item["pr"]:
        return "stands neither here nor on origin, and has no pull request: nothing is left to check" + gone
    if state == "closed":
        said = ("closed without merging \u2014 %s%s. If its work is still wanted, reopen it or open a new one, and once that "
                "has merged delete %s here yourself; if not, delete %s here and on origin" % (url, gone, branch, branch))
        if item["command"] == "/product-workflows:promote-decisions" and item["kind"] == "architecture":
            said += ("; then, once its kb/ pull request has merged, run /product-workflows:promote-decisions --outcomes, which "
                     "unmarks its team records")
        return said
    if item["host_answer"] == "gitlab" and not (item["offline"] and not url):
        return "git does not show its work on %s%s%s" % (default, late, (
            "%s \u2014 look at %s: merge it; or, where it %s, delete %s here and on origin" % (
                "; most likely it was closed or merged over two weeks ago" if item["dropped"] else "", url, SAFE, branch) if url
            else ", and shows no merge request for it \u2014 open one and merge it; or, where it merged with all your commits, or "
            "you no longer need them, delete the branch here and on origin"))
    look = " \u2014 look at " + url if url else ""
    if _unsure(item):
        return "closed without merging, and whether another pull request replaced it could not be told \u2014 " + url
    if item["host_answer"] == "unsafe-base":
        return "its pull request goes into a branch whose name this command does not handle" + look
    if item["host_answer"] != "answered":
        return "git does not show %s%s%s" % (
            "its work on " + default if item["host_answer"] == "gitlab" else "it merged", late, look)
    if _nothing_left(item):
        return ("no pull request, and no commit that %s lacks: git cannot tell whether its work was merged or given up. "
                "Delete it here and on origin, which loses no commit" % default)
    return ("no pull request \u2014 open one and merge it, or delete the branch here and on origin where its work is not "
            "wanted")


def _before_leaving(item, got):
    """What git would remove on the way off <item>'s branch, and what to do before; "" where nothing."""
    return "; %s. Before you leave %s, %s, then run this command again" % (
        got["first"][0], item["branch"], got["first"][1]) if got.get("first") else ""


def _look(item, got, gone):
    """Why the branch stays though git, or the hosting service, shows it merged, and the commits to read before it goes: an
    amended one looks no other than one that was dropped in review, and one that was taken back is no work of the sum."""
    (n, alone), default, branch = got["look"], item["default"], item["branch"]
    host, them = item["evidence"] == "host" and not (got["replaced"] or got["refused"]), "it" if n == 1 else "them"
    why = "%d later commit%s on it, which%s nothing that %s lacks" % (
        n, *(("", " changes") if n == 1 else ("s", " together change")), default) if host else "%s, and %d commit%s here %s not on " \
        "%s %s" % ("its pull request got other commits before it merged" if got["replaced"] else
                   "git shows it merged but would not delete it", n, *(("", "is") if n == 1 else ("s", "are")), default,
                   "as you pushed " + them if got["ahead"] else "by name")
    if alone:
        why += ". No other branch or tag holds %s" % (them if alone == n else "%d of them" % alone)
    return "%s. Look at %s: git -C %s log -p --cc %s..%s%s \u2014 %s" % (
        why, them, word(item["repo_path"]), item["default_ref"], branch, " --not " + item["merged_head"][:12] if host else "",
        (_before_leaving(item, got)[len("; "):] or _tilde(got["held"])) if got["at"] else
        "and if you need none of %s, delete %s here yourself%s" % (them, branch, gone))


def _done(item, got):
    """What settle did with the branch of the merged <item>; <got> is that branch's entry."""
    branch, origin = item["branch"], item["evidence"] == "host"
    it, n = branch if item["pr"] else "it", item["later"] or got["ahead"]
    later, them = "%d later commit%s on it" % (n, "" if n == 1 else "s"), "it" if n == 1 else "them"
    gone = " (not named again)" if got["record"] == "removed" else ""
    if got["deleted"]:
        return "deleted " + it if item["pr"] else "deleted"
    if got["elsewhere"]:
        return "not in this clone, nor the commit that was pushed: another clone at this path, as another container's, may have it"
    if got["kept"] is None:
        said = "%s is gone here already" % it if item["pr"] else "gone here already"
        return said + ("; %s, on origin, not merged: open a pull request for %s%s" % (later, them, gone) if item["later"]
                       else "")
    if item.get("lacks"):  # so what is later on it is not known either; _lacking has the way on
        return "kept %s: %s" % (it, got["kept"])
    if got["look"]:
        return "kept %s: %s" % (it, _look(item, got, gone))
    if item["later"] or got["ahead"] and origin:
        return "kept %s: %s, %s \u2014 push it and open a pull request %s%s" % (
            it, later, *(("session files only", "to keep them") if got["session"] else ("not merged", "for " + them)), gone)
    look = "" if not (item["loose"] and item["url"]) else (
        ". Where %s shows it merged with all your commits, or you no longer need them, delete %s here yourself" % (
            item["url"], branch) + _before_leaving(item, got))
    return "kept %s: %s%s" % (it, _tilde(got["kept"]), look)


# ---- the repositories ----

def _repos(plan):
    return plan["settled"]["repos"] if plan["settled"] else []


def _entry(plan, item):
    """(settle's entry for <item>'s repository, the one for its branch); (None, None) where settle has none."""
    for entry in _repos(plan):
        if entry["repo_path"] == item["repo_path"]:
            for got in entry["branches"]:
                if got["branch"] == item["branch"]:
                    return entry, got
    return None, None


def _header(plan, items):
    """The line of the repository <items> are of: which it is, and what settle did with the checkout itself."""
    entry = next((e for e in (_entry(plan, i)[0] for i in items if i["state"] == "merged") if e), None)
    kind, where, default = items[0]["kind"], short(items[0]["repo_path"]), items[0]["default"]
    line = "%s  %s" % (kind, where)
    if entry is None:
        return line
    if entry["stopped"]:
        return "%s \u2014 nothing cleaned up: %s" % (line, "; ".join(filter(None, (_tilde(entry["stayed"]), entry["way"]))))
    if entry["stayed"]:
        return "%s \u2014 %s" % (line, entry["stayed"])
    return "%s \u2014 on %s, %s" % (line, default, "up to date" if entry["pulled"] else
                                "not brought up to date: " + _tilde(entry["pull_error"]))


def _groups(plan):
    """<plan>'s items by repository, each group and each item in the order check gave them."""
    groups = {}
    for item in plan["items"]:
        groups.setdefault(item["repo_path"], []).append(item)
    return groups.values()


def _repositories(plan):
    lines = []
    for items in _groups(plan):
        lines.append(_header(plan, items))
        for item in items:
            entry, got = _entry(plan, item)
            text = "  %s  %s" % (_name(item), _state(item, got))
            if item["above"]:
                text += " \u2014 for %s, above %s" % (item["key"], plan["key"])
            if item["state"] == "merged" and plan["settled"]:
                if got is None:
                    text += " \u2014 not cleaned up"
                elif not (entry["stopped"] and got["kept"] and not (item["later"] or got["ahead"])):
                    text += " \u2014 " + _done(item, got)
            lines.append(text)
        entry = next((e for e in (_entry(plan, i)[0] for i in items) if e), None)
        if entry:
            lines += ["  " + _tilde(note) for note in entry["notes"]]
    return lines


# ---- what is left to do, and what was left alone ----

def _needs(plan):
    """What the user has to do before a later run can finish, one imperative each, those of the unit's own first."""
    items = sorted((i for i in plan["items"] if i["state"] not in ("merged", "closed")), key=lambda i: i["above"])
    opened = [_name(i) for i in items if i["state"] == "open" and not i["draft"]]
    return ["merge " + _and(opened)] * bool(opened) + [_wants(i) for i in items if i["state"] != "open" or i["draft"]]


def _wants(item):
    """What an unmerged <item> needs, as an imperative."""
    if item["state"] == "open":
        return ("settle what holds %s back, mark it ready and merge it" if item["draft"] else "merge %s") % _name(item)
    if item["state"] == "merged-elsewhere":
        return "see that origin can be reached from " + short(item["repo_path"]) if item["offline"] \
            else "bring %s into %s" % (item["merged_into"], item["default"])
    if item["host_answer"] == "gitlab" and item["pr"]:
        return "merge %s; or, where it %s, delete %s here and on origin" % (_name(item), SAFE, item["branch"])
    if item["host_answer"] not in ("answered", "gitlab"):
        return "look at " + (_name(item) if item["pr"] else "the pull request of " + item["branch"])
    return ("delete %s here and on origin" if _nothing_left(item) else "open a pull request for %s and merge it") \
        % item["branch"]


def _before(item):
    """Behind a check, that it belongs before <item>'s merge, which may have come where the hosting service was silent."""
    if item["state"] == "open":
        return ", before you merge " + _name(item)
    if item["state"] == "merged-elsewhere":
        return ", before you bring %s into %s" % (item["merged_into"], item["default"])
    if item["host_answer"] not in ("answered", "gitlab"):
        return ", before you merge %s, if it is still open" % (_name(item) if item["pr"] else "a pull request of " + item["branch"])
    return ", before you " + _waits(item)


def _waits(item):
    """What has to come before a command that needs <item> merged, as an imperative."""
    return "merge %s, if it is still open" % _name(item) if item["host_answer"] == "gitlab" and item["pr"] else _wants(item)


def _nothing_left(item):
    """Whether <item>'s branch holds nothing that could still be merged."""
    return item["state"] == "none" and item["host_answer"] == "answered" and item["later"] == 0 and not item["offline"]


def _no_merge(item):
    """Whether nothing of <item> is known to be left to merge, so that no check comes before that: what it needs comes first."""
    return _nothing_left(item) or _unsure(item)


def _again(plan, steps):
    """The line that says when to run this command again, where something is left. Not where Next: says it."""
    left = [i for i in plan["items"] if i["state"] not in ("merged", "closed") and not i["above"]]
    stopped = any(e["stopped"] for e in _repos(plan))
    if not left and not stopped or not _merged(plan) and not any(s["commands"] for s in steps):
        return []
    opened = [_name(i) for i in left if i["state"] == "open"]
    when = "%s ha%s merged" % (_and(opened), "s" if len(opened) == 1 else "ve") if len(opened) == len(left) \
        and not stopped else "what stands above is settled"
    return ["Run %s again once %s." % (_command(plan), when)]


def _held(plan):
    """What Next: says where nothing was cleaned up, since each repository of merged work was stopped and a later run can
    finish it: what unblocks the first. That run says the rest. None otherwise."""
    entries = [_entry(plan, i)[0] for i in _merged(plan)] if plan["settled"] else []
    if not entries or not all(e and e["stopped"] for e in entries):
        return None
    way, there = entries[0]["way"], entries[0]["default_at"]
    return "%s, then run %s again" % (way if there or way.startswith(("run git ", "use ")) else UNBLOCK.get(way, LOOK) % short(
        entries[0]["repo_path"]), _command(plan))


def _lacking(plan):
    """What a partial clone could not compare, and the command that fetches it."""
    return [line for item in plan["items"] if item.get("lacks") for line in (
        "%s is a partial clone, and this run fetched none of the files it lacks, so git could not tell whether the work of %s "
        "is on %s. Run this, then the command again:" % (short(item["repo_path"]), item["branch"], item["default"]),
        "  git -C %s log -p --output=/dev/null %s" % (word(item["repo_path"]), item["lacks"]))]


def _records(plan):
    """The records to delete by hand, each of an item no later run may be able to finish."""
    out = []
    for item in plan["items"]:
        entry, got = _entry(plan, item)
        stuck = item["state"] in ("none", "merged-elsewhere") or got is not None and got["record"] == "kept" and (
            not entry["stopped"] and not (got["look"] or got["at"] or item.get("lacks") or item["loose"] and item["url"]))
        if stuck and item["path"] and not _unsure(item):
            out.append("  %s \u2014 %s" % (item["branch"], short(item["path"])))
    return ["To stop hearing of one, delete its record:"] + out if out else []


def _left_alone(plan):
    """The records skipped, and those of other projects."""
    skipped = plan["skipped"] + (plan["settled"] or {"skipped": []})["skipped"]
    gone = [s for s in skipped if s.get("gone")]
    lines = [] if not gone else [
        "Not here, so not checked: most often another container's, which cleans up its own. Where a clone is gone for "
        "good, delete the record:"]
    lines += ["  %s in %s \u2014 %s" % (s["branch"], short(s["repo_path"]), short(s["path"])) for s in gone]
    lines += ["Skipped: %s%s" % (_tilde(s["reason"]), " (%s)" % short(s["path"]) if s["path"] else "")
              for s in skipped if not s.get("gone")]
    for other in plan["elsewhere"]:
        n = len(other["records"])
        lines.append("Left for another project, %s: %d recorded branch%s \u2014 run %s where $SPECS_PATH is its specs "
                     "repository." % (short(other["specs"]), n, "" if n == 1 else "es", _command(plan)))
    return lines


# ---- what was looked at: the checks, the resume pointers ----

def _merged(plan):
    return [i for i in plan["items"] if i["state"] == "merged"]


def units(items):
    """The keys of the merged <items>, the newest first, then those whose newest code in a repository has still to merge."""
    waiting = [i["key"] for i in items if i["key"] and not i["above"] and i["state"] != "merged" and not _no_merge(i)
               and i in newest_code(items, i["key"])]
    return list(dict.fromkeys([i["key"] for i in reversed(items) if i["key"] and i["state"] == "merged"] + waiting[::-1]))


def placed(items, key):
    """Those of <items> that say where the folder of <key>, one of units, is: its merged ones, or any where none is."""
    own = [i for i in items if i["key"] == key and i["state"] != "closed"]
    return [i for i in own if i["state"] == "merged"] or own


def _folder(plan, key):
    return next((i["folder"] for i in placed(plan["items"], key) if i["folder"]), None)


def newest_code(items, key):
    """The newest code pull request of <key> in each repository, closed ones aside."""
    return list({i["slug"]: i for i in items if i["key"] == key and i["kind"] == "code" and i["state"] != "closed"
                 and i["command"] in BUILT_BY}.values())


def _code(plan, key):
    """[(item, its {conformance, scan}, None where they were not looked at)] for newest_code's items."""
    return [(item, plan["looked"]["checks"].get("%s %s" % (key, item["slug"]))) for item in newest_code(plan["items"], key)]


def _epic(plan, key):
    """Whether <key> is an Epic's: every key met here is one, save a PRD folder's own."""
    return key not in [folder["key"] for folder in plan["looked"]["folders"].values()] + [
        i["key"] for i in plan["items"] if i["folder"] and i["folder"] == i["unit_folder"]]


def _scan_of(plan, item):
    """The scan of merged work: it reads the checkout as it stands, so the line says where that is not enough."""
    entry, _ = _entry(plan, item)
    where, wait = item["repo_path"], ", once %s there is up to date" % item["default"]
    if entry and entry["default_at"]:
        where = entry["default_at"]
    elif entry and entry["stayed"] is None and entry["pulled"]:
        wait = ""
    elif not entry or entry["stayed"]:
        wait = ", once it is on an up-to-date " + item["default"]
    return "%s %s (Security Engineer)%s" % (SCAN, where, wait)


def _missing(plan, key):
    """({"not-run": [line], "unknown": [line]}, the roles those lines name, the first check that has to run before a merge, one
    that has not run before one that may have: (its line, whether it has not run, its command), or None) for the unit <key>."""
    lines, roles, first = {"not-run": [], "unknown": []}, [], None
    code, epic = [(i, said) for i, said in _code(plan, key) if said], _epic(plan, key)
    waits = {id(i): i["state"] != "merged" for i, _ in code}
    for answer in ("not-run", "unknown"):
        here = [i for i, said in code if said["conformance"] == answer and (epic or not waits[id(i)]) and not _no_merge(i)]
        if here:
            role = "Dev" if epic else "PE"
            where = " for " + _and(i["slug"].rpartition("/")[2] for i in here) if len(code) > 1 else ""
            before = next((_before(i) for i in here if waits[id(i)]), "")
            lines[answer].append("%s %s (%s)%s%s" % (CONFORM, key, role, where, before))
            roles.append(role)
            first = first or ((lines[answer][-1], answer == "not-run", CONFORM) if before else None)
        for item in [i for i, said in code if said["scan"] == answer and not _no_merge(i)]:
            if waits[id(item)]:
                line = "%s %s (Dev), from %s%s" % (SCAN, key, short(item["repo_path"]), _before(item))
                first = first or (line, answer == "not-run", SCAN)
            else:
                line = _scan_of(plan, item)
            lines[answer].append(line)
            roles.append("Dev" if waits[id(item)] else "Security Engineer")
    return lines, roles, first


def _check_lines(plan):
    out, stale = [], " (as last fetched)" if plan["specs_offline"] else ""
    for key in units(plan["items"]):
        lines = _missing(plan, key)[0]
        for answer, opening in (("not-run", "Not run on"), ("unknown", "Could not tell whether these ran on")):
            if lines[answer]:
                out.append("%s %s's latest recorded work%s:" % (opening, key, stale))
                out += ["  " + line for line in lines[answer]]
    def left(key):
        """Whether a record of <key>'s stays. What no record names, a run on that key looks for only once none does."""
        return any(i["path"] and ((i["key"] or "") + "-").startswith(key + "-") and (
            i["state"] not in ("merged", "closed") or (_entry(plan, i)[1] or {}).get("record") == "kept")
            for i in plan["items"])

    for key, names in plan["looked"]["repos"].items():
        if names and not _code(plan, key):
            away = [name for name in names if name != plan["here"]]  # where this run has not looked for them
            where = "a checkout of " + _and(away) if away != names else "a checkout of one" if away[1:] else \
                "that repository's checkout"
            out.append("The code of %s is in %s: no pull request of it is recorded here, as after a clean-up, so its checks, "
                       "conformance and the security scan, were not looked at.%s" % (key, _and(names), "" if left(key) or not away
                       else " Where a merged branch of it still stands in %s, run %s %s there." % (where, COMMAND, key)))
    return out


def _unlooked(plan):
    """[{key, what: what of it could not be looked at, why, way: the way on, later: whether a later run could, ask: whether a
    clean-up can take what such a run would need}], for each of units."""
    out, specs, looked = [], plan["specs"], plan["looked"]
    for key in units(plan["items"]):
        code = [i for i, said in _code(plan, key) if said is None and not _no_merge(i)]
        own = placed(plan["items"], key)
        blind = not any(i["folder"] and not looked["folders"][i["folder"]]["failed"] for i in own)
        what = ["missed checks in " + _and(i["slug"].rpartition("/")[2] for i in code)] * bool(code)
        what += ["resume pointers"] * blind
        if not what:
            continue
        item = (code or own)[-1]
        failed = looked["failed"].get("%s %s" % (key, item["slug"])) or (
            looked["folders"][item["folder"]]["failed"] if item["folder"] else None)
        if not item["specs"] and item["kind"] != "specs":
            why, way, later = ("its record does not say which specs repository %s is in, and no later run can tell" % key,
                               "look at the %s of %s yourself" % (_and(what), key), False)
        elif specs["why"]:
            why, later = specs["why"], True
            whose = item["specs"] or ""
            way = specs.get("fix") or "set $SPECS_PATH to " + (short(whose) if whose.startswith("/") else "the top level of " + (
                "your clone of " + whose if whose else "the specs repository that holds " + key))
        elif not item["folder"]:
            why, later = "no one folder on the specs repository's default branch carries " + key, True
            way = "see to it that one folder there carries " + key
        else:
            why, way, later = failed or "it could not be read", LOOK % key, True
        out.append({"key": key, "what": _and(what), "why": _tilde(why), "way": way, "later": later,
                    "ask": any(i["state"] == "merged" for i in (own if blind else code))})
    return out


def _folders(plan):
    """The folders whose open resume pointers the report names: those of units, or, with nothing merged, the key's."""
    found = list(dict.fromkeys(filter(None, (_folder(plan, key) for key in units(plan["items"])))))
    return found or ([] if _merged(plan) else list(plan["looked"]["folders"]))


def _pointer_lines(plan, steps):
    """The open pointers of each folder. A pointer's items lean on each other, and one that names no key can be the one
    that matters most, so none is copied out of it: they are counted, as notes, since some only say what was decided."""
    out, taken = [], {(s["folder"], s["pointer"]): s["why"] for s in steps if s["pointer"]}
    for folder in _folders(plan):
        pointers = plan["looked"]["folders"][folder]["pointers"]
        if pointers:
            out.append("Open resume pointers in %s/dev-workflows:" % folder)
        for pointer in sorted(pointers, key=lambda p: p["at"] or "", reverse=True):
            step = taken.get((folder, pointer["name"])) or "next step: " + _shown(pointer["next"])
            whose = ", ".join(filter(None, (pointer["title"], pointer["day"])))
            line = "  %s \u2014 %s: %s" % (pointer["name"], whose, step)
            if pointer["items"]:
                line += "; %d note%s before you act on it" % (
                    pointer["items"], ": read it" if pointer["items"] == 1 else "s: read them")
            out.append(line)
    return out


def _open(plan):
    """How many open pointers the report names."""
    return sum(len(plan["looked"]["folders"][folder]["pointers"]) for folder in _folders(plan))


def _above(plan):
    """What says where the work stands, for a unit with no step of its own beside an open pointer."""
    return "the resume pointer above says where the work stands" if _open(plan) == 1 else \
        "the resume pointers above say where the work stands"


def _cleanup_lines(plan):
    """What became of the superseded resume pointers, from as many as are worth a pull request."""
    got = plan["cleanup"]
    if not got:
        return []
    if got["failed"]:
        return ["Resume pointers: the superseded ones could not be counted: " + _tilde(got["failed"])]
    done, due = got["opened"], got["due"]
    if done and done["error"] is None:
        return ["Resume pointers: %s deletes %s \u2014 merge it when you like, nothing waits for it" % (
            done["url"], _and("%d superseded ones in %s" % (f["count"], _last(f["folder"])) for f in done["folders"]))]
    if done:
        return ["Resume pointers: not cleaned up: %s%s" % (
            _tilde(done["error"]), " (%s was pushed)" % done["branch"] if done["branch"] else "")]
    counted = _and("%d superseded ones in %s" % (n, _last(folder)) for folder, n in due.items()) if due else None
    if not due:
        return []
    if got["pending"]:
        return ["Resume pointers: " + ("a cleanup pull request is open already \u2014 " + got["pending"]
                                      if got["host_answer"] != "gitlab" else
                                      "an earlier cleanup branch stands on origin, %s: merge it, or delete it there, before "
                                      "another is offered" % got["pending"])]
    if got["host_answer"] not in ASKABLE:
        return ["Resume pointers: %s could be deleted; none is offered, since whether a cleanup pull request is open "
                "already could not be told" % counted]
    return ["Resume pointers: %s left for now" % counted]


# ---- the next step ----

def _first(plan):
    """{a unit's key or a command: what has to merge before a command on that key, or before that command}."""
    out = {}
    for item in plan["items"]:
        if item["state"] in ("merged", "closed") or _nothing_left(item):
            continue
        names = [item["key"]] if item["kind"] == "specs" and item["key"] else []
        if not item["key"] and item["branch"].startswith("kb/"):
            names = ["/product-workflows:harvest-decisions", "/product-workflows:promote-decisions"]
        elif not item["key"] and item["command"] in ("/product-workflows:apply-decisions",
                                                     "/product-workflows:promote-decisions"):
            names = [item["command"]]
        out.update({name: _waits(item) for name in names if name not in out})
    return out


def _ran(plan, command, key, since):
    """Whether an item of this run, or a resume pointer (ran), says that <command> ran on <key> after the instant <since>. A
    record holds a branch's newest push alone, so /fix's says that /implement ran."""
    since = _by(since)
    names = BUILT_BY if command == BUILT_BY[0] else (command,)
    left = [folder["ran"].get("%s %s" % (name.rpartition(":")[2], key), "") for name in names
            for folder in plan["looked"]["folders"].values()]
    return any(i["command"] in names and i["key"] == key and i["state"] != "closed"
               and (not i["at"] or not since or i["at"] > since) for i in plan["items"]) or bool(since) and max(left, default="") > since


def _by(at):
    """The latest instant that <at>, when a pointer was written, can stand for: one that gives a day alone reads as midnight,
    and can be of any hour of it."""
    return at[:11] + "23:59:59Z" if at and at.endswith("T00:00:00Z") else at


def _own_pointer(plan, key):
    """The unit's own newest open pointer, or None."""
    folder = _folder(plan, key)
    own = [p for p in plan["looked"]["folders"][folder]["pointers"] if p["key"] == key] if folder else []
    return max(enumerate(own), key=lambda p: (p[1]["at"] or "", p[0]))[1] if own else None


def _already(plan, key, text):
    """The pull requests that <text>, the unit <key>'s, names and this run found merged: any by its address, and one of the
    unit's own by its number, where that can mean no other."""
    def holds(pattern):
        return re.search(pattern + r"(?!\d)", text)

    out = []
    for item in [i for i in _merged(plan) if i["pr"]]:
        sole = item["key"] == key and len([i for i in plan["items"] if i["pr"] == item["pr"]]) == 1 \
            and not holds("/(?:pull|merge_requests)/%d" % item["pr"])
        if item["url"] and holds(re.escape(item["url"])) or sole and holds(r"(?<!\w)" + re.escape(_name(item))):
            out.append(_name(item))
    return list(dict.fromkeys(out))


def _clause(value):
    """<value> of CLAUSES as a pattern, with what stands before it; each placeholder is one word, the same one each time."""
    out, seen = r"\s*", set()
    for part in re.split(r"(<[a-z]+>)", value):
        name = part[1:-1]
        out += re.escape(part) if part[:1] != "<" else "(?P=%s)" % name if name in seen else r"(?P<%s>\S+)" % name
        seen.add(name)
    return out


def _stands(plan, key, pointer, lead):
    """The step of <pointer>, the unit <key>'s, which opens with <lead>, as it stands now: without a merge clause that waits
    for the very request which check knows to be the pointer's own (request), where that has merged or _with_merge puts it in
    front. A clause that names a branch goes by that too. One that stands twice waits for two requests, and nothing says
    which of them it knows."""
    own = [i for i in plan["items"] if i["kind"] == "specs" and i["key"] == key]
    front = next((i for i in own if i["state"] not in ("merged", "closed") and not _nothing_left(i)), None)
    text, request = pointer["next"].replace("`", ""), pointer.get("request")
    if not request or not request["merged"] and not (front and front["branch"] == request["branch"] and lead[1] == key):
        return _shown(text)
    # With no branch named, the default branch has the pointer with work.
    branches = [request["branch"]] if request["branch"] else [i["branch"] for i in own if i["state"] == "merged"]
    shown = (OWN,) if request["branch"] else (OWN, BROUGHT)

    def told(match):
        branch = next(filter(None, map(match.groupdict().get, ("branch", "current"))), None)
        return "" if not branch or branch in branches else match.group(0)

    for pattern in [_clause(value) for value, by in CLAUSES.items() if by in shown]:
        text = re.sub(pattern, told, text) if len(re.findall(pattern, text)) == 1 else text
    return _shown(text)


def _source(plan, key, pointer, text):
    """Where <text>, a step, is from; with a condition in it, also which merges of the unit it was written before."""
    said = "from the resume pointer of " + pointer["day"] if pointer["day"] else "from its resume pointer"
    since = [_name(i) for i in _merged(plan) if i["key"] == key and i["merged_at"] and pointer["at"]
             and i["merged_at"] > pointer["at"]]
    return " \u2014 %s%s" % (said, ", written before %s merged" % _and(since) if since and _WAITS.search(text) else "")


def _role(plan, command, key):
    """Who runs <command> on <key>, None where that is not known."""
    if command == CONFORM and key:
        return "Dev" if _epic(plan, key) else "PE"
    if command == SCAN:
        return "Dev" if key else "Security Engineer"
    if command == NOTES:
        folders = plan["looked"]["folders"].values()
        built = [f["built"] for f in folders if f["key"] == key] or [f["built"] for f in folders]
        return "Dev" if any(built) else "PM"
    return ROLES.get(command, (None, None))[1]


def _overtaken(pointer, items):
    """Whether each of <items>, a unit's code, was pushed after <pointer> was written, by a run of which that one says
    nothing."""
    at = _by(pointer["at"])
    return bool(at) and all(i["at"] and i["at"] > at for i in items)


def _noted(plan, key, items):
    """[(what a note asks for on the unit <key> before its code <items> merges, as a line, its command as _role takes it,
    whether it surely does)] off the open pointers of the folder, the newest first. A run that reads an open pointer takes
    it over, whatever unit it is of, and carries what is open there as a note, so any of them can hold the fix that a scan
    queued. A note that does not say since when it waits can speak of a run that is over, and a /dev-workflows:implement can
    be meant for another repository."""
    out, folder = [], plan["looked"]["folders"].get(_folder(plan, key), {"pointers": []})
    for pointer in sorted(folder["pointers"], key=lambda p: p["at"] or "", reverse=True):
        for name, on, mode, waits in pointer["carried"]:
            if on != key or not (name in BUILT_BY or name == SCAN and mode not in (None, VERIFY)) or _overtaken(pointer, items) or (
                    not mode and _ran(plan, name, key, pointer["at"])):
                continue
            command, sure = (name, None if mode else key), waits and name != BUILT_BY[0]
            line = "%s (%s)" % (" ".join(filter(None, (name, key, mode))), _role(plan, *command))
            out.append(((line + ", which %s above still asks for" if sure else "where %s above still asks for it: " + line)
                        % pointer["name"], command, sure))
    return out


def _to_merge(plan, key, item, waiting):
    """(the step of the unit <key>, whose code <item> has still to merge, its commands). A merge that comes first loses what
    belongs before it, the scan of a unit's own change for good, so it is the step only where each check is known to have run:
    before it stand the work that a note asks for, then the first check that has not run, then what keeps this run from
    looking, then the first that git cannot tell of, and last a note that may ask for work."""
    if _no_merge(item):
        return _wants(item), []
    code = [i for i, _ in _code(plan, key) if i["state"] != "merged" and not _no_merge(i)]
    line, owed, command = _missing(plan, key)[2] or (None, False, None)
    unseen = next((u for u in _unlooked(plan) if u["key"] == key), None)
    noted = sorted(_noted(plan, key, code), key=lambda n: not n[2])
    if noted and (noted[0][2] or not line and not unseen):
        return _with_merge(waiting, (noted[0][1][0], key), noted[0][0] + _before(item)), [noted[0][1]]
    if line and (owed or not unseen):
        # A conformance run gates its unit's documents, and a scan none.
        line = _with_merge(waiting, (command, key), line) if command == CONFORM else line + WITHOUT
        return line if owed else "where it has not run yet: " + line, [(command, key)]
    if unseen:
        return unseen["way"] + (", then run %s again" % _command(plan) if unseen["later"] else "") + _before(item), []
    return _wants(item), []


def _steps(plan):
    """The step of each unit, in the order of units: {key, folder, step, text, commands, command, role, pointer, why}. step is
    the line the report prints, None where the routing graph decides; text is that line without its source; command is the
    unit's recorded one, and role who ran it, or else whose pointer the step is from; why says, in the pointer's own line,
    what became of its next step."""
    out, waiting = [], _first(plan)
    for key in units(plan["items"]):
        items, code = [i for i in plan["items"] if i["key"] == key], _code(plan, key)
        to_merge = sorted((i for i, _ in code if i["state"] != "merged"), key=_no_merge)
        if not to_merge and not _folder(plan, key):
            continue
        command = next((i["command"] for i in reversed(items) if i["state"] == "merged" and i["command"] in ROLES), None)
        got = {"key": key, "folder": _folder(plan, key), "step": None, "text": None,
               "commands": [], "command": command, "role": _role(plan, command, key), "pointer": None, "why": None}
        pointer = _own_pointer(plan, key)
        lead = tuple(pointer["commands"][0]) if pointer and pointer["opens"] else None
        # A check in a mode of its own is other work: that the check has run says nothing of it, nor does a later run's name.
        mode = lead and pointer["mode"]
        check, since = lead and lead[0] in (CONFORM, SCAN) and not mode, lead and not mode and _ran(plan, *lead, pointer["at"])
        got["role"] = got["role"] or pointer and TITLED.get(pointer["role"]) or (
            _role(plan, to_merge[0]["command"], key) if to_merge else None)
        work = lead and lead[1] == key and not check and lead[0] != COMMAND and mode != VERIFY and not since \
            and not _overtaken(pointer, to_merge)
        if to_merge and not work:
            got["text"], got["commands"] = _to_merge(plan, key, to_merge[0], waiting)
            got["step"] = got["text"]
            if got["text"] == _wants(to_merge[0]) and not any(i["state"] == "merged" for i in items):
                continue
        elif pointer:
            got["pointer"], over = pointer["name"], "its next step has run since: " + _shown(pointer["next"])
            if pointer["next"] == "PRD fully processed":
                got["step"] = got["text"] = "nothing follows in the pipeline"
                got["why"] = "PRD fully processed"
            elif not lead:  # its commands are not taken: which of them comes next is a guess
                done = _already(plan, key, pointer["next"])
                got["step"] = got["text"] = "what %s above still leaves to do%s" % (
                    "the resume pointer" if _open(plan) == 1 else pointer["name"],
                    "; %s, which it names, ha%s merged" % (_and(done), "s" if len(done) == 1 else "ve") if done else "")
            elif check and lead[1] == key and code:
                lines = _missing(plan, key)[0]
                line = next(iter(lines["not-run"] + lines["unknown"]), None)
                got["why"] = "its next step is a check, named above" if line else over
                if line:
                    got["commands"] = [(line.split(" ")[0], key if " %s (" % key in line else None)]
                    got["step"] = got["text"] = _with_merge(waiting, got["commands"][0], line)
            elif since:
                got["why"] = over
            elif lead[0] == COMMAND:
                got["pointer"] = None
            else:
                got["why"], got["commands"] = "its next step stands below", [tuple(c) for c in pointer["commands"]]
                got["commands"][:1] = [(lead[0], None)] if mode else [lead]  # which is not the role a scan of a key has
                text = _stands(plan, key, pointer, lead)
                got["text"] = _with_merge(waiting, lead, text)
                got["step"] = got["text"] + _source(plan, key, pointer, text)
        if got["step"] is None and plan["looked"]["folders"][got["folder"]]["pointers"]:
            got["step"] = got["text"] = _above(plan)
        elif got["step"] is None and command is None:
            named = any(i["state"] == "merged" and i["command"] for i in items)
            got["step"] = got["text"] = "nothing follows in the pipeline" if named else UNKNOWN
        out.append(got)
    return out


def _with_merge(waiting, command, line):
    """<line>, which opens with <command>, (command, key), and what has to merge first by <waiting> (_first): on its own
    key before it, on a key above that after it, since each command gates its own inputs."""
    own = waiting.get(command[1]) or waiting.get(command[0])
    above = max((k for k in waiting if command[1] and command[1].startswith(k + "-")), key=len, default=None)
    return (own + ", then " if own else "") + line + (
        " \u2014 %s first where it needs what that carries" % waiting[above] if above else "")


def _keyless(plan):
    """The merged items with no key whose command has a next step of its own, the newest first, each command once."""
    found = [i for i in reversed(_merged(plan)) if not i["key"] and i["command"] and i["kind"] != "code"]
    return list({i["command"]: i for i in reversed(found)}.values())[::-1]


def next_step(plan):
    """The facts by which *After the merge* finds the step, or None where the report ends with it already."""
    steps, keyless = _steps(plan), _keyless(plan)
    if _held(plan) or not keyless and not any(s["step"] is None for s in steps):
        return None
    units = []
    for s in steps:
        code = _code(plan, s["key"])
        items = [i for i in plan["items"] if i["key"] == s["key"]]
        since = max((n for n, i in enumerate(items) if i["state"] == "merged" and i["command"] == s["command"]), default=0)
        units.append({
            "key": s["key"], "step": s["step"], "command": s["command"], "lane": ROLES.get(s["command"], (None,))[0],
            "role": s["role"], "folder": s["folder"],
            "code_merged": all(i["state"] == "merged" for i, _ in code) if code else None,
            "ran": sorted({i["command"] for i in items[since + 1:] if i["command"] and i["state"] != "closed"})})
    return {"units": units, "first": _first(plan), "specs": plan["specs"]["path"], "default_ref": plan["specs"]["ref"],
            "keyless": [{"command": i["command"], "role": "Dev" if i["kind"] == "docs" else "PA",
                         "repo_path": i["repo_path"], "adr_here": any(
                             x["command"] == i["command"] and x["kind"] == "architecture" for x in plan["items"])}
                        for i in keyless]}


def _nothing_merged(plan):
    """What Next: says on a run that found nothing merged, and no unit with a step before its merge."""
    needs = _needs(plan)
    if needs:
        return "%s, then run %s again" % (needs[0], _command(plan))
    given_up = next((i for i in plan["items"] if i["state"] == "closed" and i["key"]
                     and (not i["pr"] or i["host_answer"] == "gitlab")), None)
    if given_up:
        return "cannot be told for %s: nothing shows that %s was merged" % (given_up["key"], given_up["branch"])
    fix = next((s["fix"] for s in plan["skipped"] if s.get("fix")), None)
    if fix:
        return "%s, then run %s again" % (fix, _command(plan))
    return "nothing newly merged was found" + ("; " + _above(plan) if _open(plan) else ", so no next step is named")


def _next_lines(plan, steps):
    """The Next: line, the other units' and Context:, on a run whose step is known."""
    if not _merged(plan) and not steps:
        return ["Next: " + _nothing_merged(plan)]
    blind = [i for i in reversed(_merged(plan)) if i["key"]]
    if not steps and not blind:
        return ["Next: " + ("nothing follows in the pipeline" if any(i["command"] for i in _merged(plan)) else UNKNOWN)]
    if not steps:
        why = next((u["why"] for u in _unlooked(plan) if u["key"] == blind[0]["key"]), None)
        return ["Next: cannot be told" + (": " + plan["specs"]["why"] if plan["specs"]["why"] else
                                          " for %s: %s" % (blind[0]["key"], why))]
    above = _above(plan)
    idle = ("nothing follows", "cannot be told", above)
    lead = next((s for s in steps if not s["text"].startswith(idle)), steps[0])
    lines = ["Next: " + lead["step"]]
    lines += ["  %s: %s" % (s["key"], s["step"]) for s in steps if s is not lead and s["text"] not in (lead["text"], above)]
    printed = [role for s in steps for role in _missing(plan, s["key"])[1]]
    printed += [_role(plan, *c) for s in steps for c in s["commands"]]
    return lines + context(lead["role"], [role for role in printed if role])


def context(own, printed):
    """The Context: line for the role <own> and the roles of the commands printed, by session-hygiene section 2."""
    if not own or not printed:
        return []
    others = [role for role in dict.fromkeys(printed) if role != own]
    said = ["staying %s \u2192 /compact" % own] * (own in printed)
    said += ["handing to %s \u2192 /clear" % " or ".join("the " + role for role in others)] if others else []
    return ["Context: " + "; ".join(said)]


# ---- the whole ----

def _nothing_found(plan):
    if plan["items"]:
        return []
    if plan["recorded"]:
        return ["No recorded pull request could be checked, and no merged branch was found: nothing to clean up."]
    return [_unrecorded(plan) + ", and no merged branch was found: nothing to clean up."]


def _unrecorded(plan):
    whose = " for " + plan["key"] if plan["key"] else " for this project" if plan["elsewhere"] else ""
    return "No pull request is recorded on this machine" + whose


def report(plan, ending=None):
    """The report, as far as <plan> goes. <ending> is its last line on a run that stops at a question. Such a run, and one
    in which nothing could be cleaned up, say what to do and no more: the run after it says the rest."""
    steps, held = _steps(plan), _held(plan)
    ending = ending or held and "Next: " + held
    found = "merged branches found without a record" if plan["fallback"] and plan["items"] else None
    title = "After merge \u2014 " + (", ".join(filter(None, (plan["key"], found))) or "every unit")
    unlooked = ["%s: %s not looked at \u2014 %s" % (u["key"], u["what"], u["why"]) for u in _unlooked(plan)]
    checks, pointers = ([], []) if ending else (_check_lines(plan), _pointer_lines(plan, steps))
    said = {i["host_answer"] for i in plan["items"] if not _unsure(i)}
    stale = "The specs repository could not be fetched: checks and resume pointers are as last fetched."
    session = "New resume pointers reach %s only once %s has merged." % (plan["specs"]["default"], plan["session_pr"])
    blocks = [[title], _nothing_found(plan), _repositories(plan), [] if ending else _again(plan, steps),
              [text for answer, text in UNANSWERED.items() if answer in said] + [TOKENED] * bool(
                  "gitlab" in said and any(map(os.environ.get, ("GITLAB_TOKEN", "GITLAB_ACCESS_TOKEN", "OAUTH_TOKEN")))),
              _lacking(plan), _records(plan),
              _left_alone(plan),
              unlooked, [] if ending else _cleanup_lines(plan), checks,
              pointers + [session] * bool(plan["session_pr"] and pointers),
              [stale] * bool(plan["specs_offline"] and (checks or pointers)),
              [ending] if ending else [] if next_step(plan) else _next_lines(plan, steps)]
    lines = []
    for block in filter(None, blocks):
        lines += [""] * bool(lines) + [_UNPRINTABLE.sub(" ", line).rstrip() for line in block]
    return lines


def _question(plan, ask, text, ending=None):
    return {"ask": ask, "text": "\n".join(_UNPRINTABLE.sub(" ", line) for line in text),
            "stop": report(plan, "Next: " + ending) if ending else None}


def asked(plan):
    """The questions to ask now, in their order: before the clean-up what may stop it, after it the resume pointers."""
    merged, out = _merged(plan), []
    if plan["settled"]:
        got = plan["cleanup"]
        if _held(plan) or not got or got["opened"] or not got["due"] or got["pending"] or got["host_answer"] not in ASKABLE:
            return []
        return [_question(plan, "pointers", [
            "Superseded resume pointers can be deleted, since a later pointer carries what they left open:",
            *("  %s: %d" % (_last(folder), n) for folder, n in got["due"].items()),
            "The pull request deletes those files alone and touches no checkout."])]
    if plan["fallback"] and merged:
        # An item above the key was checked, and is no branch that this run would touch.
        text = [("No recorded pull request of %s has merged" % plan["key"] if any(i["above"] for i in plan["items"]) else
                 "No recorded pull request could be checked" if plan["recorded"] else _unrecorded(plan)) + ". These branches "
                "have merged, and nothing proves that a workflow command made them:"]
        for items in filter(None, ([i for i in some if i["state"] == "merged"] for some in _groups(plan))):
            text.append("  %s: %s" % (short(items[0]["repo_path"]), ", ".join(
                "%s %s" % (_name(i), i["branch"]) if i["pr"] else i["branch"] for i in items)))
        text.append("Cleaning up brings each repository to its up-to-date default branch and deletes these branches here.")
        out.append(_question(plan, "clean-up", text,
                             "run %s again to clean these up \u2014 nothing was changed" % _command(plan)))
    blind = [u for u in _unlooked(plan) if u["ask"]]
    if blind:
        text = ["Not looked at, and a clean-up can remove the record and the branch by which a later run would find it:"]
        for u in blind:
            text.append("  %s (%s): %s \u2014 %s" % (
                u["key"], ", ".join(i["branch"] for i in merged if i["key"] == u["key"]), u["what"], u["why"]))
        first = next((u for u in blind if u["later"]), None)
        text += [] if first else ["Stopping would not help: no later run can tell either."]
        out.append(_question(plan, "unseen" if first else "unseen-for-good", text,
                             "%s, then run %s again \u2014 nothing was changed" % ((first or blind[0])["way"], _command(plan))))
    return out
