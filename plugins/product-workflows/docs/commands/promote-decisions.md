# /promote-decisions

Promotes the team's architecture decisions to organisation ADRs, and proposes superseding ADRs where teams keep departing from one. It is run inside the architecture repository and opens two pull requests.

## Who runs it

The product architect, after [`/harvest-decisions`](harvest-decisions.md) has built the team knowledge base. Start it in a session whose project is the architecture repository: where other repositories are mounted read-only, the run stops before writing anything.

## Synopsis

```
/product-workflows:promote-decisions [--outcomes | [--reconsider] [--max <n>]] [--skip-feedback] [--enforce-model=<model>]
```

- `--outcomes` only records what became of the ADRs proposed before: which were accepted, rejected or closed. The run compares nothing, asks about no decision and drafts nothing, and its report says so.
- `--reconsider` proposes records marked `declined` or `rejected` again, and compares those marked `covered` with the architecture repository once more. Where the ADR or standard says only a part of the decision, or contradicts it, the run shows that and takes the mark back, unless you answer its row. A mark you gave yourself on a decision covered in part stays while that ADR or standard is in force and does not contradict the decision.
- `--max <n>` caps each shortlist (default 10); the rows past it are named beneath the list, and the answer `more` numbers them in the same run. `<n>` is a positive integer written in digits alone: a `--max` with no value, or with any other value — zero, a signed number, a fraction, a word — stops the run with `PROMOTE_BAD_MAX` before anything is written.
- Run flags: `--skip-feedback` and `--enforce-model`. The command emits no cost entry, so `--skip-costs` does not apply.

## How it runs

```mermaid
flowchart TD
    p0["Phase 0 — Guards"] --> p1["Phase 1 — Classify + model gate"]
    p1 --> p2["Phase 2 — Reconcile"]
    p2 --> p3["Phase 3 — Signals and comparison"]
    p3 --> p4["Phase 4 — Shortlist"]
    p4 --> p5["Phase 5 — Draft and check"]
    p5 --> p6["Phase 6 — Hand off"]
    p6 --> p7["Phase 7 — Session maintenance & feedback"]
```

1. **Reconcile.** Every ADR whose Context opens with `Origin: team decisions …` updates the records it names: `proposed`, then `accepted` or `rejected` as the ADR's status says.
2. **Signals.** A bundled script reads the knowledge base and the specs tree on the default branch, all but `security/`: the findings registers and the scan reports copied beside them are text a scanner wrote, so no line there counts. It finds how often each decision is cited from other PRDs, where it was departed from, and which ADRs designs and ARDs keep departing from. An entry an ARD has ticked under its open questions is settled and does not count, and neither does a link to something the architecture repository does not hold. An ADR is known by its id, its file's name or its number; a link that fits two is shown to you and counted for neither. A decision that its ARD comments out or no longer holds has a live record still: the run names it and goes on offering it, until the ARD gives it **Withdrawn:** and you harvest again. An ADR you asked to have superseded, in an [`/apply-decisions`](apply-decisions.md) run, is offered as well, however few depart from it, with the whole text of the review or decision that needs it.
   - **Weakness classes recurring across registers.** Where the specs repository keeps security findings registers — one per code repository, written by `/security-workflows:scan` — the run also reads, on the same default branch, each weakness class (a CWE) that two or more registers hold findings of that were judged real: a fix decided or under way, a finding reopened, a risk accepted, or a fix made in the last 180 days. A read-only script in `workflows-core` reads the registers and hands over checked fields only, never a finding's text, and neither the command nor its agents open a register.
   - **When they cannot be read.** A read that fails, or a default branch whose name holds a character the read does not pass, costs only those classes: the report says `weakness classes: not read` and why, and the run goes on as it would without them. A register that cannot be read is named in the report, so a run never reports no class because it saw nothing. A team decision record that cannot be read is counted and named there, and the run then says of a class only that no decision that could be read prevents it.
3. **Comparison.** `workflows-core:promotion-scout` (Opus, read-only) marks each candidate `covered`, `conflicts` or `new` against the architecture repository, and groups the records of different teams that decide the same thing. `covered` means that one ADR or standard says all of the decision or more; `conflicts`, that the decision allows what one forbids, a looser limit included. Where one says a part, the decision is `new`, and its row names what is left out. For each weakness class, it says whether an ADR or standard already covers it.
4. **Shortlist.** You get two ranked lists, promotions and superseding proposals, each row with its reasons. You answer by number: draft, decline (with a reason), or mark as already covered. That mark lasts: from then on [`/apply-decisions`](apply-decisions.md) and the commands that ground on your team's decisions go by the ADR or standard alone, and only a run with `--reconsider` compares the decision again. The run restates your answer with the branch the drafts will go on in the architecture repository, named by that repository's own branch convention; your **Go ahead** cuts it, and no separate question asks you to confirm the name — to use another, give `branch <name>` in your answer. It shows the number each draft gets too, with the files that number was read from and each file whose name leaves a doubt, such as a `2026-q3-review.md` among the ADRs. A file whose name holds a line break, or a mark that is not seen or turns the text round, or another sign that could mislead you, counts all the same, and is described by its folder instead of named. To use another number, give `number <n>`.
   - A decision that prevents a class recurring across registers, one no ADR or standard already covers, gains the reason `prevents CWE-89, which recurs in 3 registers (api, billing, web)`. On a promotion row it ranks on it, right after how many PRDs decided it; a decision listed as already covered or in conflict shows the reason too.
   - A class that no decision prevents and nothing covers is listed for information, with each register's last run date and a pointer to `/create-ard`. A class an ADR or standard already covers, or one whose preventing decision no row or entry on the lists names — a cluster's row names its members, and a superseding proposal may still name it among its evidence without counting as such a row — is counted in one line instead.
   - No ADR is ever drafted from a class alone. Where a run would number no row, nothing is asked and the run records only what reconciliation found and the marks it takes back. A run that holds a class and has no candidate decision does the same where the comparison with the architecture repository fails — even one whose designs and ARDs depart from an ADR, which that run then proposes no superseding ADR for.
5. **Draft and check.**
   - **Scaffold.** The repository's own ADR template is followed: the next number nobody has taken, its file-name pattern, its catalog entry where it keeps one. The number is past every ADR on the default branch, on any other branch of your clone or of origin, and past those your team's records still wait for, so a proposal still in review keeps its own. The report names each number held elsewhere, and by what.
   - **Write.** `workflows-core:adr-drafter` (Opus) writes the body. The command adds the overview row.
   - **Check.** The repository's own decision tests run, where it has any.
6. **Hand off.** One pull request in the architecture repository with the drafts. One in the specs repository on `kb/promote-<date>`, recording `promotion`, `promoted_to` and `promotion_note` on each record.

## What it needs

- **A writable architecture repository**: the session's own project — one holding an ADR folder and a catalog or radar file — or `$ARCHITECTURE_REPO_PATH` where that clone is writable. Where both are architecture repositories, and different ones, the run asks which. Its checkout must be clean, on its default branch and not ahead of origin; where it is behind, the run asks, save with `--outcomes`, whether to go on or to stop so that you can pull, since the pull request may otherwise conflict in the catalog and the table of ADRs. A completed run returns it to that branch.
- **`$SPECS_PATH`**, on its default branch, with `architecture/index.yaml` there, no uncommitted change under `architecture/`, and no unmerged `kb/` branch.
- **`python3`** — the signals are product-workflows' bundled script `scripts/promotion-signals.py`, run with `--layout prd`. `uv` is optional: it runs the repository's own decision tests, on your machine, once before anything is proposed and again after the drafts are written, from prebuilt wheels, which needs the network; without it the run says the tests did not run.
- **A full clone** of both repositories. The bundled script fetches nothing and runs no program the repository's own git configuration names, so in a partial clone, made with `--filter`, it stops where a file or folder it needs was never fetched, and the run stops with it, save where it was only to list the ADRs a review asked to replace, which the run then goes on without. The run's other git calls are plain ones.
- **`gh`** (optional): it opens both pull requests, and checks whether a pending promotion's pull request was closed. On GitLab it is not needed: the push opens the merge request. Where the architecture repository has no remote, the drafts stay on a local branch, for you to merge.
- **`glab`** (optional, for an architecture repository on GitLab): where GitLab's own client is installed and logged in to that host, the run reads from it which pending merge requests were merged or closed, and which open ones propose to supersede an ADR. Without it the run asks you which pending ones are still open, and says that it did not look for superseding proposals.
- **Security findings registers** (optional): the registers `/security-workflows:scan` keeps under `$SPECS_PATH/security/`, read on the default branch for the weakness classes that recur across them. None is required, and none ever stops the run.

## What it produces

- **In the architecture repository:** one `proposed` ADR per pick, its catalog entry where it keeps one and its overview row, on a branch, with a pull request. No existing ADR is edited: a superseding proposal changes the old ADR only when a human accepts it.
- **In the specs repository:** the promotion keys on each decided record, on a `kb/promote-<date>` pull request. The next harvest preserves them, and its README marks a record whose ADR was accepted.

### What is taken out of a text before it goes out

What looks like a password or a token is taken out of the commit message and the pull request's title and text, for the architecture repository and for the specs repository, right before they go out. `[left out: looks like a password]` stands in its place, and a line tells you what kind of thing went, and what to do if it was none. The run asks nothing.

**It is a net with holes, not a check to rely on.** It knows a secret by its shape alone: of 494 invented passwords and tokens it took out 66 in 100, and in less common places fewer than half. Of 419 harmless lines it changed fewer than 3 in 100. Read a pull request before you share it. Where the look cannot run, the text goes out as it is, and a line says so. It does not see:

- a password made of plain words, or of small letters alone;
- one in the shape of an Epic's key, two or three numbers of at most three digits each, that a sentence leads up to, *the root password: ROOT-12-34*, or that stands in a table's row whose first cell is an id, `| DB1 | Password | ROOT-12-34 |`; and one in brackets like an id, `[ADMIN-2024]`;
- a short one in the middle of a sentence;
- one with nothing beside it that says what it is: a user and a password written `admin / <password>`, an argument such as `login('jane', '<password>')`, a value in a table under a heading, or what a mail server or a database prints of a login;
- one whose name stands lines above it, or is in another language than English and German;
- one handed to a program by a short option it does not know, such as `-w <password>`;
- one in the name of a file or a folder, which goes out with the commit whatever the text says (before a commit, a token of a known form there is asked about).

### A question about what a commit adds

Before the run commits to the architecture repository, it looks through the lines the commit adds and the names of its files for what looks like a secret: a private key, a token of a known form, a password in an address, a password or a key given a value, an added `.env` or keystore file. Where it finds one, it names each place, never the value, and asks once for the whole commit:

- **Stop — leave it uncommitted so I can remove it (Recommended).** The commit is not made, and nothing is pushed. The files stay on the run's branch, staged save what holds the find, so the next `git commit` you type takes them; no mark is written in the specs repository, and the stop names the two ways on.
- **Not a secret — commit it.** The report names the place, and the run does not ask about it again as long as it stays as it is. It looks once more right before it commits, and asks about what has changed since.

**What it asks about in a page.** `password: <value>`, `**Password:** <value>`, `Password — <value>`, `` `DB_PASSWORD=<value>` `` and a table's row `| Password | <value> |`, with quotes or without, where the value could be real. One in the query of an address counts too, `https://…?api_key=<value>`; the `token` of a badge or another picture passes, a private picture's too. It does not see a password made of plain words, or of digits alone, nor a value under a table's heading, on the line after its name, or in a sentence without a sign, nor one in the shape of an Epic's key that a sentence leads up to, *the root password: ROOT-12-34*, or one in brackets like an id. A token of a known form in the name of a file or a folder is asked about, and shown by its first four characters.

A line that carries `gitleaks:allow` is not asked about. Where nobody can be asked, as in a run started with `claude -p`, the work stays uncommitted, and the report opens with that. Where the look cannot run, or cannot read a file, one that git-lfs keeps for instance, the run commits and says so. What a commit hook of the repository writes into the commit is not looked at. It knows a secret by its shape alone, so it does not replace reading what you commit.

## Gates

Each of these stops the run before anything is written:
- there is no architecture repository (`PROMOTE_NEEDS_ARCHITECTURE_REPO`), which [`/init-architecture`](init-architecture.md) sets up, or it is a folder of a larger repository or one git does not open (`PROMOTE_ARCHITECTURE_NOT_A_REPOSITORY`), read-only, dirty, off its default branch, or ahead of origin;
- `$SPECS_PATH` is unset, or its checkout is off its default branch;
- the knowledge base is missing;
- an earlier `kb/` branch is unmerged, a teammate's included, or records under `architecture/` are uncommitted. A branch deleted on `origin` does not count, save as [`/harvest-decisions`](harvest-decisions.md#what-it-needs) says;
- a session not on Opus, Fable or Mythos, unless you override; `--outcomes` runs on any.

**A decision test of the repository that fails already**, on the default branch, is named before anything is compared or proposed, and the run asks whether to go on. Stopping is recommended (`ARCHITECTURE_TESTS_FAILING`): such a test cannot check what the run drafts. Where you go on, the report and the pull request name it, and the tests that did not run. Tests that leave files in the clone stop the run too (`ARCHITECTURE_TESTS_WRITE`).

A test that fails only once the drafts are in, or a mark the script refuses, stops it before the commit, on the run's branch: the stop names it and how to go on. So does a *Stop* at [what looks like a secret](#a-question-about-what-a-commit-adds).

Every stop still ends with the run's terminal commit of the specs repository, which commits what an earlier run left there and prints the `Specs repo:` line, save a stop at the run's start where `python3` cannot run the specs-repository script, which makes no commit. A stopped run runs no session maintenance and writes no feedback.

## Example

```
/product-workflows:promote-decisions --max 5
```

## What it offers next

It asks no next-step question. The report ends with the steps that apply, also when there was nothing to promote:

1. Decide the ADRs in their pull request, setting each one's status to accepted or rejected before it merges: in its file, in its catalog entry and in its row of the ADR table, whichever of these the repository keeps. Accepting one that supersedes another also sets that one to superseded in the same places, with `superseded_by:` naming the new one in its file. An ADR that merged while it still said proposed binds nobody: each later run names it until its status is set.
2. Merge the specs repository's pull request, which holds the marks on the team's decisions.
3. Run `/promote-decisions --outcomes`: it records on the team's decisions what became of their ADRs.
4. Run [`/apply-decisions`](apply-decisions.md): it carries what is decided into the chapters.

After you merge either pull request, `/workflows-core:after-merge`, which the run names once it has pushed, checks the merge, brings that checkout back to its default branch and deletes the merged branch. It names what to run next: this command with `--outcomes`, where the ADRs are decided, and `/apply-decisions`. Where the ADR pull request was closed without merging, it says so, and that running this command with `--outcomes`, once the specs repository's pull request has merged, frees the team's records it had marked.

**Two proposals in review at once** conflict in the catalog and the table of ADRs, where the repository keeps them: keep both lines. They have different numbers, save where the run could not see the other one: in a clone nobody has pushed from, in a fork, or on a branch pushed after the run looked. With origin out of reach it goes by your last fetch, and the report says so. The number of a proposal that was closed, its branch deleted and your clone's reference to it removed, can be given again. If two do meet under one number, whoever merges second gives theirs the next free one, in its file's name and its title as well as in the three places above, and the next run corrects the team's records. Where the repository keeps neither a catalog nor a table, both can merge without a conflict, and the next run reports it, even where it has nothing to promote.

## See also

- [`/harvest-decisions`](harvest-decisions.md) — builds the records this command promotes.
- [`/create-ard`](create-ard.md), [`/specify`](specify.md), [`/update-spec`](update-spec.md) and `/dev-workflows:design` — ground on the records, and skip one once its ADR is accepted.
- [Architecture knowledge base](../workflow.md#architecture-knowledge-base) — the whole loop, from merged ARDs to organisation ADRs and back into grounding.
- The `architecture-promotion` reference (shipped in `workflows-core`, listed on its References page) — the procedure.
- The `architecture-kb` reference (shipped in `workflows-core`, listed on its References page) — the record format.
