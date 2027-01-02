# epic_needs_cases_merged.py -- the cases of rule 5 of SHIP-6-01, whether code is merged, and of the clone in which that is looked for, beside those that
# epic_needs_selftest.py holds already; each that has an ID is named by it.
#
# It is executed by epic-needs.py --selftest, after epic_needs_selftest.py and in the same namespace, and uses the builders and look-ups of that file. It is never
# imported. Its own helpers carry the prefix rule5_.

if "_run_selftest" not in globals():
    raise SystemExit("epic_needs_cases_merged.py: not run (it runs only inside epic-needs.py: "
                     "python3 plugins/workflows-core/scripts/epic-needs.py --selftest)")


def rule5_second(repo, name):
    """A second clone of a Repo's server, in the folder <name> beside it, as a Repo of its own. By file://, since a clone by a path copies each object of the server, also those of a branch that it has deleted."""
    repo.git("clone", "-q", "file://" + repo.server, os.path.join(repo.box, name), where=repo.box)
    made = Repo.__new__(Repo)
    made.__dict__.update(repo.__dict__, root=os.path.join(repo.box, name))
    return made


rule5_YES, rule5_NO, rule5_BACK, rule5_NOT_FETCHED = ("yes", []), ("no", []), ("open", [("taken back", "")]), ("open", [("not fetched", "")])


def rule5_open(cause):
    return "open", [("no clone", cause)]


def rule5_merge(repo, branch, message):
    """A merge commit on the server's main that brings <branch>, as a server makes it from a pull request with the title <message>; that commit."""
    return repo.on_main(("merge", "-q", "--no-ff", "-m", message, "origin/" + branch))


def rule5_colleague(repo, file="log.txt"):
    """A commit on the server's main whose title has the key, and that holds nothing of the work."""
    return repo.there({file: "said\n"}, message="[ACME-7-01] Announce it in the log")


def rule5_rewritten(repo, how, files, here=False, push=True):
    """The last commit of feat/a written anew with <files>, and with its message: `amended` where it stands, or `rebased` onto the server's main; by a colleague or <here>, and pushed over the old one."""
    if here:
        repo.git("fetch", "-q", "--no-prune", "origin")
        repo.git("switch", "-q", "feat/a")
    else:
        repo._far()
        repo.git("switch", "-q", "--no-track", "-C", "feat/a", "origin/feat/a", where=repo.far)
    where, who = (repo.root, ANA) if here else (repo.far, BEA)
    Repo.now[0] += 60
    if how == "rebased":
        repo.git("rebase", "-q", "origin/main", where=where, who=who)
    repo.write(files, where)
    if files:
        repo.git("add", "-A", "--", *files, where=where)
    repo.git("commit", "-q", "--amend", "--no-edit", where=where, who=who)
    if push:
        repo.git("push", "-q", "--force", "origin", "HEAD:refs/heads/feat/a", where=where)
    if here:
        repo.git("switch", "-q", "main")


@contextlib.contextmanager
def rule5_old_git(tmp):
    """A program `git` ahead on the PATH meanwhile, that answers each call of merge-tree as one before 2.38 does, and hands every other call to the real one."""
    folder, before = tempfile.mkdtemp(dir=tmp), os.environ["PATH"]
    program = os.path.join(folder, "git")
    with open(program, "w", encoding="utf-8") as fh:
        fh.write("#!/bin/sh\nfor word do\n\t[ \"$word\" = merge-tree ] || continue\n\techo 'usage: git merge-tree <base-tree> <branch1> <branch2>' >&2\n\texit 129\ndone\nexec '%s' \"$@\"\n" % shutil.which("git"))
    os.chmod(program, 0o755)
    os.environ["PATH"] = folder + os.pathsep + before
    try:
        yield
    finally:
        os.environ["PATH"] = before


# ---- a commit is found by its id alone ---------------------------------------------------------------------------------------------------

def group_merged_ids(tmp):
    """[DT#32]: no tag and no branch that is named like the id of a recorded commit takes its place, in the choice of the clone as in the merged test."""
    chosen = lambda repo, one: os.path.basename(the_clone(clones([repo.box], {"shop"})["shop"], read_blocks(record_text(one))[0]))
    for kind, refs in (("tag", "refs/tags/"), ("branch", "refs/heads/")):
        work = shop_of(tmp, "shop")
        os.rename(work.root, work.root + "-work")
        work.root += "-work"
        other = rule5_second(work, "shop")  # the one that is looked at first
        one = built(work, push=False)
        short = work.git("rev-parse", "refs/heads/feat/a")[:9]
        work.git("update-ref", refs + short, work.here({"more.txt": "x\n"}))
        same(chosen(work, one), "shop-work", "a %s named like the recorded id, in the clone with the work" % kind)
        begun = other.git("rev-parse", "refs/heads/main")
        for ref in ("refs/heads/feat/a", refs + short):
            other.git("update-ref", ref, begun)
        same(chosen(work, one), "shop-work", "and one in the other clone, which has a branch of the recorded name too")
        work.git("branch", "-q", "-D", "feat/a")
        same(chosen(work, one), "shop-work", "and where the one clone holds the commit without its branch")

        repo = shop_of(tmp)
        one = built(repo, message="Save alerts")
        commit = repo.git("rev-parse", "refs/heads/feat/a")
        repo.merge("feat/a")
        repo.drop("feat/a")
        for ref in ("refs/heads/feat/a", ORIGIN + "feat/a"):
            repo.git("update-ref", "-d", ref)
        repo.git("update-ref", refs + commit[:9], "refs/heads/main")
        same(Clone("bookstore", repo.root, Clock()).recorded(commit[:9])[0], commit, "the merged test finds the commit beside a %s of that name" % kind)
        same(lands(repo, one), ("yes", []), "and the code is merged by it, with neither a branch nor a title that shows it")

    repo = shop_of(tmp)
    clone, commit, tree = Clone("bookstore", repo.root, Clock()), *(repo.git("rev-parse", "main^{%s}" % kind) for kind in ("commit", "tree"))
    same([clone.recorded(one)[0] for one in (commit, commit[:9], tree[:9], "e" * 40, None)], [commit, commit, None, None, None], "a whole id, a short one, one that fits only a tree, one that nothing has, and none")
    held = lambda *kinds: held_commit(lambda sub, *words: "".join("%s\n" % one for one, _ in kinds) if sub == "rev-parse" else dict(kinds)[words[-1]] + "\n", "abcd")
    one, two = ("abcd1", "commit"), ("abcd2", "commit")
    same((held(one, one), held(("abcd0", "tree"), one, ("abcd3", "tag")), held(one, two), held()), ("abcd1", "abcd1", None, None), "one that git names twice, one beside other objects, two commits, and nothing")


# ---- the notes on clones that could not be fetched ----------------------------------------------------------------------------------------

def group_merged_notes(tmp):
    """Where several clones of one repository are read, the note on each that could not be fetched names its folder, and a clone in which no Epic is read is not fetched."""
    box = os.path.join(tmp, "box")
    os.makedirs(box)
    first, specs = Repo(box, "bookstore"), Repo(box)
    first.here({"list.txt": "one\n"}, push=True)
    second = rule5_second(first, "bookstore-2")
    records = {at("01", RECORD): record_text(built(first, "feat/a", push=False)), at("02", RECORD): record_text(built(second, "feat/b", {"bell.txt": "b\n"}, push=False))}
    specs.here(dict(epics_of("01", "02"), **records), push=True)
    for n, clone in enumerate((first, second)):
        clone.git("fetch", "-q", "origin")
        os.utime(os.path.join(clone.root, ".git", "FETCH_HEAD"), (1767000000 + 3600 * n,) * 2)
        clone.git("remote", "set-url", "origin", os.path.join(box, "gone", "bookstore.git"))

    def notes():
        facts, _, history = seen(specs)
        read_code(facts, history, [box], Clock())
        return facts.notes
    of_first, of_second = (Note("bookstore", NOT_FETCHED, "2025-12-29T%s:20:00Z" % hour, (name,)) for hour, name in (("09", "bookstore"), ("10", "bookstore-2")))
    same(sorted(notes()), [of_first, of_second], "two clones that cannot be fetched: a note for each, with its folder and the time of its own last fetch")
    first.git("remote", "set-url", "origin", first.server)
    same(notes(), [of_second], "one of two that cannot be fetched: its note names its folder too")
    same([note["names"] for note in answer_of(specs)["notes"] if "names" in note], [[{"quoted": "bookstore-2"}]], "and the answer holds that name as a text of somebody else")

    specs.here({at("02", RECORD): None}, push=True)
    os.utime(os.path.join(first.root, ".git", "FETCH_HEAD"), (1767000000,) * 2)
    first.git("remote", "set-url", "origin", os.path.join(box, "gone", "bookstore.git"))
    second.git("remote", "set-url", "origin", second.server)
    first.there({"list.txt": "two\n"})
    before = second.git("for-each-ref")
    same((notes(), second.git("for-each-ref")), ([of_first._replace(names=())], before), "only one of the two is read: its note names no folder, and the other one is not fetched")


def group_merged_notes_same_name(tmp):
    """Two clones of one repository in folders of the same name, under two folders of clones, neither of which can be fetched: a note for each, and each Epic goes by what its own clone fetched last."""
    box = os.path.realpath(os.path.join(tmp, "box"))
    folders = [os.path.join(box, name) for name in ("one", "two")]
    for folder in folders:
        os.makedirs(folder)
    first, specs = Repo(folders[0], "bookstore"), Repo(box)
    first.here({"list.txt": "one\n"}, push=True)
    done = built(first, "feat/a")
    second = Repo.__new__(Repo)
    second.__dict__.update(first.__dict__, root=os.path.join(folders[1], "bookstore"))
    first.git("clone", "-q", "file://" + first.server, second.root, where=box)
    new = built(second, "feat/b", {"bell.txt": "b\n"}, push=False)
    second.git("fetch", "-q", "origin")
    first.squash("feat/a", "Save alerts")  # which the first clone fetches, and the second one never
    first.git("fetch", "-q", "origin")
    specs.here(dict(epics_of("01", "02"), **{at("01", RECORD): record_text(done), at("02", RECORD): record_text(new)}), push=True)
    for n, clone in enumerate((first, second)):
        os.utime(os.path.join(clone.root, ".git", "FETCH_HEAD"), (1767000000 + 3600 * n,) * 2)
        clone.git("remote", "set-url", "origin", os.path.join(box, "gone", "bookstore.git"))
    facts, _, history = seen(specs)
    read_code(facts, history, folders, Clock())
    same(sorted(facts.notes), [Note("bookstore", NOT_FETCHED, "2025-12-29T%s:20:00Z" % hour, ("bookstore",)) for hour in ("09", "10")], "two folders of one name: a note for each clone, with the time of its own last fetch")
    code = [facts.epics["ACME-7-" + n].repos[0] for n in ("01", "02")]
    same([(one.clone, told(one.merged)) for one in code], [(first.root, rule5_YES), (second.root, rule5_NOT_FETCHED)], "and each Epic is read in the clone with its work, by what that one fetched last")


# ---- whether code is merged ---------------------------------------------------------------------------------------------------------------

def group_merged_rows(tmp):
    """[U08/AC08]: each row of the table by which the merged test decides, and a count that fails where one has no case."""
    rows = {}
    repo = shop_of(tmp)
    one = built(repo)
    rows["no"] = lands(repo, one)
    with rule5_old_git(tmp):
        rows["no clone", "old"] = lands(repo, one)
    repo.merge("feat/a")
    rows["commit"] = lands(repo, one)

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", "Save alerts")
    rows["content"] = lands(repo, one)
    repo.revert("HEAD")
    rows["taken back", ""] = lands(repo, one)

    repo = shop_of(tmp)
    one = built(repo)
    repo.drop("feat/a")
    rows["no clone", "tip"] = lands(repo, one)
    repo.there({"alert.txt": "mine\n"}, message="[ACME-7-01] Another start")
    rows["title"] = lands(repo, one)

    repo = shop_of(tmp)
    one = built(repo)
    repo.git("remote", "set-url", "origin", os.path.join(repo.box, "gone", "bookstore.git"))
    rows["not fetched", ""] = lands(repo, one)

    repo = shop_of(tmp)
    rows["no clone", "neither"] = lands(repo, entry(when=Repo.now[0], branch="feat/gone"))
    one = entry(repo.there({"alert.txt": "a\n"}, "feat/a", message=KEYED)[:9], Repo.now[0])
    repo.drop("feat/a")
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    rows["no clone", "shallow"] = lands(repo.shallow("cut", 1), one)

    repo = shop_of(tmp)
    one = built(repo)
    repo._far()
    for call in (("checkout", "-q", "--orphan", "fresh"), ("commit", "-q", "-m", "chore: a new history"), ("push", "-q", "--force", "origin", "HEAD:refs/heads/main")):
        repo.git(*call, where=repo.far)
    rows["no clone", "compared"] = lands(repo, one)

    repo = shop_of(tmp)
    one = built(repo)
    repo.git("branch", "-m", "main", "trunk")
    repo.git("push", "-q", "origin", "trunk")
    repo.git("update-ref", "-d", ORIGIN + "main")
    rows["no clone", "default"] = lands(repo, one)  # U05/AC09/TC47
    with open(os.path.join(repo.root, ".git", "config"), "a", encoding="utf-8") as fh:
        fh.write("[broken\n")
    rows["no clone", "unreadable"] = lands(repo, one)

    box = os.path.join(tmp, "without")
    os.makedirs(box)
    specs = Repo(box)
    specs.here(dict(epics_of("01"), **{at("01", RECORD): record_text(entry(when=Repo.now[0]))}), push=True)
    facts, _, history = seen(specs)
    read_code(facts, history, [box], Clock())
    rows["no clone", "none"] = told(facts.epics["ACME-7-01"].repos[0].merged)

    for row, got in rows.items():
        same(got, {"commit": rule5_YES, "content": rule5_YES, "title": rule5_YES, "no": rule5_NO}.get(row) or ("open", [row]), "the row %s" % (row if isinstance(row, str) else " ".join(filter(None, row))))
    same(set(rows), {*MERGED_OR_NOT, "commit", "content", "title", "no"}, "no row is without a case, and no case without a row")


def group_merged_clones(tmp):
    """[U05/AC09/TC40]: work that was never pushed is read in the clone that holds it, also beside a commit of a colleague that names the key."""
    box = os.path.join(tmp, "box")
    os.makedirs(box)
    first, specs = Repo(box, "bookstore"), Repo(box)
    first.here({"list.txt": "one\n"}, push=True)
    second = rule5_second(first, "bookstore-2")
    records = [built(first, "feat/a", push=False), built(second, "feat/b", {"bell.txt": "b\n"}, push=False), built(second, "feat/c", {"card.txt": "c\n"}, push=False)]
    rule5_colleague(first)
    specs.here(dict(epics_of("01", "02", "03"), **{at("%02d" % n, RECORD): record_text(one) for n, one in enumerate(records, 1)}), push=True)
    facts, _, history = seen(specs)
    read_code(facts, history, [box], Clock())
    same([told(facts.epics["ACME-7-" + n].repos[0].merged) for n in ("01", "02", "03")], [rule5_NO] * 3, "AC09/TC40: three builds in two clones, none of them pushed, and a colleague's commit that names the key of the first")


def group_merged_other_branch(tmp):
    """A branch of the recorded name that does not hold the recorded commit shows nothing of the work: one that somebody has just begun, one that an earlier build has left, and one that was written anew after
    its entry. The code stays open as long as the server has such a branch, and once that was deleted a title is enough."""
    tip, neither = rule5_open("tip"), rule5_open("neither")

    repo = shop_of(tmp)
    one = built(repo)
    repo.drop("feat/a")
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    repo.catch_up()
    repo.git("branch", "-q", "--no-track", "-f", "feat/a", "main")
    same(lands(repo, one), tip, "a branch that was just begun here, beside what was fetched of the one that is gone")
    repo.git("branch", "-q", "-D", "feat/a")
    repo.git("update-ref", "refs/heads/feat/a", "refs/heads/main", where=repo.server)
    same(lands(repo, one), tip, "one that was just begun on the server, beside the recorded commit")

    repo = shop_of(tmp)
    one = entry(repo.there({"alert.txt": "a\n"}, "feat/a", message=KEYED)[:9], Repo.now[0])
    repo.git("update-ref", "refs/heads/feat/a", "refs/heads/main", where=repo.server)
    same(lands(repo, one), neither, "one that was just begun on the server, in a clone without the recorded commit")

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", KEYED + " (#7)")
    same(lands(repo, one, entry(when=Repo.now[0], pushed=False)), neither, "one that an earlier build has left here and on the server, and a later entry whose commit is not here")
    repo.git("branch", "-q", "-D", "feat/a")
    same(lands(repo, one, entry(when=Repo.now[0], pushed=False)), neither, "one that it has left on the server alone")
    repo.drop("feat/a")
    repo.git("branch", "-q", "--no-track", "feat/a", ORIGIN + "feat/a")
    repo.git("update-ref", "-d", ORIGIN + "feat/a")
    same(lands(repo, one, entry(when=Repo.now[0])), neither, "and one that it has left here alone")

    beside, alone, mine, lacking = "by a colleague, beside the older one here", "by a colleague, with none here", "here", "in a clone that never had the recorded commit"
    landings = (("a merge commit", lambda repo: repo.merge("feat/a")), ("a squash", lambda repo: repo.squash("feat/a", KEYED + " (#7)")), ("a fast-forward", lambda repo: repo.on_main(("merge", "-q", "--ff-only", "origin/feat/a"))))
    for whose, how in ((beside, "amended"), (beside, "rebased"), (alone, "amended"), (mine, "amended"), (mine, "rebased"), (lacking, "rebased")):
        for n, (landing, land) in enumerate(landings):
            repo, what = shop_of(tmp), "a branch %s %s" % (how, whose)
            one = entry(repo.there({"alert.txt": "a\n"}, "feat/a", message=KEYED)[:9], Repo.now[0]) if whose == lacking else built(repo)
            if how == "rebased":
                repo.there({"list.txt": "four\n"}, message="chore: go on")
            rule5_rewritten(repo, how, {"alert.txt": "b\n"}, here=whose == mine)
            if whose == alone:
                repo.git("branch", "-q", "-D", "feat/a")
            want = neither if whose == lacking else tip
            if not n:
                same(lands(repo, one), want, "%s, its pull request open" % what)
            land(repo)
            same(lands(repo, one), want, "%s, and merged by %s" % (what, landing))
            repo.drop("feat/a")
            same(lands(repo, one), rule5_YES, "%s, merged by %s, and deleted on the server: the title counts" % (what, landing))

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    rule5_rewritten(repo, "rebased", {})
    repo.squash("feat/a", "Save alerts")
    same(lands(repo, one), rule5_YES, "a branch rebased with its text as it was, and squashed under another title: the recorded commit adds nothing")

    repo = shop_of(tmp)
    one = built(repo, push=False)
    repo.git("push", "-q", "origin", "feat/a")
    rule5_rewritten(repo, "amended", {"alert.txt": "b\n"})
    repo.squash("feat/a", KEYED + " (#7)")
    same(lands(repo, one), tip, "pushed by hand, amended by a colleague and squashed, and the branch still on the server")
    repo.drop("feat/a")
    same(lands(repo, one), rule5_YES, "and deleted there: what the clone has fetched of the branch says that it was pushed")

    repo = shop_of(tmp)
    one = built(repo, push=False)
    repo.git("push", "-q", "-u", "origin", "feat/a")
    rule5_rewritten(repo, "amended", {"alert.txt": "b\n"}, here=True)
    repo.squash("feat/a", KEYED + " (#7)")
    repo.drop("feat/a")
    repo.git("update-ref", "-d", ORIGIN + "feat/a")
    same(lands(repo, one), rule5_YES, "pushed by hand, amended here, squashed, deleted there and pruned here: the branch here names it as its upstream")

    repo = shop_of(tmp)
    one = built(repo, push=False)
    rule5_rewritten(repo, "amended", {"alert.txt": "b\n"}, here=True, push=False)
    rule5_colleague(repo)
    same(lands(repo, one), tip, "amended here and never pushed, beside a colleague's commit that names the key")

    repo = shop_of(tmp)
    one = built(repo)
    rule5_rewritten(repo, "amended", {"alert.txt": "b\n"})
    rule5_colleague(repo)
    same(lands(repo, one), tip, "a branch on the server without the recorded commit, beside a colleague's commit that names the key")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    rule5_rewritten(repo, "rebased", {"alert.txt": "b\n"})
    repo.git("fetch", "-q", "--no-prune", "origin")
    repo.squash("feat/a", "Save alerts")
    repo.drop("feat/a")
    same(lands(repo, one), tip, "rebased by a colleague, fetched here beside the older one, squashed under another title and deleted")

    with patched(told=lambda tri: [point.on_server for point in tri.points]):
        same(lands(repo, one), [False], "where the server has the branch no more, the step does not speak of it")
        repo = shop_of(tmp)
        one, late = built(repo), entry(when=Repo.now[0], branch="feat/b")
        rule5_rewritten(repo, "amended", {"alert.txt": "b\n"})
        repo.git("update-ref", "refs/heads/feat/b", "refs/heads/main", where=repo.server)
        same((lands(repo, one), lands(repo, late)), ([True], [True]), "and where it has one without the recorded commit, the step names that branch, whether or not this clone holds the commit")


def group_merged_content(tmp):
    """The content is there, under any title: which commits are compared, and with which, and what is open because not all of it was."""
    tip = rule5_open("tip")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": None}, "feat/a", message="chore: take it back")
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    same(lands(repo, one), rule5_NO, "an open pull request whose newest commit takes the work back whole")
    repo.there({"alert.txt": "b\n"}, "feat/a", message="feat: by another way")
    rule5_colleague(repo)
    same(lands(repo, one), rule5_NO, "and built anew behind it, beside a colleague's commit that names the key")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"list.txt": "four\n"}, message="chore: go on")
    repo._far()
    repo.git("switch", "-q", "--no-track", "-C", "feat/a", "origin/feat/a", where=repo.far)
    Repo.now[0] += 60
    repo.git("merge", "-q", "--no-ff", "-m", "Merge branch 'main' into feat/a", "origin/main", where=repo.far)
    repo.git("push", "-q", "origin", "HEAD:refs/heads/feat/a", where=repo.far)
    repo.there({"alert.txt": None}, "feat/a", message="chore: take it back")
    same(lands(repo, one), rule5_NO, "the work taken back whole on a branch that has taken the default branch in before")

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", KEYED + " (#7)")
    later = built(repo, files={"bell.txt": "b\n"})
    rule5_colleague(repo)
    same(lands(repo, one, later), rule5_NO, "a build that goes on from a squashed earlier one, beside a colleague's commit that names the key")

    for what, first, files, squashed, want in (("a later build", {}, {"bell.txt": "b\n"}, False, tip), ("a later build of two commits", {"bell.txt": "b\n"}, {"card.txt": "c\n"}, False, tip),
                                               ("a later build that was squashed too", {}, {"bell.txt": "b\n"}, True, rule5_YES)):
        repo = shop_of(tmp)
        one = built(repo)
        repo.here({"alert.txt": "b\n"}, "feat/a", True, "fix: what the review found")  # which no entry records
        repo.squash("feat/a", KEYED + " (#7)")
        if first:
            repo.here(first, "feat/a", True, "feat: begin the next part")
        later = built(repo, files=files)
        if squashed:
            repo.squash("feat/a", "Ring a bell too")
        repo.here(dict.fromkeys([*first, *files]), "feat/a", True, "chore: take it back")
        same(lands(repo, one, later), want, "%s, which goes on from an unrecorded commit of a squashed earlier one, and is taken back whole on the branch" % what)

    repo = shop_of(tmp)
    repo.here({"alert.txt": "a\n"}, "feat/a", True, "feat: begin the alert")
    one = built(repo, files={"bell.txt": "b\n"})
    repo.here({"bell.txt": None}, "feat/a", True, "chore: take it back")
    same(lands(repo, one), rule5_NO, "a first build of two commits on an open pull request, whose recorded second one is taken back on the branch")

    repo = shop_of(tmp)
    builds = []
    for files, title in (({"alert.txt": "a\n"}, KEYED + " (#7)"), ({"bell.txt": "b\n"}, "[ACME-7-01] Ring a bell (#8)"), ({"bell.txt": None}, None)):
        builds.append(built(repo, files=files))
        if title:
            repo.squash("feat/a", title)
    same(lands(repo, *builds), rule5_NO, "a build that only removes what the one before it brought, in an open pull request")
    repo.there({"bell.txt": None}, message="Leave the bell out (#9)")
    same(lands(repo, *builds), rule5_YES, "and once that is merged")

    for what, files in (("removes a file", {"bell.txt": None}), ("takes a line out", {"list.txt": "one\ntwo\nthree\n"}), ("removes one and goes on in another", {"bell.txt": None, "alert.txt": "a\nb\n"})):
        repo = shop_of(tmp)
        one = built(repo, files={"alert.txt": "a\n", "bell.txt": "b\n", "list.txt": "one\ntwo\nthree\nfour\n"})
        repo.squash("feat/a", KEYED + " (#7)")
        two = built(repo, files=files)
        same(lands(repo, one, two), rule5_NO, "a later build that %s of what was merged, in an open pull request" % what)
        repo.there(files, message="Tidy it up (#8)")
        repo.there({"log.txt": "said\n"}, message="chore: go on")
        same(lands(repo, one, two), rule5_YES, "a later build that %s of what was merged, squashed too" % what)

    repo = shop_of(tmp)
    repo.there({"version.txt": "1\n"}, message="chore: 1")
    one = built(repo)
    repo.squash("feat/a", KEYED + " (#7)")
    repo.there({"version.txt": "2\n"}, message="chore: 2")
    repo.git("fetch", "-q", "origin")
    repo.git("switch", "-q", "feat/a")
    Repo.now[0] += 60
    repo.git("merge", "-q", "--no-edit", "origin/main")
    repo.git("switch", "-q", "main")
    two = built(repo, files={"bell.txt": "b\n"})
    same(lands(repo, one, two), rule5_NO, "a later build on a branch that has taken the default branch in, in an open pull request")
    repo.there({"version.txt": "3\n"}, message="chore: 3")
    repo.squash("feat/a", KEYED + " (#9)")
    same(lands(repo, one, two), rule5_YES, "and squashed, while the default branch went on in a file that the branch took in")

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", KEYED + " (#7)")
    repo.there({"notes/8.txt": "said\n"}, message="chore: a note for the next release")
    repo.git("fetch", "-q", "origin")
    repo.git("switch", "-q", "feat/a")
    Repo.now[0] += 60
    repo.git("merge", "-q", "--no-edit", "origin/main")
    repo.git("switch", "-q", "main")
    two = built(repo, files={"bell.txt": "b\n"})
    repo.there({"notes/8.txt": None}, message="chore: release")
    repo.squash("feat/a", KEYED + " (#9)")
    same(lands(repo, one, two), rule5_YES, "a later build on a branch that took a file in which the default branch has removed since")

    repo = shop_of(tmp)
    one = built(repo, files={"alert.txt": "a\n", "bell.txt": "b\n"})
    repo.squash("feat/a", KEYED + " (#7)")
    two = built(repo, files={"bell.txt": None})
    three = entry(repo.here({}, "feat/a", True, KEYED)[:9], Repo.now[0])
    same(lands(repo, one, two, three), rule5_NO, "a removal that no pull request has brought yet, behind it a build that changes nothing")

    repo = shop_of(tmp)
    one = built(repo, files={"alert.txt": "a\n", "list.txt": "one\ntwo\nthree\nfour\n"})
    repo.there({"list.txt": "zero\none\ntwo\nthree\n"}, message="chore: go on")
    repo._far()
    repo.git("switch", "-q", "--no-track", "-C", "feat/a", "origin/feat/a", where=repo.far)
    Repo.now[0] += 60
    repo.git("merge", "-q", "--no-edit", "origin/main", where=repo.far)
    repo.git("push", "-q", "origin", "HEAD:refs/heads/feat/a", where=repo.far)
    repo.there({"alert.txt": None, "list.txt": "zero\none\ntwo\nthree\n", "typo.txt": "t\n"}, "feat/a", message="chore: take it back")
    repo.squash("feat/a", "Fix a typo")
    same(lands(repo, one), tip, "taken back beside other work, behind a merge of the default branch that changed the same file")

    repo = shop_of(tmp)
    one = built(repo, files={"alerts/__init__.py": "", "alerts/main.py": "alert()\n"})
    repo.here({"alerts/__init__.py": None, "alerts/main.py": None, "fix/__init__.py": "", "fix/other.py": "mend 1 2 3\n"}, "feat/a", True, "chore: take it back")
    repo.squash("feat/a", "Fix a typo")
    same(lands(repo, one), tip, "taken back beside other work, an empty file of which looks like one of the work under another name")

    typo = {"typo.txt": "t\n"}
    for what, first, at_once in (("a build", {}, True), ("a build, and then the rest,", {}, False), ("the recorded second commit of two", {"card.txt": "c\n"}, True)):
        repo = shop_of(tmp)
        if first:
            repo.here(first, "feat/a", True, "feat: begin")
        one = built(repo)
        for files in [{"alert.txt": None, **typo}] if at_once else [{"alert.txt": None}, typo]:
            repo.here(files, "feat/a", True, "chore: take it back")
        same(lands(repo, one), rule5_NO, "%s taken back beside other work, in an open pull request" % what)
        repo.squash("feat/a", "Fix a typo")
        same(lands(repo, one), tip, "%s taken back beside other work, and that squashed" % what)

    for what, undo in (("squashed and reverted", True), ("never merged", False)):
        repo = shop_of(tmp)
        one = built(repo)
        if undo:
            repo.revert(repo.squash("feat/a", KEYED + " (#7)"))
            repo.catch_up()
        again = built(repo, "feat/b")
        repo.squash("feat/b", "Save alerts again")
        same(lands(repo, one, again), rule5_YES, "a later build with the same text as an earlier one that was %s, squashed" % what)

    repo = shop_of(tmp)
    one = built(repo)
    same(lands(repo, one, one), rule5_NO, "two entries that name the same commit")
    empty = entry(repo.here({}, "feat/b", True, KEYED)[:9], Repo.now[0], branch="feat/b")
    same(lands(repo, one, empty), tip, "a recorded commit that changes nothing: there is nothing to compare")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "b\n"}, "feat/a", message="fix: what the review found")
    repo.squash("feat/a", "Save alerts")
    gone_on = 0
    for many, want in ((10, rule5_YES), (20, rule5_YES), (21, tip), (30, tip)):
        while gone_on < many:
            gone_on += 1
            repo.there({"page-%d.txt" % gone_on: "1\n"}, "feat/a", message="feat: page %d" % gone_on)
        same(lands(repo, one), want, "squashed under another title after its review had rewritten the work, and the branch gone on by %d commits" % many)

    repo = shop_of(tmp)
    one = built(repo)
    for many, want in ((3, rule5_NO), (6, tip)):
        for n in range(3):
            rule5_colleague(repo, "log-%d.txt" % (many - n))
        same(lands(repo, one), want, "an open pull request beside %d commits that name the key" % many)

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "b\n"}, "feat/a", message="fix: what the review found")
    repo.here({"mine.txt": "x\n"}, "feat/a")
    squash = repo.squash("feat/a", KEYED + " (#7)")
    same(lands(repo, one), rule5_YES, "a squash that holds a commit of the review, beside one that this clone alone has")
    repo.revert(squash)
    same(lands(repo, one), rule5_BACK, "and that squash reverted")

    repo = shop_of(tmp)
    one = built(repo, files={"list.txt": "one\ntwo\nthree\nfour\n"})
    repo.there({"list.txt": "zero\none\ntwo\nthree\n"}, message="[ACME-7-01] Announce it in the list")
    repo.there({"list.txt": "nought\none\ntwo\nthree\n"}, message="chore: go on")
    repo.git("config", "uploadpack.allowFilter", "true", where=repo.server)
    part = os.path.join(repo.box, "part", repo.name)
    repo.git("clone", "-q", "--filter=blob:none", "file://" + repo.server, part, where=repo.box)  # with the texts of the newest commit, which it checks out
    for held in ("main~2", "feat/a"):
        repo.git("show", "%s%s:list.txt" % (ORIGIN, held), where=part)
    same(lands(types.SimpleNamespace(root=part), one), rule5_open("compared"), "AC09/TC39: a clone that lacks the text of a colleague's commit which names the key, and no other")
    repo.git("show", ORIGIN + "main~1:list.txt", where=part)
    same(lands(types.SimpleNamespace(root=part), one), rule5_NO, "and once it has that text too")


def group_merged_later_build(tmp):
    """What merged an earlier build says nothing of a later one, and a first build needs no such limit."""
    neither = rule5_open("neither")
    for what, branch in (("the same branch", "feat/a"), ("another branch", "feat/b")):
        repo = shop_of(tmp)
        one = built(repo)
        repo.squash("feat/a", KEYED + " (#7)")
        repo.drop("feat/a")
        repo.git("branch", "-q", "-D", "feat/a")
        later = entry(when=Repo.now[0], branch=branch)  # written in the second of that squash
        same(lands(repo, one, later), neither, "the squash of an earlier build of the same day, and a later entry on %s whose commit is not here" % what)
        repo.there({"bell.txt": "b\n"}, message=KEYED + " (#9)")
        same(lands(repo, one, later), rule5_YES, "and its own squash behind it (%s)" % what)

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", KEYED + " (#7)")
    later = entry(day=_stamp(Repo.now[0] + 2 * 86400)[:10], branch="feat/b")
    Repo.now[0] += 3 * 86400
    repo.there({"bell.txt": "b\n"}, message=KEYED + " (#9)")
    same(lands(repo, one, later), neither, "a later entry without an instant whose commit is not here: no title counts")

    repo = shop_of(tmp)
    commit = repo.here({"alert.txt": "a\n"}, "feat/a", True, KEYED)
    repo.there({"alert.txt": "b\n"}, "feat/a", message="fix: what the review found")
    repo.squash("feat/a", KEYED + " (#7)")
    repo.drop("feat/a")
    one = entry(commit[:9], Repo.now[0] + 600)
    same((lands(repo, one), lands(rule5_second(repo, "other"), one)), (rule5_YES, rule5_YES), "a first build that was merged before its entry was written, here and on a computer without its commit")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "b\n"}, "feat/a", message="fix: what the review found")
    later = built(repo, files={"bell.txt": "b\n"}, push=False)
    repo.merge("feat/a")
    same((lands(repo, one), lands(repo, one, later)), (rule5_YES, rule5_NO), "a second build on the same branch that was not pushed, beside the merged pull request of the first")


def group_merged_taken_back(tmp):
    """Who takes a merge back takes back each commit that it brought, a revert among them; and where a title alone shows the merge, each commit with the key can be the one that brought the work."""
    def released(repo):
        """The work, rewritten in its review, comes as a commit with the key that a merge with a title of its own brings."""
        repo.there({"alert.txt": "b\n"}, "release", message=KEYED + " (#7)")
        repo.drop("feat/a")
        return rule5_merge(repo, "release", "Release 5")

    for what, land in (("its own branch", lambda repo: rule5_merge(repo, "feat/a", "Save alerts (#7)")), ("the commit with the key, which alone shows it", released)):
        repo = shop_of(tmp)
        one = built(repo)
        merge = land(repo)
        same(lands(repo, one), rule5_YES, "a merge that brought %s" % what)
        undone = repo.revert(merge, "-m", "1")
        same(lands(repo, one), rule5_BACK, "and that merge reverted (%s)" % what)
        repo.revert(undone)
        same(lands(repo, one), rule5_YES, "and the revert reverted (%s)" % what)

        repo = shop_of(tmp)
        one = built(repo)
        merge = land(repo)
        repo._far()
        repo.git("switch", "-q", "--no-track", "-C", "undo", "origin/main", where=repo.far)
        Repo.now[0] += 60
        repo.git("revert", "--no-edit", "-m", "1", merge, where=repo.far, who=BEA)
        repo.git("push", "-q", "origin", "HEAD:refs/heads/undo", where=repo.far)
        undone = rule5_merge(repo, "undo", "Go back to release 4")
        same(lands(repo, one), rule5_BACK, "the same merge reverted on a branch, which a merge brought (%s)" % what)
        repo.revert(undone, "-m", "1")
        same(lands(repo, one), rule5_YES, "and the merge that brought the revert reverted (%s)" % what)

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "b\n"}, "feat/a", message="fix: what the review found")
    repo.squash("feat/a", KEYED + " (#7)")
    repo.drop("feat/a")
    said = rule5_colleague(repo)
    repo.git("update-ref", "-d", ORIGIN + "feat/a")
    same(lands(repo, one), rule5_YES, "a squash after a review of which nothing is here, and a colleague's commit that names the key")
    repo.revert(said)
    same(lands(repo, one), rule5_BACK, "and the colleague's commit reverted: by the titles it can be the one that brought the work")


def group_merged_second_review(tmp):
    """[U05/AC09]: what a second review found in the merged test."""
    repo = shop_of(tmp)
    one = built(repo)
    back = repo.revert(repo.squash("feat/a", KEYED + " (#7)"))
    repo.there({"log.txt": "said\n"}, message="Tidy up (#9)\n\n* Bring it again\n\nThis reverts commit %s.\n\n* Take it out again\n\nThis reverts commit %s." % (back, "ab" * 20))
    same(lands(repo, one), rule5_BACK, "a squash that lists a revert of the revert, and of a commit that came never here")
    repo.revert(back)
    same(lands(repo, one), rule5_YES, "and a revert of the revert alone")

    repo = shop_of(tmp)
    one = built(repo)
    back = repo.revert(repo.squash("feat/a", KEYED + " (#7)"))
    repo.there({"alert.txt": "a\n"}, message="Save alerts after all (#9)\n\nThis reverts commit %s.\n\n* Not this way\n\nThis reverts commit %s." % (back, "ab" * 20))
    same(lands(repo, one), rule5_YES, "a squash that brings the work again, and lists what was taken back on its branch too")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "other words\n"}, "feat/a", message="fix: what the review found")
    again = repo.revert(repo.revert(repo.squash("feat/a", KEYED + " (#7)")))
    repo.drop("feat/a")
    same(lands(repo, one), rule5_YES, "merged, shown by its title alone, reverted and reapplied")
    repo.revert(again)
    same(lands(repo, one), rule5_BACK, "and the reapply reverted")

    repo = shop_of(tmp)
    one = built(repo)
    repo.there({"alert.txt": "other words\n"}, "feat/a", message="fix: what the review found")
    again = repo.revert(repo.revert(repo.squash("feat/a", KEYED + " (#7)")))
    repo.drop("feat/a")
    repo.catch_up()
    two = built(repo, "feat/b", {"bell.txt": "b\n"}, message="[ACME-7-01] Ring a bell")
    repo.squash("feat/b", "[ACME-7-01] Ring a bell (#8)")
    repo.drop("feat/b")
    same(lands(repo, one, two), rule5_YES, "a second build merged behind a reapply of the first")
    repo.revert(again)
    same(lands(repo, one, two), rule5_BACK, "and that reapply reverted behind it")

    repo = shop_of(tmp)
    one = built(repo)
    repo.squash("feat/a", KEYED + " (!7)")
    repo.there({"alert.txt": None}, message='Revert "%s" (!8)' % KEYED)
    same(lands(repo, one), rule5_BACK, "reverted by a merge request, whose title has a number as GitLab writes it")

    for how, bring in (("a merge", lambda repo: rule5_merge(repo, "feat/a", KEYED + " (#7)")), ("a squash", lambda repo: repo.squash("feat/a", KEYED + " (#7)"))):
        repo = shop_of(tmp)
        one = built(repo)
        brought = bring(repo)
        repo.revert(brought, *(("-m", "1") if how == "a merge" else ()))
        Repo.now[0] -= 5 * 86400
        repo.there({"log.txt": "said\n"}, message="chore: from a computer whose clock is behind")
        Repo.now[0] += 5 * 86400
        same(lands(repo, one), rule5_BACK, "%s that was reverted, behind a commit from a computer whose clock is five days behind" % how)

    repo = shop_of(tmp)
    one = built(repo)
    two = built(repo, files={"bell.txt": "b\n"}, push=False)
    repo.squash("feat/a", KEYED + " (#7)")
    repo.drop("feat/a")
    same(lands(rule5_second(repo, "second"), one, two), rule5_open("neither"), "a later build that stands on another computer alone, and the title of the earlier one, merged after it was written")

    repo = shop_of(tmp)
    one = built(repo)
    repo.revert(repo.squash("feat/a", KEYED + " (#7)"))
    before = Clone._out
    Clone._out = lambda self, *args: None if args[:2] == ("log", "--date-order") else before(self, *args)
    try:
        same(lands(repo, one), rule5_open("unreadable"), "git does not print the history of the default branch")
    finally:
        Clone._out = before


def group_merged_release(tmp):
    """A revert of the merge of a large release costs no content test for each commit that the merge brought, whether it brought the work or not."""
    def looked(brought, others):
        """(what the merged test says, how many content tests it made) once a release of the work's commit, where <brought>, and <others> more, each in the work's file, was merged and reverted."""
        repo, words = shop_of(tmp), "ONE\ntwo\nthree\n"
        one = built(repo, files={"list.txt": words})
        if brought:
            repo.there({"list.txt": words}, "release", message=KEYED + " (#7)")
        else:
            repo.squash("feat/a", KEYED + " (#7)")
        for n in range(1, others + 1):
            repo.there({"list.txt": words + "more\n" * n}, "release", message="feat: more %d" % n)
        repo.revert(rule5_merge(repo, "release", "Release 5"), "-m", "1")
        made, real = [], Clone._adds

        def counted(self, *pair):
            made.append(pair)
            return real(self, *pair)
        Clone._adds = counted
        try:
            return lands(repo, one), len(made)
        finally:
            Clone._adds = real

    for what, brought, want in (("that brought the work", True, rule5_BACK), ("that brought other work alone, after the work was merged", False, rule5_YES)):
        (small, few), (large, many) = looked(brought, 1), looked(brought, 8)
        same((small, large, many), (want, want, few), "a release %s, reverted: the same answer, and not one content test more for a release of eight commits more" % what)


def group_merged_no_answer(tmp):
    """Where no server has answered, nobody knows whether a pushed branch still stands or was deleted: its work is then neither missing nor merged by a title."""
    for what, fetching, want in (("without a fetch", False, rule5_open("tip")), ("after a fetch that failed", True, rule5_NOT_FETCHED)):
        def cut(repo):
            repo.git("fetch", "-q", "--no-prune", "origin")
            if fetching:
                repo.git("remote", "set-url", "origin", os.path.join(repo.box, "gone", "bookstore.git"))
        repo = shop_of(tmp)
        one = built(repo)
        cut(repo)
        same(lands(repo, one, fetching=fetching), want, "%s: a pushed branch that is missing on the default branch" % what)

        repo = shop_of(tmp)
        one = built(repo)
        rule5_colleague(repo)
        cut(repo)
        repo.git("update-ref", "-d", ORIGIN + "feat/a")
        same(lands(repo, one, fetching=fetching), want, "%s: a title, and of pushed work the clone's own branch alone" % what)
        repo.git("branch", "-q", "-D", "feat/a")
        same(lands(repo, one, fetching=fetching), want, "%s: a title, and the recorded commit alone" % what)
        same(lands(repo, entry(when=Repo.now[0], branch="feat/b"), fetching=fetching), rule5_YES, "%s: a title, and nothing of the work here, where no server has to say more" % what)


def group_merged_old_git(tmp):
    """[U05/AC09/TC35] and [TC44], in the whole answer: a git before 2.38, which cannot compare code."""
    made = a_prd(tmp, {"01": "built"})
    rule5_colleague(made.shop)
    merged_ = lambda answer: [repo["merged"] for repo in epic_of(answer, "01")["code"]["repos"]]
    same(merged_(answer_of(made)), ["no"], "an open pull request beside a colleague's commit that names the key, by the git that is here")
    with rule5_old_git(tmp):
        answer = answer_of(made)
        point = point_of(answer, "no clone")
        same((merged_(answer), point["about"], point["cause"], point["step"]), (["open"], "whether the code of ACME-7-01 is merged", MERGED_OR_NOT["no clone", "old"], {"do": TO_UPDATE, "name": None}),
             "AC09/TC35: the same by a git that is too old: open, and the step is to update it")
        made.shop.squash("feat/ACME-7-01", "feat: send alert 01 [ACME-7-01] (#3)")
        made.shop.drop("feat/ACME-7-01")
        answer = answer_of(made)
        same((merged_(answer), points_of(answer, "no clone")), (["yes"], []), "AC09/TC44: squashed under a title with the key, and its branch deleted: merged")
