# epic_needs_cases_u04_u05.py -- test cases of [U04] (what is behind), [U05] (what is not decided) and [U06/AC04] (only `code: none` says that an Epic has no code), each
# named by its ID in the check's name, beside those that epic_needs_selftest.py holds already. epic-needs.py --selftest executes this file in its own namespace, behind that
# file, whose builders and look-ups it uses; its own helpers carry the prefix u45_.

# Run on its own, this file has no script around it: _run_selftest is a name only that script defines.
if "_run_selftest" not in globals():
    raise SystemExit("epic_needs_cases_u04_u05.py: not run (it runs only inside epic-needs.py: "
                     "python3 plugins/workflows-core/scripts/epic-needs.py --selftest)")

u45_PRD, u45_ARD, u45_PRD_SPEC = PRD_DIR + "/prd.md", PRD_DIR + "/ard.md", PRD_DIR + "/specification.md"
u45_OF_PRD, u45_OF_ARD = {"of": "ACME-7", "document": "prd"}, {"of": "ACME-7", "document": "ard"}
u45_CITES = "The list of alerts, by [AD#10]"
u45_UNCLEAR = "The list of alerts, which [[ACME-7-01]] saves"
u45_COVERS = ("[US#1]", "[AC#1]")


def u45_blob(specs, path):
    """The blob of a file as the server's main holds it now."""
    specs.git("fetch", "-q", "--no-prune", "origin")
    return specs.git("rev-parse", "origin/main:" + path)


def u45_accepts(path, blob):
    """The lines of a head by which a version of a document above is accepted."""
    return "accepted:\n  - path: %s\n    blob: %s\n" % (path, blob)


def u45_behind(answer, n, *names):
    """{a document of an Epic: whether the answer says that it is behind}."""
    return {name: epic_of(answer, n)["documents"][name]["behind"] for name in names}


def u45_epic(specs, n, *lines, **how):
    """An epic.md as a_prd() writes it, marked, and built from the PRD as it stands."""
    return {at(n): epic_text(n, *lines, head=ups_of(specs, u45_PRD).splitlines(), covers=u45_COVERS, mark=True, **how)}


def u45_new_decision(specs, words="Each alert is saved twice."):
    """The server's ard.md with another Rule of its last decision, built from the PRD as before."""
    specs.there({u45_ARD: ard_text(words, ups_of(specs, u45_PRD))})


def u45_two_stories(first="The list shows each alert."):
    """A prd.md with two stories, each with one criterion of its own."""
    return ("---\nkind: prd\nkey: ACME-7\n---\n\n# Alerts\n\n## User Stories\n\n### [US#1] Be told\n\nAs a user, I want to be told, so that I can act.\n\n### [US#2] Stop an alert\n\n"
            "As a user, I want to stop an alert, so that it is quiet.\n\n## Acceptance Criteria\n\n**For [US#1]**\n\n- [AC#1] %s\n\n**For [US#2]**\n\n- [AC#2] A button stops an alert.\n" % first)


def u45_covered():
    return an_epic("01", documents={"epic.md": a_document("epic.md", text=epic_text("01", covers=u45_COVERS))})


def u45_lost(repo="bookstore-app", case="no clone", cause="none"):
    return Tri("open", (Open(case, cause, "ACME-7-01", "record", RECORD, repo=repo),))


def u45_points(answer, document):
    return [(point["case"], point["about"], point["line"]) for point in answer["points"] if point["document"] == document]


# ---- [U04/AC01]: every Epic is compared ------------------------------------------------------------------------------------------------

def group_u45_compared(tmp):
    made = a_prd(tmp, {"01": "done"})
    names = ("epic.md", "specification", "design")
    same(u45_behind(answer_of(made), "01", *names), dict.fromkeys(names, "no"), "U04/AC01/TC03: nothing above the documents of a built Epic has changed")
    made.specs.there({u45_PRD: prd_text().replace("shows each alert", "shows every alert")})
    epic_md = epic_of(answer_of(made), "01")["documents"]["epic.md"]
    same((epic_md["behind"], epic_md["behind_of"]), ("yes", [u45_OF_PRD]), "U04/AC01/TC01: the epic.md of a built Epic is behind the PRD that it cites")

    made = a_prd(tmp, {"02": like("epic", scope=u45_CITES)}, ard=True)
    u45_new_decision(made.specs)
    epic_md = epic_of(answer_of(made), "02")["documents"]["epic.md"]
    same((epic_md["behind"], epic_md["behind_of"]), ("yes", [u45_OF_ARD]), "U04/AC01/TC02: an Epic with only an epic.md, behind the ARD")

    made = a_prd(tmp, {"01": "epic"}, ard=True)
    made.specs.there({u45_ARD: ard_text("Each alert of [AC#1] is saved once.", ups_of(made.specs, u45_PRD))})
    same(answer_of(made)["above"]["ard"]["behind"], "no", "U04/AC01/TC04: the ARD of the PRD before the requirement changes")
    made.specs.there({u45_PRD: prd_text().replace("shows each alert", "shows every alert")})
    ard = answer_of(made)["above"]["ard"]
    same((ard["behind"], ard["behind_of"]), ("yes", [u45_OF_PRD]), "U04/AC01/TC04: the ARD of the PRD is behind the PRD")

    made = a_prd(tmp, {"01": "epic"}, ard=True)
    made.specs.there({u45_PRD: prd_text((931, "The list stops."))})
    ard = answer_of(made)["above"]["ard"]
    same((ard["behind"], ard["behind_of"]), ("yes", [u45_OF_PRD]), "U04/AC01/TC05: a new criterion that the ARD does not cite makes it behind all the same")


# ---- [U04/AC06]: a change that does not concern a document ----------------------------------------------------------------------------

def group_u45_not_concerned(tmp):
    with patched(prd_text=lambda *more, ups=(): u45_two_stories()):
        made = a_prd(tmp, {"01": like("specified", covers=("[US#1]", "[AC#1]")), "02": like("specified", covers=("[US#2]", "[AC#2]"))})
    made.specs.there({u45_PRD: u45_two_stories("The list shows each alert with its time.")})
    answer = answer_of(made)
    same((epic_of(answer, "01")["documents"]["epic.md"]["behind"], u45_behind(answer, "02", "epic.md", "specification"), points_of(answer, n="02")),
         ("yes", {"epic.md": "no", "specification": "no"}, []), "U04/AC06/TC01: a criterion of a story that only one Epic covers makes no document of the other behind")
    made.specs.there({at("02", DESIGN): design_text("02", head=ups_of(made.specs, at("02", SPEC), at("02")) + u45_accepts(u45_PRD, u45_blob(made.specs, u45_PRD)))})
    of_two = epic_of(answer_of(made), "02")["documents"]
    same([(name, of_two[name]["behind"], of_two[name]["accepted"]) for name in ("epic.md", "specification")], [("epic.md", "no", []), ("specification", "no", [])], "U04/AC15/TC05: an answer on which nothing rests is not named")


def group_u45_accepted_unknown(tmp):
    made = a_prd(tmp, {"03": "designed"}, ard=True)
    made.specs.there({u45_ARD: ard_text("Each alert is saved once.", ups_of(made.specs, u45_PRD)) + "\n### [AD#11]: One bell\n\n- **Rule**: There is one bell.\n"})
    spec = epic_of(answer_of(made), "03")["documents"]["specification"]
    same((spec["behind"], spec["accepted"]), ("open", []), "U05/AC09/TC05: a new decision that nobody cites, and no answer")
    made.specs.there({at("03", DESIGN): design_text("03", head=ups_of(made.specs, at("03", SPEC), u45_ARD, at("03")) + u45_accepts(u45_ARD, u45_blob(made.specs, u45_ARD)))})
    spec = epic_of(answer_of(made), "03")["documents"]["specification"]
    same((spec["behind"], spec["accepted"]), ("no", [{**u45_OF_ARD, "in": "design", "by": {"quoted": "Bea Holm"}}]), "U04/AC15/TC08: an answer without which it would not be decided is named")


def group_u45_accepted_and_moved_on(tmp):
    with patched(prd_text=lambda *more, ups=(): u45_two_stories()):
        made = a_prd(tmp, {"01": like("designed", covers=("[US#1]", "[AC#1]"))})
    first = "The list shows each alert with its time."
    made.specs.there({u45_PRD: u45_two_stories(first)})
    made.specs.there({at("01", DESIGN): design_text("01", head=ups_of(made.specs, at("01", SPEC), at("01")) + u45_accepts(u45_PRD, u45_blob(made.specs, u45_PRD)))})
    said = lambda: [(name, epic_of(answer, "01")["documents"][name]["behind"], [held["document"] for held in epic_of(answer, "01")["documents"][name]["accepted"]]) for name in ("epic.md",)]
    answer = answer_of(made)
    same(said(), [("epic.md", "no", ["prd"])], "a criterion that the Epic covers has changed, and an answer accepts it")
    made.specs.there({u45_PRD: u45_two_stories(first).replace("A button stops an alert.", "A key stops an alert.")})
    answer = answer_of(made)
    same(said(), [("epic.md", "no", ["prd"])], "and it is named still once a criterion has changed that is another Epic's")


def group_u45_accepted(tmp):
    """The answers count where lineage.py counts them: in a document that was built on the one that they are about (the plan's Constraints added after approval)."""
    made = a_prd(tmp, {"03": like("designed", scope=u45_CITES)}, ard=True)
    design_head = ups_of(made.specs, at("03", SPEC), u45_ARD, at("03"))
    u45_new_decision(made.specs)
    answer = answer_of(made)
    same(u45_behind(answer, "03", "specification", "design"), {"specification": "yes", "design": "yes"}, "U04/AC06/TC03: a decision that the specification's Epic cites has changed, and nothing is saved")
    same(epic_of(answer, "03")["documents"]["specification"]["behind_of"], [u45_OF_ARD], "U04/AC06/TC03: it is behind the ARD")

    made.specs.there({at("03", DESIGN): design_text("03", head=design_head + u45_accepts(u45_ARD, u45_blob(made.specs, u45_ARD)))})
    answer = answer_of(made)
    spec = epic_of(answer, "03")["documents"]["specification"]
    same((spec["behind"], spec["accepted"]), ("no", [{**u45_OF_ARD, "in": "design", "by": {"quoted": "Bea Holm"}}]), "U04/AC06/TC02: the version of the ARD was accepted for the specification, in the design built on it")
    same(u45_behind(answer, "03", "design"), {"design": "yes"}, "U04/AC06/TC02: an answer in the design's own head does not count for the design")
    made.specs.there({"notes.txt": "x\n"}, message="chore: go on", who=("Cem Aydin", "cem@example.com"))
    short = made.specs.shallow("specs", 1)
    alone = os.path.join(short.box, "alone")
    os.makedirs(alone)
    os.rename(short.root, os.path.join(alone, "specs"))
    answer = sound(load(os.path.join(alone, "specs"), alone, prd="ACME-7", fetching=False).answer(None))
    same(epic_of(answer, "03")["documents"]["specification"]["accepted"], [{**u45_OF_ARD, "in": "design", "by": None}], "U04/AC15/TC07: a clone with a shortened history does not show who gave the answer")


def group_u45_accepted_without_sources(tmp):
    """An answer about a document that does not say what it was built from, and who gave one: the author that the commit states."""
    made, spec = a_prd(tmp, {"03": "designed"}), at("03", SPEC)
    of_three = lambda: epic_of(answer_of(made), "03")["documents"]["specification"]
    named = lambda who: [{"of": None, "document": None, "in": "design", "by": {"quoted": who} if who else None}]
    made.specs.there({spec: spec_text("03", "Two")})
    head, now = ups_of(made.specs, spec, at("03")), u45_blob(made.specs, spec)
    made.specs.there({at("03", DESIGN): design_text("03", head=head + u45_accepts(spec, "e" * 40))}, who=ANA)
    same(of_three()["behind"], "open", "a specification that does not say what it was built from, and an answer that names no version of it")
    answered = made.specs.there({at("03", DESIGN): design_text("03", head=head + u45_accepts(spec, now))})
    answer = answer_of(made)
    got = epic_of(answer, "03")["documents"]["specification"]
    same((got["behind"], u45_points(answer, "specification")), ("no", []), "U05/AC09/TC48: its version was accepted in the design that was built on it, so there is no point about it")
    same(got["accepted"], named("Bea Holm"), "U05/AC09/TC48: the answer names no document above it, and the design that holds it and who gave it")

    passed_over = os.path.join(made.box, "passed-over")
    with open(passed_over, "w", encoding="utf-8") as fh:
        fh.write(answered + "\n")
    made.specs.git("config", "blame.ignoreRevsFile", passed_over)
    same(of_three()["accepted"], named("Bea Holm"), "[DT#33]: a list of commits to pass over that holds this one changes nothing")
    made.specs.git("config", "blame.ignoreRevsFile", passed_over + "-gone")
    same(of_three()["accepted"], named("Bea Holm"), "[DT#33]: nor does a setting that names such a list where there is none")
    made.specs.git("config", "--unset", "blame.ignoreRevsFile")
    made.specs.there({".mailmap": "Cem Aydin <%s>\n" % BEA[1]}, who=ANA)
    made.specs.catch_up()
    same(of_three()["accepted"], named("Bea Holm"), "[DT#33]: nor does a .mailmap with another name for this person")

    moved = PRD_DIR + "/EPIC-ACME-7-03-stop it: now"
    made.specs.on_main(("mv", os.path.dirname(at("03")), moved), ("commit", "-q", "-m", "docs: another name"), who=("Cem Aydin", "cem@example.invalid"))
    facts, specs, _ = seen(made.specs)
    same(_Lineage(facts, specs, "", set()).answered_by(moved + "/" + DESIGN, spec, now), "Bea Holm", "who gave the answer, and not who renamed the folder since, whose name holds spaces and a colon")
    made.specs.git("config", "diff.renames", "false")
    same(_Lineage(facts, specs, "", set()).answered_by(moved + "/" + DESIGN, spec, now), "Bea Holm", "also where the user's git is set to follow no renames")

    whole = Repo(tempfile.mkdtemp(dir=tmp))
    files = dict(epics_of("03"), **{spec: spec_text("03")})
    whole.write(files)
    blob = lambda path: (path, whole.git("hash-object", path))
    files[at("03", DESIGN)] = design_text("03", head=ups_text(blob(spec), blob(at("03"))) + u45_accepts(*blob(spec)))
    whole.here(files, push=True)
    whole.there({"notes.txt": "x\n"}, message="chore: go on")
    same(epic_of(answer_of(whole), "03")["documents"]["specification"]["accepted"], named("Ana Ruiz"), "a whole history whose first commit holds the answer names who gave it")


def group_u45_accepted_for_the_prd(tmp):
    made = a_prd(tmp, {"01": "epic"}, ard=True)
    spec = lambda head: "---\nkind: specification\nkey: ACME-7\n%s---\n\n# Specification\n\n## Scope\n\n- One list\n" % head
    built_from = ups_of(made.specs, u45_PRD, u45_ARD)
    made.specs.there({u45_PRD_SPEC: spec(built_from)})
    ard_built_from = ups_of(made.specs, u45_PRD)
    made.specs.there({u45_PRD: prd_text().replace("shows each alert", "shows every alert")})
    accepted = u45_accepts(u45_PRD, u45_blob(made.specs, u45_PRD))
    made.specs.there({u45_ARD: ard_text("Each alert is saved once.", ard_built_from + accepted)})
    same(answer_of(made)["above"]["ard"]["behind"], "yes", "U04/AC06/TC04: an answer in the ARD's own head does not count for the ARD")
    made.specs.there({u45_PRD_SPEC: spec(built_from + accepted)})
    ard = answer_of(made)["above"]["ard"]
    same((ard["behind"], [(held["of"], held["document"], held["in"]) for held in ard["accepted"]], ard["notes"]), ("no", [("ACME-7", "prd", "specification")], []),
         "U04/AC06/TC04: the version of the PRD was accepted for the ARD of the PRD, in the specification built on it")
    made.specs.there({u45_PRD_SPEC: spec(built_from + u45_accepts(u45_PRD, "e" * 40))})
    above = answer_of(made)["above"]
    same((above["ard"]["behind"], above["ard"]["notes"], above["specification"]["notes"]),
         ("yes", ["An answer in its specification accepts a version of the PRD for its ARD that the default branch did not come to after the one from which that was built, so it counts for nothing."], []),
         "[DT#11]: an answer for the ARD of the PRD that names a version which never was counts for nothing, and is named there")


# ---- [U04/AC05], [AC10] and [AC11] -----------------------------------------------------------------------------------------------------

def group_u45_what_is_behind(tmp):
    """[U04/AC10], in what the report shows of the program's answer."""
    made = a_prd(tmp, {"03": "specified"}, ard=True)
    made.specs.there({at("03", SPEC): spec_text("03", head=ups_of(made.specs, u45_ARD, at("03")), below="\nThe time is kept as [AD#10] says.\n")})
    u45_new_decision(made.specs)
    spec = epic_of(answer_of(made), "03")["documents"]["specification"]
    same((spec["behind"], spec["behind_of"], spec["step"]), ("yes", [u45_OF_ARD], runs(_UPDATE, "ACME-7-03")), "U04/AC10/TC01: the specification, the ARD above it that has changed, and the command")

    made.specs.there({at("03", SPEC): spec_text("03", "Two", head=ups_of(made.specs, u45_ARD, at("03")))}, "spec/ACME-7-03-more")
    answer = answer_of(made)
    same((epic_of(answer, "03")["documents"]["specification"]["step"], epic_of(answer, "03")["next"]), (merge_step("spec/ACME-7-03-more"),) * 2,
         "U04/AC10/TC02: the merge of the branch that holds the revision, and no command that writes another one")

    stale = late_one("design", Named("ACME-7-06", "specification", SPEC))
    six = epic_of(told_whole(some_facts(an_epic("06", no_code=True, documents={"specification": a_document("specification"), "design": stale}))), "06")
    same((six["documents"]["design"]["behind"], six["documents"]["design"]["step"], [need["run"] for need in six["needs"]], six["next"]), ("yes", None, [], None),
         "U04/AC10/TC03: no command for the design of an Epic without code")

    one = epic_of(told_whole(some_facts(coded("01", documents={"ard": [late_one("ard", ARD_OF_THE_PRD)]}))), "01")
    ard = one["documents"]["ard"][0]
    same((ard["behind"], ard["behind_of"], ard["step"], one["next"], one["done"]), ("yes", [u45_OF_ARD], runs(_ARD, "ACME-7-01"), runs(_ARD, "ACME-7-01"), True),
         "U04/AC10/TC04: the ARD of a done Epic, the ARD of the PRD above it, and the command")

    draft = beside_it(late_one("epic.md"), "unfinished", "epics/ACME-7-alerts")
    two = epic_of(told_whole(some_facts(an_epic("02", documents={"epic.md": draft}))), "02")
    epic_md, settle = two["documents"]["epic.md"], {"do": TO_SETTLE, "name": {"quoted": "epics/ACME-7-alerts"}}
    same((epic_md["behind"], epic_md["behind_of"], epic_md["step"], [need["run"] for need in two["needs"] if need["run"].startswith(_EPICS)]), ("yes", [u45_OF_PRD], settle, []),
         "U04/AC10/TC05: the branch that holds a draft of the epic.md, and no /product-workflows:epics for this key")


def group_u45_above_first(tmp):
    """[U04/AC11], the cases that group_steps does not hold, and [U04/AC05], those that group_beside does not."""
    late = lambda: an_epic("02", documents={"epic.md": late_one("epic.md")})
    same(step_of(some_facts(late()), "02"), runs(_EPICS, "ACME-7-02"), "U04/AC11/TC01: the epic.md is behind")
    same(step_of(some_facts(late(), documents=prd_docs(ard=beside_it(late_one("ard"), "waits", "ard/ACME-7-alerts"))), "02"), merge_step("ard/ACME-7-alerts"),
         "U04/AC11/TC08: a revision of the ARD already waits")
    drafted = an_epic("02", documents={"epic.md": beside_it(late_one("epic.md"), "unfinished", "epics/ACME-7-alerts")})
    same(step_of(some_facts(drafted), "02"), {"do": TO_SETTLE, "name": {"quoted": "epics/ACME-7-alerts"}}, "U04/AC11/TC11: the branch of a draft has to be merged or settled")

    alone = told_whole(some_facts(late(), an_epic("03")))
    same((alone["once"], alone["shared"], epic_of(alone, "02")["documents"]["epic.md"]["step"]), ([], [], runs(_EPICS, "ACME-7-02")),
         "U04/AC05/TC02: a step of one Epic alone stands in its row and in no entry above the lists")

    stale = lambda n, **more: an_epic(n, documents={"epic.md": late_one("epic.md"), **more})
    waiting = beside_it(missing_one("specification"), "waits", "spec/ACME-7-03-stop")
    answer = told_whole(some_facts(stale("01"), stale("02"), stale("03", specification=waiting), documents=prd_docs(ard=late_one("ard"))))
    same((answer["once"], epic_of(answer, "03")["next"]),
         ([{**u45_OF_ARD, "step": runs(_ARD, "ACME-7"), "epics": ["ACME-7-01", "ACME-7-02"]}], merge_step("spec/ACME-7-03-stop")),
         "U04/AC05/TC04: another step comes first for one of the three")

    answer = told_whole(some_facts(stale("01"), stale("02"), stale("03"), documents=prd_docs(ard=late_one("ard"))), "01")
    same((answer["once"], epic_of(answer, "01")["next"], answer["above"]["ard"]["step"]), ([], runs(_ARD, "ACME-7"), runs(_ARD, "ACME-7")),
         "U04/AC05/TC05: asked about one Epic alone, its row holds the step and no entry is shared")


# ---- [U04/AC14]: changed lines about waiting -------------------------------------------------------------------------------------------

def group_u45_changed_lines(tmp):
    first, mail = "[[ACME-7-01]]: the list", "[[ACME-7-02]]: the mail"
    came = {"came": [{"key": "ACME-7-02", "line": {"quoted": mail}}], "went": [], "worded": [], "code_none": None}
    made = a_prd(tmp, {"01": "epic", "02": "epic", "05": like("designed", first)})
    made.specs.there(u45_epic(made.specs, "05", first, mail), "epics/ACME-7-05-mail")
    same(epic_of(answer_of(made), "05")["changed_waits"], None, "U04/AC14/TC05: a line that is added on a branch alone is not shown")
    made.specs.there(u45_epic(made.specs, "05", first, mail))
    same(epic_of(answer_of(made), "05")["changed_waits"], came, "U04/AC14/TC03: before the design is revised, the line is shown")
    made.specs.there({at("05", DESIGN): design_text("05", "Two", head=ups_of(made.specs, at("05", SPEC), at("05")))})
    same(epic_of(answer_of(made), "05")["changed_waits"], None, "U04/AC14/TC03: the design was revised after the change, so no line is shown")


def group_u45_changed_lines_of_a_done_epic(tmp):
    mail = "[[ACME-7-02]]: the mail"
    made = a_prd(tmp, {"01": "done", "02": "epic"})
    made.specs.there(u45_epic(made.specs, "01", mail))
    one = epic_of(answer_of(made), "01")
    changed = one["changed_waits"] or {}
    same((one["done"], changed.get("came"), changed.get("went")), (True, [{"key": "ACME-7-02", "line": {"quoted": mail}}], []), "U04/AC14/TC08: a key that came for a done Epic")

    made = a_prd(tmp, {"01": like("done", mail), "02": "epic"})
    made.specs.there(u45_epic(made.specs, "01", mail + " to the user"))
    changed = epic_of(answer_of(made), "01")["changed_waits"] or {}
    same((changed.get("came"), changed.get("went"), changed.get("worded")), ([], [], [{"quoted": mail + " to the user"}]),
         "U04/AC14/TC09: a line of a done Epic that is worded anew brings and takes no key")


# ---- [U05/AC03], [AC04] and [AC06] -----------------------------------------------------------------------------------------------------

def group_u45_what_it_does_not_count_as(tmp):
    old = specified("03", documents={"specification": unsure("specification", Open("no sources", "", "ACME-7-03", "specification", SPEC))})
    three = epic_of(told_whole(some_facts(old)), "03")
    same((three["current"], three["ready"]), ("open", "no"), "U05/AC03/TC02: an Epic whose specification does not say what it was built from is not up to date")
    doubted = coded("01", documents={"design": unsure("design", Open("no sources", "", "ACME-7-01", "design", DESIGN))})
    one = epic_of(told_whole(some_facts(doubted)), "01")
    same((one["built"], one["current"]), ("yes", "open"), "U05/AC03/TC03: it is built all the same, though not up to date for certain")

    two = some_facts(coded("01", merged_=u45_lost()), drawn("02", u45_UNCLEAR))
    same(sorted((point["case"], point["epics"][0]) for point in told_whole(two)["points"]), [("named elsewhere", "ACME-7-02"), ("no clone", "ACME-7-01")], "U05/AC04/TC02: two causes are two entries")


def group_u45_metrics(tmp):
    metrics = ["[SM#91]", "[SM#92]", "[SMC#91]", "[SMC#92]"]
    text = lambda *more: prd_text(*more) + "\n## Success metrics\n\n" + "".join("- %s Half of the users read their alerts.\n" % name for name in metrics)
    rest = lambda *more, **how: told_whole(some_facts(u45_covered(), *how.get("epics", ()), requirements=E.inventory(text(*more))))
    answer = rest()
    same((answer["without_epic"]["metrics"], answer["without_epic"]["requirements"], points_of(answer, "no Epic")), (metrics, [], []),
         "U05/AC06/TC01: the metrics that no Epic covers stand apart, and no point asks for an Epic for them")
    answer = rest((931, "The list stops."))
    same((answer["without_epic"]["metrics"], [row["id"] for row in answer["without_epic"]["requirements"]]), (metrics, ["[AC#931]"]), "U05/AC06/TC02: a criterion does not stand among the metrics")
    answer = rest(epics=(an_epic("06", no_code=True),))
    six = epic_of(answer, "06")
    same((six["status"], six["needs"], six["waits"], points_of(answer, n="06")), ("without code", [], [], []), "U05/AC06/TC03: nothing of an Epic without code is open or waits because of them")


# ---- [U05/AC07]: the cases that are not decided ----------------------------------------------------------------------------------------

def group_u45_lines(tmp):
    """[U05/AC07]: the cases that a line makes, and a circle, over Facts."""
    one = lambda: an_epic("01")
    of_05 = lambda *lines: told_whole(some_facts(drawn("05", *lines), one()))
    told = lambda point: (point["about"], point["line"], point["question"])
    same(told(point_of(of_05(u45_UNCLEAR), "named elsewhere")), ("whether ACME-7-05 waits for ACME-7-01", {"quoted": u45_UNCLEAR}, "Does ACME-7-05 wait for ACME-7-01?"),
         "U05/AC07/TC01: a key in the middle of a line, with the line as the cause and the question")
    line = "[[ACME-7-44]]: the alerts"
    same(told(point_of(of_05(line), "no such Epic"))[:2], ("what ACME-7-05 waits for by the key ACME-7-44", {"quoted": line}), "U05/AC07/TC03: a key that no Epic has")
    answer = told_whole(some_facts(drawn("05", "[[ACME-7-02]]: the alerts"), an_epic("04", took_over=("ACME-7-02",)), an_epic("06", took_over=("ACME-7-02",))))
    twice = point_of(answer, "taken over twice")
    same((twice["about"], twice["claimed_by"], "ACME-7-05" in twice["epics"]), ("which Epic takes the place of ACME-7-02", ["ACME-7-04", "ACME-7-06"], True), "U05/AC07/TC04: two Epics have taken it over")
    line = "[[ACME-7-05]]: the alerts"
    same(told(point_of(of_05(line), "own key"))[:2], ("what ACME-7-05 waits for by the key ACME-7-05", {"quoted": line}), "U05/AC07/TC13: the key of the Epic itself")
    line = "[[ACME-7-01]] \u2014 shows the same alerts; neither Epic waits for the other."
    answer = of_05(line)
    same((told(point_of(answer, "denied"))[:2], epic_of(answer, "05")["depends"]), (("whether ACME-7-05 waits for ACME-7-01", {"quoted": line}), []),
         "U05/AC07/TC17: a wait that is denied in other words is open, and no dependency")
    circle = told_whole(some_facts(coded("01", "[[ACME-7-04]]: the list", merged_=u45_lost(), late=YES), drawn("04", "[[ACME-7-01]]: the list")))
    same((point_of(circle, "circle")["about"], circle["circles"]), ("whether ACME-7-01 and ACME-7-04 form a circle", []), "U05/AC07/TC16: a circle that cannot be told")


def group_u45_sources(tmp):
    """[U05/AC07]: what a document above, or the lack of a record of the sources, leaves open."""
    made = a_prd(tmp, {"02": "epic"}, ard=True)
    made.specs.there({u45_ARD: ard_text("Each alert is saved once.", ups_of(made.specs, u45_PRD)) + "\n### [AD#11]: Decision 11\n\n- **Rule**: Each mail is queued.\n"})
    answer = answer_of(made)
    point = point_of(answer, "may concern", "02")
    same((point["about"], "[AD#11]" in point["question"], epic_of(answer, "02")["documents"]["epic.md"]["behind"]), ("whether the epic.md of ACME-7-02 is behind", True, "open"),
         "U05/AC07/TC05: a new decision that the Epic does not cite, named in the question")

    made = a_prd(tmp, {"03": "specified"})
    made.specs.there({at("03", SPEC): spec_text("03")})
    answer = answer_of(made)
    same((point_of(answer, "no sources", "03")["about"], u45_behind(answer, "03", "specification")), ("whether the specification of ACME-7-03 is behind", {"specification": "open"}),
         "U05/AC07/TC06: a specification that does not say what it was built from")

    made = a_prd(tmp, {"01": "epic"}, ard=True)
    made.specs.there({u45_ARD: ard_text("Each alert is saved once.")})
    answer = answer_of(made)
    same((point_of(answer, "no sources")["about"], answer["above"]["ard"]["behind"]), ("whether the ARD of ACME-7 is behind", "open"), "U05/AC07/TC14: an ARD of the PRD that does not say what it was built from")


def group_u45_no_epic_for_it(tmp):
    """[U05/AC07/TC11] and [TC28]."""
    made = a_prd(tmp, {"01": "epic"}, more=((931, "The list stops."),))
    answer = answer_of(made)
    same((point_of(answer, "no Epic")["about"], row_of(answer, "[AC#931]")["covered_by"]), ("which Epic [AC#931] belongs to", None), "U05/AC07/TC11: a requirement that no epic.md covers")
    made.specs.there({at("08"): epic_text("08", covers=("[AC#931]",), mark=True)}, "epics/ACME-7-alerts")
    answer = answer_of(made)
    row = row_of(answer, "[AC#931]") or {}
    same((len(points_of(answer, "no Epic")), row.get("covered_by"), row.get("step")), (1, "ACME-7-08", merge_step("epics/ACME-7-alerts")),
         "U05/AC07/TC28: it stays open, with the Epic on a branch that covers it and the merge of that branch")


def group_u45_no_clone(tmp):
    """[U05/AC07/TC08]."""
    made = a_prd(tmp, {"01": "built"})
    made.specs.there({at("01", RECORD): record_text(entry("abcdef1", Repo.now[0], repo="bookstore-app"))})
    answer = answer_of(made)
    point = point_of(answer, "no clone")
    same((point["about"], point["repo"], point["step"]), ("whether the code of ACME-7-01 is merged", {"quoted": "bookstore-app"}, {"do": TO_CLONE, "name": {"quoted": "bookstore-app"}}),
         "U05/AC07/TC08: no clone of the repository that the record names, which is the one to clone")


def group_u45_cannot_be_read(tmp):
    """[U05/AC07/TC22] and [TC30]."""
    for what, n, document, file, stage, body in (("TC22: the design is a symbolic link", "03", "design", DESIGN, "designed", ("/etc/hosts",)),
                                                ("TC30: the specification is larger than 4 MiB", "03", "specification", SPEC, "specified",
                                                 spec_text("03", below="\n" + "One more line of the text.\n" * 180000))):
        made = a_prd(tmp, {n: stage})
        made.specs.there({at(n, file): body})
        answer = answer_of(made)
        same([held for held in u45_points(answer, document) if held[0] == "not read"],
             [("not read", "what rests on a file of the specs that is not read, such as whether the %s of ACME-7-03 is behind" % document, {"quoted": at(n, file)})], "U05/AC07/" + what)
        same(epic_of(answer, n)["documents"][document]["behind"], "open", "U05/AC07/" + what + ", so whether it is behind is open")


def group_u45_shortened_specs(tmp):
    """[U05/AC07/TC07] and [TC31]: a clone of the specs that holds its newest commit alone."""
    def shortened(made, name):
        short = made.specs.shallow(name, 1)
        return sound(load(short.root, made.box, prd="ACME-7", fetching=False).answer())

    made = a_prd(tmp, {"01": "built"})
    made.specs.there({at("01", DESIGN): design_text("01", "Two", head=ups_of(made.specs, at("01", SPEC), at("01")))})
    answer = shortened(made, "newest")
    same([point["about"] for point in points_of(answer, "design or record first")], ["whether the code of ACME-7-01 is behind"],
         "U05/AC07/TC07: the history does not show whether the design changed before or after the record")

    made = a_prd(tmp, {"03": "specified"})
    made.specs.there(u45_epic(made.specs, "03", scope="Two lists"))
    answer = shortened(made, "lacking")
    about = "whether the specification of ACME-7-03 is behind"
    same(([point["case"] for point in answer["points"] if point["about"] == about], u45_behind(answer, "03", "specification")), (["not read"], {"specification": "open"}),
         "U05/AC07/TC31: the clone lacks the version of the epic.md from which the specification was built")


# ---- [U06/AC04]: only `code: none` says that an Epic has no code ------------------------------------------------------------------------

def group_u45_without_code(tmp):
    made = a_prd(tmp, {"01": like("built", code="none"), "02": like("epic", scope="No code is changed: the help texts are written elsewhere"), "06": like("epic", code="none")})
    answer = answer_of(made)
    one, two = epic_of(answer, "01"), epic_of(answer, "02")
    same((one["status"], one["needs"], one["code"]), ("without code", [], None), "U06/AC04/TC01: the line beside an implementation record")
    same((two["status"], runs(_SPECIFY, "ACME-7-02")["run"] in needed(answer, "02")), ("active", True), "U06/AC04/TC02: a sentence of the scope alone does not say it")
    same((epic_of(answer, "06")["status"], needed(answer, "06")), ("without code", []), "U06/AC04/TC03: before the line is taken out")
    made.specs.there(u45_epic(made.specs, "06"))
    answer = answer_of(made)
    same((epic_of(answer, "06")["status"], needed(answer, "06")), ("active", [runs(_SPECIFY, "ACME-7-06")["run"]]), "U06/AC04/TC03: the line was taken out, and the change is merged")


def group_u45_without_code_on_a_branch(tmp):
    made = a_prd(tmp, {"05": like("epic", "[[ACME-7-08]]: the numbers")})
    made.specs.there({at("08"): epic_text("08", code="none", mark=True)}, "epics/ACME-7-alerts")
    answer = answer_of(made)
    commands = {_SPECIFY, _DESIGN, _IMPLEMENT}
    same([need for need in needed(answer, "08") if need.split()[0] in commands], [], "U06/AC04/TC04: a finished epic.md on a branch that says it has no code needs none of the three")
    five = epic_of(answer, "05")
    held = [*five["waits"], *five["implement_waits"], *(wait for need in five["needs"] for wait in need["waits"])]
    same([(wait["for"], wait["epic"]) for wait in held if wait["epic"] == "ACME-7-08" and wait["for"] in ("design", "code")], [], "U06/AC04/TC04: and the Epic that depends on it waits for none of them")
