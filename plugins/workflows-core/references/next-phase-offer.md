# Next-phase offer (embedded — shared reference)

<!-- reference-parts
part core always
part contract needs=rule-1,rule-3,rule-6,surface,overflow
part pm needs=contract,routing-graph,epics-precondition
part brd needs=contract,routing-graph
part proposals needs=contract,routing-graph
part pa needs=contract,routing-graph,epics-precondition
part pe needs=contract,routing-graph,epics-precondition
part dev needs=contract,routing-graph,epics-precondition,remaining-epics
part epics-precondition needs=routing-graph
part overflow needs=rule-3,surface
part after-merge
part not-pipeline needs=rule-1,rule-3,rule-6,surface
part maintainer private
part rule-1 helper
part rule-3 helper
part rule-6 helper
part surface helper
part routing-graph helper
part remaining-epics helper
alias contract "A next-step offer that names a downstream command must also name the merge" "Where a run emitted more than one" "resolution table" "merge-clause rule" "Epic fan-out" "rule 7" "Resolving this placeholder is not a rewording" "Where the placeholder sits in the text" "A specification that is there is revised"
alias remaining-epics "The remaining Epics are named"
alias rule-1 "rule 1" "Guidance-only"
alias rule-3 "rule 3" "Adaptive to outcome"
alias rule-6 "rule 6"
alias surface "universal minimum"
alias overflow "overflow rule"
alias pm "PM — ideation & framing"
alias brd "PM — the BRD-to-PRD route" "The landed condition"
alias proposals "PM — effort proposals (optional, and they gate nothing on the build ladder)"
alias pa "PA — architecture (optional)"
alias pe "PE — breakdown & specification"
alias dev "Dev — build, verify & deliver" "`/dev-workflows:implement` precondition" "A reported code defect's fix is routed"
alias epics-precondition "`/epics` precondition"
-->

<!-- part: core -->
The family-wide contract for the **next-phase offer**: the guidance every pipeline command
surfaces at the end of its run, naming the natural next command(s). Cited by all pipeline
commands so the routing graph and the offer rules live in ONE place (the same shape as
`emit-block` in `feedback-emission.md`).
<!-- /part -->

<!-- part: contract -->
## The offer contract (7 rules)
<!-- /part -->

<!-- part: rule-1 -->
1. **Guidance-only** — the offer NAMES the next command(s); it NEVER auto-invokes anything. **One exception, operator-elected:** an option the operator picks from the offer itself may run the command it names, as a complete run of its own — today only `/product-workflows:brd-split`'s *Ground now*, which runs `/product-workflows:prd-ground` on the children the operator chooses, after the split's pull request has merged (that command's *Ground now — the operator-elected continuation*). Nothing runs unless that option is chosen, the merge stays the operator's act, and every other option of every offer stays guidance. It exists because the operator would otherwise retype a command whose arguments the run already holds, with no decision between the two runs that the offer could not ask.
<!-- /part -->

<!-- part: contract -->
2. **Role-labeled** — it names the concrete command(s) for the next step, tagged with the owning
   role (PM / PA / PE / Dev / Security Engineer), even on a handoff — one person may wear several hats and just keep
   going. Never a bare "hand off to PA".
<!-- /part -->

<!-- part: rule-3 -->
3. **Adaptive to outcome** — a clean run points forward; a BLOCK / incomplete / cancelled run
   recommends resolving THAT first, not advancing.
<!-- /part -->

<!-- part: contract -->
4. **Mode-aware** — the forward recommendation is a PIPELINE handoff. In a command's direct /
   ad-hoc mode (no PRD/Epic context — `/dev-workflows:implement` direct, `/docs-workflows:document` doc-edit) it is OMITTED,
   not invented.
5. **Epic fan-out** — a command operating at **Epic scope** offers TWO branches (and `/dev-workflows:implement` names more before them: each follow-up task its Phase 1 printed, the run answered and its file still holds open, to tick once its change merges, then one for each other code repository it recorded a change for — the run from that repository, addressed to the unit it implemented, the Epic itself where it was one):
   - **Depth** — the next command for the SAME Epic (`/dev-workflows:design <EPIC>` → `/dev-workflows:implement <EPIC>`).
   - **Breadth** — the SAME command for the NEXT Epic under the PRD (`/dev-workflows:design <EPIC-1>` →
     `/dev-workflows:design <EPIC-2>`). For `/dev-workflows:implement` that is the line
     *The remaining Epics are named* prints for the rest.

   So a team can go `/dev-workflows:design E1 → /dev-workflows:design E2 → /dev-workflows:implement E1 → /dev-workflows:implement E2` OR
   `/dev-workflows:design E1 → /dev-workflows:implement E1 → /dev-workflows:design E2 …` — their call. Applies to the per-Epic commands
   only: `/product-workflows:create-ard <EPIC>`, `/product-workflows:specify <EPIC>`, `/dev-workflows:design <EPIC>`,
   `/dev-workflows:implement <EPIC>`. `/docs-workflows:document` and `/docs-workflows:release-notes` are PRD-level (whole-feature, run
   once after ALL Epics are implemented) and do NOT fan out.
<!-- /part -->

<!-- part: rule-6 -->
6. **Fully qualified when printed** — every command name the run PRINTS for the user to invoke is
   written `/<plugin>:<command>`, fully qualified with the plugin that ships it. A bare `/<command>` can resolve to a Claude Code built-in of
   the same name — Claude Code's own `/release-notes`, `/upgrade`, `/statusline` and `/feedback` all
   collide today, and the built-in wins; its `/design`, which makes a Design artifact, collides on the
   accounts it is switched on for — so the bare form is NEVER printed. Prose that describes the
   pipeline to a reader of the family's own source keeps the short form.
<!-- /part -->

<!-- part: contract -->
7. **One address, never a pair** — every offer prints exactly ONE positional address, because every
   keyed command takes exactly one (D4: a key encodes its own ancestry, so an Epic address is all an
   Epic-scoped run needs and the PRD is derived from the folder above it). An offer written
   `/product-workflows:specify <PRD> <Epic>` names an argument form no command accepts: the run reads the
   first token, and the second either disagrees with it or is refused. Write `/product-workflows:specify
   <EPIC>` for an Epic-scoped step and `/product-workflows:specify <PRD>` for a PRD-scoped one — the
   prefix of the folder the address resolves to is what sets the altitude, and a folder with none is
   placed by what it holds (`workflows-core:addressing` §4.1), so the offer
   never has to say it twice.

**A specification that is there is revised, never authored again.** Where an offer, an option or a line of a lane below would name `/product-workflows:specify <KEY>` and the default branch holds that unit's `specification.md`, it names `/product-workflows:update-spec <KEY>` in its place: the lead-in reads `Revise` for `Author`, and the address, the role, the marker and the `<merge-clause>` stay. `/product-workflows:specify` would hold the whole interview again and write the specification over, under ids its design, its code and its conformance record do not know; `/product-workflows:update-spec` takes what changed above it as its change list and keeps the ids. The test is `git -C "$SPECS_PATH" ls-tree --name-only "<default-ref>" -- './<unit folder>/specification.md' 2>/dev/null` printing the path. It is the default branch's copy alone, since `/product-workflows:update-spec` stops without one: a specification only in its folder or on an unmerged branch, any on a specs tree that is no git repository, and one git could not look for keep `/product-workflows:specify`, which goes on from what it finds. `/product-workflows:update-spec` applies no slice's ledger tests, so the line on them that follows an offer on a BRD-route slice speaks of the other runs it names. No other document needs the test: `/product-workflows:create-ard <KEY>`, `/product-workflows:epics <EPIC>` and `/dev-workflows:design <KEY>` each revise the one they find.
<!-- /part -->

<!-- part: remaining-epics -->
**The remaining Epics are named.** Where a lane line of the routing graph says "the remaining Epics", the printed offer never writes that phrase bare, nor a placeholder where a key belongs. It names **those that are built and not merged, and no other**, each by its key, one address each (rule 7), and then prints one line for the rest: `Which Epic of <PRD> can start next, and where the others stand: /workflows-core:epic-report <PRD> team`. The folder listing under the PRD folder is the set, never a key read out of a resume pointer, a report or a carry-forward line, and each name is held to `workflows-core:addressing` §2's class before anything in its folder is read, a folder outside it that may be an Epic folder named by its position with its remedy in place of a step, as §2's *A folder refused by its name* says, `<P>` the PRD folder's path. **Built** is a folder that holds an `implementation.md`; nothing is read of any other. **Not merged** is one that `workflows-core:implementation-format` §5's merged test, applied to each repository's latest block in that file as *A unit's work is merged* takes them there, did not show merged; one the run did not test is named with `merge not checked`. Each gets its next step, what the Dev lane's `/dev-workflows:implement <EPIC>` line names before that Epic's pull request merges — `/dev-workflows:conformance <EPIC>`, then `/security-workflows:scan <EPIC>` from each repository its `implementation.md` names, each beside the record its folder already holds of it (`_conformance.md`, `_security.md`) where it holds one — and then that pull request's review and merge. The offer orders them, the run's own pull request among them, by the PRD-level ARD's `### Landing order`, the list as the PRD folder's `ard.md` writes it — the same list `workflows-core:ard-resolution` returns as `landing_order` — each Epic placed where its `epic.md`'s `target:` stands in it. Where this Epic's own pull request has still to merge and the list places other targets before this Epic's, the offer names those targets and says: where an Epic of theirs is still to merge, this pull request merges after it. Epics whose targets stand in one place keep key order, and the offer asserts no order between them; where the PRD folder holds no `ard.md`, the ARD has no `### Landing order`, or an Epic has no `target:` or one the list does not name, the offer asserts no order for that Epic and says no recorded order places it. Where the run's unit is the PRD folder itself — a PRD implemented, traced or scanned as one unit — each Epic folder under it counts, and the unit's own pull request is placed by no target. Where none is built and unmerged, the offer says so and names none; where no other Epic stands under the PRD, or every other one was shown merged, or the PRD folder lies in no git repository, or in another than `$SPECS_PATH` stands in, which is the one that report reads, the line for the rest is left out.
<!-- /part -->

<!-- part: contract -->
**A next-step offer that names a downstream command must also name the merge.** The downstream command executes `require-on-main` (`${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §3) and stops while this phase's pull request is open, so an offer that reads "next: `/product-workflows:create-ard <KEY>`" without "once the pull request is merged" sends the user into a stop they were not warned about.

So the merge is named by every next-step offer that names a downstream gate its own run feeds. **An offer that names none does not**, and `/product-workflows:brd-proposal` is the case: it hands off an artifact no `require-on-main` gate targets — a later run of that same command reads it, which is a read and not a gate — and its own next-step options name no gate its run feeds, so it carries no clause anywhere — which is why the rule is stated against the gate the offer names rather than against membership of the `/product-workflows:brd-*` family, whose glob it matches. `/security-workflows:scan` is the same case: its register is bookkeeping, which no pull request hands off and no `require-on-main` gate targets, so none of its offers carries a clause. This reference ships in `workflows-core`, whose own commands print no offer that carries one: `/workflows-core:frames` makes only its handoff offer, `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.3's consent choice (*Not pipeline nodes*), and that offer carries no clause on purpose: nothing runs `require-on-main` on a frame-set index, so no downstream gate reads what it writes; and `/workflows-core:after-merge` prints the next step once the merge has happened, handing nothing off itself (*After the merge*). `/product-workflows:create-ard`'s prose offer of `/product-workflows:harvest-decisions` carries the clause too, though that command runs no `require-on-main`: it reads only the default branch, so an ARD not yet there is not harvested, and the clause names that wait. `/dev-workflows:conformance`'s offers of `/docs-workflows:document` and `/docs-workflows:release-notes` carry it as well, each where the run annotated a document the offered command takes its content from: neither gates that document, and neither reads the annotated copy until it merges — save where `<default-ref>` names no ref, as on a specs tree that is no git repository, where both read each document in its folder and neither offer carries it.

**And an offer that names the merge must name it truthfully, which means the clause is never unconditional.** A run that staged nothing — save where `phase-handoff.md` §2.3 re-publishes a reused branch, whose push row is then the line, or §2.6 opens a pull request for a reused branch already on `origin`, holding the deliverable unmerged, where none was opened for that push, whose row is then the line — or whose handoff the user declined, opened no pull request — and "once the pull request above is merged" then parks the operator waiting for a merge that will never happen, on a run they could often start immediately. Worse, the failing outcomes differ from each other — of those two, only one has a branch to name, and they are not the only two §4.1 defines. So an offer carries the clause as the placeholder **`<merge-clause>`**, resolved from the `Phase handoff:` line `phase-handoff.md` §4.1 actually emitted. **Where a run emitted more than one — §4.1 names the producers that do: `/brd-reconcile`, and `/dev-workflows:design` and `/product-workflows:specify` where their *Next Epic* loop hands off more than one Epic — the clause resolves from the line reporting the handoff of the artifact the offered command's gate targets**, which is the run's own deliverable rather than any ancillary one it also landed — on a *Next Epic* loop, the line of the Epic the offer names; for `/brd-reconcile`, `/brd-package` and `/prd-ground` — and, through `decisions.md`, `/create-prd`, `/create-ard` and `/specify` — gate on what the reconciliation record's handoff carried, not on the canonicalised customer review:

| §4.1 outcome | `<merge-clause>` resolves to |
|---|---|
| Committed, pushed, PR opened | `(once the pull request above is merged)` |
| PR already existed | `(once the pull request above is merged)` |
| PR not opened | `(once you open the pull request for <branch> and it is merged)` |
| PR not opened, origin holding no `<default>` | `(once <default> is pushed to origin, the pull request for <branch> opened into it, and merged)` |
| Push failed | `(once <branch> is pushed, its pull request opened, and merged)` |
| Push refused for access | `(once <branch> is pushed — this identity may not push to origin — its pull request opened, and merged)` |
| No remote | `(once <branch> is merged into the default branch — this specs repo has no remote, so no pull request will do it)` |
| Origin unreachable | `(once origin can be reached and <branch> is pushed, its pull request opened, and merged)` |
| Committed only | `(once <branch> is pushed, its pull request opened, and merged)` |
| Nothing to commit, the deliverable already on `<default>` | `(its inputs are already on the default branch — you can run it now)` |
| Nothing to commit, the deliverable on `<current>`, unmerged | `(its inputs sit on <current>, unmerged — it waits until <current> reaches the default branch)` |
| Nothing to commit, the deliverable changed on `<default>` after `<current>` was cut | `(the default branch changed its inputs after <current> was cut — merge the default branch into <current>, or run it from the default branch)` |
| Nothing to commit, the deliverable changed on `<default-ref>`, which the local `<default>` is behind | `(the default branch changed its inputs since your local copy of it — pull <default>, then run it)` |
| Commit failed | `(once the deliverable staged on <branch> is committed, pushed and its pull request merged)` |
| Stopped at the scan, its line saying that the deliverable is staged on `<branch>` | `(once the deliverable staged on <branch> is committed, pushed and its pull request merged)` |
| Declined by the user, or Stopped at the scan where its line says that the deliverable is written and uncommitted | `(once this run's artifacts reach the default branch — they are written but not there)` |
| Gate failed, or Switch refused where its line names no pull request to merge | `(once this run's artifacts reach the default branch — the handoff did not finish)` |
| Switch refused, its line naming <branch>'s pull request | `(once <branch>'s pull request, opened where it has none, is merged, or it is closed and <branch> deleted, and this run's artifacts reach the default branch)` |
| Anything else, or unresolvable | `(once this phase's artifacts are on the default branch)` |

`Branch name substituted`, `Stacked on another branch`, `Commits of a reused branch`, `Reused unfetched`, `Ignored declaration`, `Declaration unaccounted for`, `Record unreadable` and `Untracked default copy` are appends to another line rather than outcomes of their own — whatever branch the emitted line ends up naming is the branch the clause names. A *Nothing to commit* line can name two — the branch this run cut, removed or kept, and `<current>`, the branch it stands on, where the deliverable sits — and its clauses name `<current>`, never the cut branch. **The table resolves every outcome row of §4.1 that is not an append**, save *Stopped before the handoff ran* and *Not offered*, after which no offer carries a clause. **The catch-all is for a line that could not be read at all**, and for a *Nothing to commit* line saying that the deliverable could not be placed — never for another outcome §4.1 defines. Twice it fell short of that, and each omission dropped something the run was holding: at first *PR already existed* fell to a catch-all that never named the pull request the operator has to merge, and *No remote* to one that never named the local branch the artifacts are committed on; later *Commit failed*, added to §4.1 without a row here, fell to one that never named the branch its deliverable is staged on. **Which rows name a branch is the point**: the clauses for §4.1's declined and gate-failed lines carry none, nor does the one for a *Stopped at the scan* line that says nothing is staged. On the declined path, on that one, and on every gate-failed one but the part-way stop below, `handoff-to-main` left nothing on a branch, so there is no branch to send anyone to — the *Gate failed* line of a stage git refused (§2.3) names the branch the run was left on, which holds nothing this run committed or staged; on a `handoff act` that stopped part-way (§2.2), which may have committed or pushed, no branch can be named, since the run cannot tell what that call left. *No remote*, by contrast, commits, on a branch that exists and that nothing in that repository will ever push, and *Commit failed*, like a *Stopped at the scan* right before the commit, leaves the deliverable staged on a branch it cut, so each is exactly a row that must name one. Count the branch-naming rows off the table rather than off this sentence, and check a row added to §4.1 against it: the property is *left something on a branch* — committed or staged — and a row added without a branch where the run left something on one is the defect this paragraph exists to catch, save where the run cannot tell what was left, as on that part-way stop.

**Where the placeholder sits in the text, which is a convention of its own and stood in one adopter rather than here.** It never goes inside the code span that carries the command. In prose it takes a span of its own, after the command's — `/product-workflows:specify` and `/dev-workflows:design` write it that way — and in a `choices:` option it is plain text, which is how `/product-workflows:update-prd` writes it in both its offer box and its array. **The reason is the table above**: every value the placeholder resolves to is a parenthesised English sentence, so a clause inside the command's span makes the one line an operator copies end in a positional token of prose — and on an offer that *is* that one line, nothing beside it marks where the command ends. Inside an option it follows the command, its address, and any role or `(Recommended)` label; a purpose clause may follow it in turn, as `/product-workflows:brd-reconcile`'s *Package again* option does, so "last token of the option" is the common shape and not the rule. **Re-derive it rather than trusting this paragraph** — `grep -rn '<merge-clause>' plugins/*/commands/*.md`, and read each hit for whether the token sits inside a span that also holds a command — a `choices:` array quoted whole in one span aside; today none does, in prose or in an array. The test is the placeholder's own span and never the option's: an option may legitimately carry a code span for something else, and a few do.
<!-- /part -->

<!-- part: maintainer -->
**Where this rule applies: every next-step offer the dependent plugin family prints — `product-workflows`, `dev-workflows`, `docs-workflows` and `security-workflows` each print them, and `workflows-core` prints one alone, `/workflows-core:after-merge`'s, which names no gate a run of its own feeds and so carries no placeholder (*After the merge*; and the `/workflows-core:frames` sentence beside *A next-step offer that names a downstream command must also name the merge*, and *Not pipeline nodes* below); the commands named here are the ones this convention binds, and every one of them that names a downstream gate its run feeds carries the placeholder.** The `<merge-clause>` placeholder is the convention the `/product-workflows:brd-*` commands write their offers to — the five of the BRD-to-PRD route, and the programme umbrella `/product-workflows:brd-proposal` beside them, which matches the same glob without being a phase of that route — and an offer added to any of them carries it where it names a downstream gate the offering run feeds. `/product-workflows:prd-ground` left that family the day its own rename shipped — the rename made it stop matching `brd-*` — but every offer it prints still names a downstream command whose `require-on-main` gate that same run feeds, exactly as the route's five do, so it carries the convention too, under its own glob, `` `/product-workflows:prd-*` ``. It is equally the convention of the **seven** older pipeline offers, converted after the route shipped: `/product-workflows:create-prd`'s and `/product-workflows:update-prd`'s *Next steps* phases, `/product-workflows:create-ard`'s *Next-step offer (adaptive)* phase, the `### Next step` sections of `/product-workflows:specify` and `/dev-workflows:design`, `/product-workflows:idea`'s Phase 5 handoff offer, and `/product-workflows:epics`' `### Next step` section. Two more adopted it with `/dev-workflows:conformance`: `/dev-workflows:implement`'s `### Next step`, whose two `/conformance` offers and whose run from another repository gate the `specification.md` and `design.md` its Phase 4.5 hands off, and `/dev-workflows:conformance`'s own, where its PRD run annotated a document the offered command gates, or one a documentation command it offers takes its content from. Four of the first five hardcoded "once the pull request above is merged" on runs that reach outcomes opening no pull request; the fifth, `/product-workflows:update-prd`, named two downstream commands that gate this run's own PRD and stated no wait at all. **The sixth was left off this list for a round and was defective the whole time**: `/idea` Phase 5 recommended `/product-workflows:create-prd <KEY>` with no clause of any kind, while `/create-prd` Phase 0 step 3 rung 1 runs `require-on-main` on the very `idea.md` whose pull request that offer had just opened — this rule's own named failure, in the one adopter the rule's own adopter list omitted. It carries the placeholder now; and its `status: draft` branch, which hands nothing off so no row of the table above could resolve, names the `@<path>` read form instead of a wait. **The seventh became one when it gained a handoff**: `/product-workflows:epics` committed none of its drafts, so its offer of `/product-workflows:specify <EPIC>` had no pull request to wait on; once it hands its drafts off on an `epics/` branch, which `/specify` and `/product-workflows:create-ard` gate at Epic altitude, that offer and its `create-ard` one carry the placeholder. No offer in that family now names a downstream gate its own run feeds and states the wait unconditionally, and an offer added anywhere in it that names such a gate carries the placeholder. **Both proposal commands match those globs and are inside the rule by name rather than by adoption.** `/product-workflows:prd-proposal` and `/product-workflows:brd-proposal` author effort proposals, and both are covered by the two globs already named — there is no version of that work in which they sit outside this gate. The placeholder appears in exactly one option across the pair: `/prd-proposal`'s offer of `/brd-proposal`, whose `require-on-main` gate targets the `proposal.md` that same run has just written. Every other option either names a command gating on `prd.md`, which neither proposal command writes, or names the offering command itself.

**A gate enforces adoption, and it enforces exactly one half of this rule.** `scripts/check-docs.sh` check 11 asserts that every `choices:` option in the `/product-workflows:brd-*` and `/product-workflows:prd-*` families naming a command whose `require-on-main` target the offering run writes carries the `<merge-clause>` token. It derives those families from **every** such glob the scope paragraph above names — not only the first — the gate targets from `phase-handoff.md` §3.4's table, and what a run writes from each command's own `deliverable_paths` list. **Three things it does not check, and each is a place a defect has lived or can live:**

1. **Presence, not resolution.** The gate sees the token `<merge-clause>` in the option text. It cannot see which row of the table above a run resolves it to. Picking the wrong row is a real, shipped defect — an offer once told the operator to name a branch on a **declined** handoff, where `handoff-to-main` committed nothing and §4.1's declined line carries no branch. A reader who assumes the gate covers resolution will reintroduce that. The table above, and the sentence that three of its rows name a branch, are enforced by review alone.
2. **`choices:` arrays only.** An offer written as prose — a `### Next step` paragraph, a final-report sentence — is invisible to it. The universal minimum surface this contract defines is exactly the surface the gate does not cover. **It stays that way on a measurement, not by omission.** A prose reader needs a shape to tell an offer from a mention by, and the eight prose offers here that carried the clause in a code span when this was measured — before `/product-workflows:epics` gained its two — take six — introduced by `→`, by *offer*, by a list bullet or a table row, wrapped onto a line of their own, or quoted inside the line a command prints (`/product-workflows:create-ard`'s harvest line) — and one of them lets a single clause cover two commands: `/dev-workflows:design`'s two `/dev-workflows:implement` forms. A reader keyed on those introducers (`→`, *recommend*, *offer*, a bullet, a table cell), run over the two families above and the six older offers of that measurement, matched 53 command spans: 5 were offers carrying the clause, one was `/dev-workflows:design`'s offer, misjudged because its first form is not followed by the clause, and the other 47 carried none — usage lines, mid-run redirects, refusals and routes whose gate the offering run does not feed among them. Of the eight it missed three: the wrapped offer, the shared clause and the quoted line. The fenced offer boxes carry the clause as plain text, outside these counts. A gate built on that reader would fire on correct text, or make `/dev-workflows:design`'s offer print the clause twice, so a prose offer here is held by review.
3. **Declared paths only.** A run's writer set is what its command file lists after `deliverable_paths` =. A file a run writes but never declares there is not in that set, so an offer that should carry the clause because of it will not be asked to. This under-fires rather than over-fires, and a family command whose declaration yields nothing at all turns the build red rather than going quiet.

The gate is a floor under the convention, never a substitute for reading it: an offer can satisfy check 11 and still be false.

**The family scope is deliberate, and recorded here so widening is not re-proposed without new evidence.** Adoption is family-wide, as the scope paragraph above says; the gate is not. **Re-measured on the current tree, after `/update-prd`'s `deliverable_paths` declaration was corrected to name its grounding-file writes as backticked filenames.** Removing the family filter and running check 11 over every command in `product-workflows` — the plugin whose `/brd-*` and `/prd-*` families are this gate's scope — fires on **one** site and catches **none** of the six offers then converted for the paragraph above, `/product-workflows:epics`' being converted later. `/document` and `/implement`, two of the three sites an earlier measurement named, ship from `docs-workflows` and `dev-workflows` respectively and so fall outside this scope; `/update-prd`, the third, no longer fires — its `deliverable_paths` = declaration used to list what it writes in prose only ("the canonical PRD file", "the archived snapshot file"), which left the writer-extractor nothing to check any of its options against and dropped the whole command's offers out of coverage, but that declaration now also names `grounding/code-grounding.md` and `grounding/design-grounding.md` as backticked filenames (for the same reason the `consumed_by` write they carry needs committing), which gives the extractor a non-empty writer set and retires this hit; the two downstream offers that intersect it (`/specify`, `/create-ard`) already carry `<merge-clause>` in their option text, so nothing newly fails either. The one site that remains is `/product-workflows:specify`'s Phase 0 "PRD with 0 Epics" branch, which offers `/product-workflows:epics` with no clause — but it is a mid-run redirect rather than an offer, taken long before the offering run reaches its own handoff phase, so there is no §4.1 outcome line for a clause to resolve from. The six real defects this rule was written to fix stay invisible to the widened check as well, and for the same two reasons already given above: `/specify`'s and `/design`'s `### Next step` offers carry the intersection the check looks for but are missed for being prose, and the `choices:`-array offers among the six are missed because `phase-handoff.md` §3.4 and each offering command's own `deliverable_paths` declaration both name their targets in prose rather than as backticked filenames. A `choices:` array in `product-workflows` is a refusal or a mid-run branch point as often as it is an offer, and nothing in the file marks which; a gate that cannot tell them apart blocks correct work, and a gate that blocks correct work gets disabled. Same verdict, and the same reason, as the stop-routing check `scripts/check-docs.sh` records as never shipped. **The measurement is recorded here so widening is not re-proposed without new numbers: one correct site fired on, zero of six defects caught.**
<!-- /part -->

<!-- part: contract -->
**Resolving this placeholder is not a rewording.** The array is still presented verbatim per `${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md`'s *Choice lists are presented verbatim*, exactly as `<BRD-KEY>` or `<KEY>` is substituted in the same strings. A command that instead told the orchestrator to *adjust the wording* of an option would be contradicting that convention, which is why the variation lives in a placeholder and not in an instruction.
<!-- /part -->

<!-- part: surface -->
## Surface

The universal minimum is an adaptive **`### Next step`** section at the END of the command's
Final Report (guidance-only prose). A command MAY additionally present a richer interactive
`choices:` offer (the reference commands `/product-workflows:idea`, `/product-workflows:create-prd`, `/product-workflows:create-ard` do) — compatible,
not required.
<!-- /part -->

<!-- part: overflow -->
**When there are more forward options than the array can hold.** `AskUserQuestion` renders at most
four options (`${CLAUDE_PLUGIN_ROOT}/references/escalation-rules.md` §0), and several offers have
more forward steps than that. The prose is what carries the complete set — it is the universal
minimum precisely because it has no arity limit — so an overflowing offer resolves like this, and
never by silently deleting a route:

1. **List every option in the prose**, above the prompt, each with the command that runs it. A route
   named in prose is a route the operator can still take.
2. **The array carries `Stop here` plus the three the run's own outcome makes most likely**, in the
   same order the prose lists them. Rule 3 (adaptive to outcome) is what decides "most likely"; where
   a command already drops options on their own triggers, that filtering runs first and the cap
   applies to what survives it.
3. **Say, in one line, that the prose list is longer than the prompt** and that anything on it is
   reachable through the harness's free-text option. A demoted route the operator cannot find is the
   same defect as a deleted one. **Put that line where the dialog shows it, naming every route the
   array leaves out** — each with the command that runs it, in the prose's order, after
   `Not shown as an option:` — because a run can skip the prose it prints before a prompt, and a
   line in the prose would then point at nothing. It goes in the question's own text; where an
   array carries an option naming the rest, it goes in that option's `description` instead, the
   rule `${CLAUDE_PLUGIN_ROOT}/references/epic-picker.md`'s *The cap* states for a picker built
   from a listing. No option's label sends the operator to the prose list.

An offer whose options fit in four does none of this: the prose stays the universal minimum and the
array carries every option.
<!-- /part -->

<!-- part: routing-graph -->
## The routing graph (role-aware)
<!-- /part -->

<!-- part: pm -->
**PM — ideation & framing**

- `/product-workflows:idea` — refined → `/product-workflows:create-prd <KEY>` (PM), with
  `/product-workflows:create-prd <KEY> @<path to idea.md>` beside it where the handoff was declined
  or stopped at the scan, or its gate, switch or commit failed; draft → `/product-workflows:idea <KEY> <the same source>` (PM, refine) or
  `/product-workflows:create-prd <KEY> @<path to idea.md>` (PM, proceed on a draft — not recommended).
  Where the folder already holds a `prd.md` that is no draft (`epic-picker.md`, *Finished, or a draft*), each `/product-workflows:create-prd` of these is
  `/product-workflows:update-prd`: it takes in the brief as the default branch holds it, or as a note
  where `@<path to idea.md>` names it.
  The `@<path>` is what reads an `idea.md` on no branch this plugin hands off directly: `/create-prd <KEY>` alone names such a
  file and does not read it in contract — it reaches it only through its same-session rung or a path
  the operator types (`/product-workflows:idea` Phase 5).
- `/product-workflows:create-prd <ADDRESS>`:
  `/docs-workflows:release-notes <PRD>` (PM — draft the release note; recommended clear next step: it reads the PRD as its own unmerged `prd/` branch holds it where the specs checkout stands there, as a committed handoff leaves it, whatever `-<n>` suffix the handoff gave that branch's name, and never an uncommitted copy, so it waits on no merge); hand to PA
  *(optional)* → `/product-workflows:create-ard <PRD>`, which gates this PRD and so carries `<merge-clause>`; or hand to PE → `/product-workflows:epics <PRD>`, which gates this PRD and so carries `<merge-clause>` too (or `/product-workflows:specify <PRD>`, which gates it as well and so carries the clause).
- `/product-workflows:update-prd <KEY>` — re-entry, not a linear node: reached when `/product-workflows:create-prd` redirects an existing-PRD call, when `/product-workflows:idea` refined the brief of a folder that already holds a PRD, or when a later phase forces a PRD refresh. Its Phase 6 offers re-runs only for existing downstream artifacts, recommends those affected by the update, and skips the picker when none exist, without skipping terminal bookkeeping; where the PRD has no Epic yet, it names `/product-workflows:epics <PRD>` `<merge-clause>` in prose. Candidate routes are `/docs-workflows:release-notes <PRD>` (PM), `/product-workflows:create-ard <PRD>` (PA), one `/product-workflows:epics <EPIC> [<EPIC> …]` (PE) with every Epic the update reaches, and `/product-workflows:epics <PRD>` beside it where it added a requirement that replaces none, and `/product-workflows:update-spec <PRD>` (PE) — the revision of an existing specification, which `/product-workflows:specify` would rewrite from scratch. The architecture, Epics and specification routes each gate this PRD and so carry `<merge-clause>`; the release-note route gates nothing and carries none, since it reads the PRD as its own unmerged `prd/` branch holds it where the specs checkout stands there, as this run's committed handoff leaves it, whatever `-<n>` suffix the handoff gave that branch's name — where that handoff's outcome left the update committed nowhere — `workflows-core:phase-handoff` §4.1's *Declined by the user*, *Stopped at the scan*, *Gate failed*, *Switch refused* or *Commit failed* — the run says before the list that a re-draft then reads the PRD's copy from before this update. On a BRD-route slice — the feature folder carrying a `brd-link.md` — the architecture route is named as it stands, since `/product-workflows:update-prd` applies none of the slice's ledger tests, and is followed, once, by `On a BRD-route slice that run applies the slice's ledger tests and stops where they fail, naming the run its stop names — '/product-workflows:brd-split' in the form that applies, or '/product-workflows:prd-ground' — or no command (workflows-core:phase-handoff §4.4, The first missing document).` — which that command prints, citing `coverage-ledger-format.md` §5 in its own text, in this sentence's place: once beside the list and once in the question's own text.
<!-- /part -->

<!-- part: brd -->
**PM — the BRD-to-PRD route**

- `/product-workflows:brd-build <BRD-KEY> @<file or folder> …` — optional, in front of the route: one
  BRD out of a customer's files → `/product-workflows:brd-intake <BRD-KEY> @<the BRD it wrote>` (PM),
  which reads it in the working copy.
- `/product-workflows:brd-intake <BRD-KEY> @<brd-file>` — the route's entry point → hand to PM →
  `/product-workflows:brd-split <BRD-KEY> "<how to cut it>"` (PM; the instruction is mandatory on a
  root, since a root is never ground and carries no finding to cluster by).
- `/product-workflows:brd-split <BRD-KEY>` on a root (`split_mode: full`) → `/product-workflows:prd-ground <CHILD-KEY>` (PM) once per child that **gained a row this run** — run here by the offer's *Ground now* where the operator elects it (rule 1's exception), or typed later — the slices the run keyed and still claiming at least one `[BR#n]`, plus any standing child its walk newly resolved a row to, or one of whose requirements its reconcile step reworded from a revised document — each such child re-entering the route at grounding. **The set is what the run did, never what the tree looks like afterwards**, and both directions of that matter: a non-empty child that gained nothing, and none of whose requirements was reworded, has grounding that still covers everything it claims, so offering a re-run for it asks an operator to re-derive work nothing needs; and a **standing receiver** — a child that already stood and has just been given a row, the one whose grounding demonstrably no longer covers what it claims — is the child that most needs the offer and is exactly what a set defined over emptiness would miss. A child whose `claims:` list is empty — including one the parent's walk emptied by withdrawing a claim, **provisional or committed**, leaving it holding only orphan rows — is a standing empty child (`/product-workflows:brd-split` Phase 7), and grounding it stops at `PRD_GROUND_EMPTY_INVENTORY`, so it is not offered either. The root's own key is offered no further: `/product-workflows:brd-interview` refuses any root outright.
- `/product-workflows:prd-ground <CHILD-KEY>` (PM) → `/product-workflows:brd-split <CHILD-KEY>` (PM),
  which always runs `allocate-only` here (`/product-workflows:prd-ground` never resolves a root) and
  creates no further child → `/product-workflows:brd-interview <CHILD-KEY>` (PM). Where no row of the
  slice's ledger reads `unallocated`, as after a `--rebaseline`, that `/product-workflows:brd-split` run
  does nothing, and `/product-workflows:prd-ground` offers `/product-workflows:brd-interview <CHILD-KEY>` itself.
- `/product-workflows:brd-interview <BRD-KEY>` → `/product-workflows:brd-package <BRD-KEY>` (PM), offered
  only where this run's own state is one `/product-workflows:brd-package` would accept
  (`/product-workflows:brd-package` Phase 0 owns that test), and beside it, where a question is held for the customer, `/product-workflows:brd-reconcile <BRD-KEY> --contract` (PM), which records first an answer a contract document the customer issued or signed already gives, so the package leaves that question out; otherwise → another
  `/product-workflows:brd-interview <BRD-KEY>` round (PM), or `/product-workflows:prd-ground <BRD-KEY>` (PM)
  for a question no finding bears on yet. Where nothing is left for the customer to review, the slice is
  decided and hands over from here, with no reconciliation: → `/product-workflows:create-prd <BRD-KEY>`
  (PM), `/product-workflows:create-ard <BRD-KEY>` (PA, optional) and `/product-workflows:specify <BRD-KEY>`
  (PE), on the conditions `/product-workflows:brd-reconcile`'s advancing list applies, stated in this
  lane's `/product-workflows:brd-reconcile` bullet — all three where the slice passes its ledger
  tests and *The landed condition* holds, and not where the customer's latest decision asks for a requirement
  the ledger does not build, or a finding their review disputes is unanswered, save `/product-workflows:create-prd` where it holds on a
  `prd.md` the slice holds. Here the slice's ledger tests
  reduce to PRD-eligibility: `/product-workflows:brd-interview`'s own Phase 0 refuses a slice with a
  row still `unallocated`, so the `covered-here` test is what its offer has left to read
  (`/product-workflows:brd-interview`'s next-step phase owns that list).
- `/product-workflows:brd-package <BRD-KEY>` → *(the customer reviews it off-platform, and the round
  holding each customer question stays open until the answer comes back, or the question stops
  applying, or `/product-workflows:brd-reconcile <BRD-KEY> --contract` records an answer the customer already gave in a contract document; a question that stopped applying because its requirement defects were withdrawn, or its requirement dropped, applies again, held for the customer and its round open again, where `/product-workflows:brd-reconcile` puts one of those defects or that requirement back)* →
  `/product-workflows:brd-reconcile <BRD-KEY> [@<review-file>]` (PM) — `@<review-file>` on the
  archive route, and on the repository route only where the customer sent a file back instead of
  committing the review beside the bundle, which `/product-workflows:brd-reconcile` finds without a
  path; `/product-workflows:brd-package`'s own offer writes this as its `<review-clause>`.
- `/product-workflows:brd-reconcile <BRD-KEY> [@<review-file>]`, or `--contract [@<contract-answer record>]` → the route's hand-over into the PRD
  pipeline for a slice the customer reviewed (a slice needing no review hands over from
  `/product-workflows:brd-interview`, above), and its own re-entry. **Re-entry:** another `/product-workflows:brd-interview <BRD-KEY>`
  round where a decision reads `reopened`, a code defect or a finding is flagged and no round has answered it, or the customer's latest decision
  asks for a requirement the ledger does not build and no round has answered that, and no
  round stays open holding only questions held for the customer, or where a round stays open on a question `/product-workflows:brd-package`'s rounds gate
  refuses — a *deferred*, *untagged* or *needs grounding* question, a `[V]` whose wait on the customer
  this run ended among them, save a `[V]` deferred only on questions held for the customer — which that
  run resumes, with `--round <N>` naming that round where more than one round is open —
  `/product-workflows:brd-package <BRD-KEY>` where questions
  remain for the customer, where a decision they rejected and the team has decided again, or a `still not built` on a requirement they asked for, waits for their answer, or where a contract-mode run froze an answer and that command has something to send, `/product-workflows:prd-ground <BRD-KEY> --rebaseline` where the review
  challenged a code or a design finding, the run before the round that puts their words to the team, or `/product-workflows:brd-reconcile <BRD-KEY> @<review-file>` on the same review where this run could only record a dependent's sweep — `--contract @<the contract-answer record>` after a contract-mode pass — or left a requirement the customer calls missing recorded for a human, or with `@<the customer's reply> --free-text` where the operator sent back a row on a requirement or a decision, or the review is `not-approved` or names a blocker. **Advance is offered off the slice key this run reconciled** —
  `/product-workflows:brd-reconcile` itself never resolves a root, so there is no level of its own
  left to test here. The BRD route on `/product-workflows:create-prd`, `/product-workflows:create-ard`
  and `/product-workflows:specify` all ship, and that command's next-step phase offers all three off
  that key. Each of the three still refuses a `BRD-` folder in its own Phase 0
  (`CREATE_PRD_BRD_NOT_SLICED`, `CREATE_ARD_BRD_NOT_SLICED`, `SPECIFY_BRD_NOT_SLICED`;
  `product-workflows:coverage-ledger-format` §5) — a defense this offer never needs to invoke, since
  the key it hands over is always the slice `/product-workflows:brd-reconcile` was given.
  **The three are offered only on a run that left nothing to re-enter for.** Advance and re-entry are
  separate arrays, not one: where a
  decision reads `reopened`, a `[C]` is held for the customer, an answer or a row was sent back, a missing requirement was recorded for a human, a finding their review disputes is unanswered or its challenge of the derivation matrix is not recorded as upheld, the review reads `not-approved` or names a blocker, a flagged code defect is unanswered, the customer's latest decision asks for a requirement the ledger does not build, a decision they rejected and the team has decided again waits for their answer, or that run could only record a dependent's sweep, left a round open on a question `/product-workflows:brd-package`'s rounds gate refuses, or, in contract mode, froze an answer while `/product-workflows:brd-package` has something to send, all three advance options are dropped: a `reopened` record may not
  be consumed downstream (`product-workflows:decision-register-format` §3) and all three consume the
  register, a dependent recorded-not-written still reads a position the customer has since
  settled, and an answer recorded from the operator's reading of a contract document reaches the customer only in the register a package ships (`product-workflows:decision-register-format` §10). On an advancing slice run, each of the three carries two further conditions:
  - **The slice's ledger tests, for all three** — the reconciled ledger leaves no row the slice's
    `brd-link.md` `claims:` names `unallocated`, and at least one `covered-here`, read off the slice's
    `coverage-ledger.md` (`product-workflows:coverage-ledger-format` §5):
    each of the three applies them in its own Phase 0, whatever the slice holds, and stops on a slice
    that fails them (`CREATE_PRD_BRD_UNALLOCATED`, `CREATE_PRD_BRD_NOT_ELIGIBLE`,
    `CREATE_ARD_BRD_UNALLOCATED`, `CREATE_ARD_BRD_NOT_ELIGIBLE`, `SPECIFY_BRD_UNALLOCATED`,
    `SPECIFY_BRD_NOT_ELIGIBLE`). Where they fail, or cannot be read, all three are dropped, and the
    offering command says why in its own words. **The two files are read as the three's stops will
    read them** (`product-workflows:coverage-ledger-format` §5.2, *The tests are read as the default
    branch holds the files*): one the offering run's own handoff carries — the one its
    `<merge-clause>` resolves from — as that run left it, since it reaches the default branch with
    that handoff, which the three already wait for, and every other as `<default-ref>` holds it, with
    `git -C "$SPECS_PATH" show '<default-ref>:./<path>' 2>/dev/null`, never from the working tree. Where the slice's
    folder holds such another that `<default-ref>` does not, no test is read and all three are
    dropped, the offering command naming in their place that file, by path, as in the folder and not on the default branch, with its state and its landing, as `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's *Naming a landing* names them, a `<new-branch>` under `brd/`; where
    `<default-ref>` holds it and the working copy differs, by `phase-handoff.md` §3.2's *Worktree
    matches the ref* test
    (`Skill(skill: "workflows-core:reference", args: "phase-handoff")`),
    and the tests fail, the offering command prints §5.2's *landing line*
    after saying why, since the working copy may already hold what the run it names would write. No
    `Landed copy:` line is printed for them. On a specs tree that is no git repository, for a slice
    folder outside the work tree of the repository `$SPECS_PATH` stands in, or where `<default-ref>`
    does not exist, the files are read where they stand and neither applies.
  - ***The landed condition*, for all three** — the slice's `prd.md`, where one is written, is
    landed. `/product-workflows:create-ard` and `/product-workflows:specify` each run the PRD gate on
    every route (its Phase 0, *Gate the PRD*): on a slice that passed the tests and holds no
    `prd.md` the gate's `absent` branch proceeds — the ordinary state for both, since
    `/product-workflows:create-prd` is a prerequisite for neither on a slice — while a `prd.md` the
    slice holds and never handed off, on an unmerged branch or in the folder and on no branch this plugin hands off, stops
    both, as it does on the idea route, naming its landing. `/product-workflows:create-prd`, which
    writes that file and gates no copy of it, does not stop on one, but counts it as found and opens
    on its existing-PRD question (`/product-workflows:create-prd` Phase 0 step 6, Phase 1 step 2),
    whose recommended answer stops for `/product-workflows:update-prd`: named beside a landing that
    says to land the file first, it would send the
    operator the other way, so it is dropped with the two. The offering run writes no `prd.md` and
    gates none, so before it names any of the three — and only on a slice that passed the tests,
    since on any other all three are dropped already — it reads where that file stands. It
    is a read and nothing more: the offering run runs no `require-on-main` on the file and gates
    nothing on it. Where `$SPECS_PATH` is unset or empty, or names a specs tree that is no git
    repository (`git -C "$SPECS_PATH" rev-parse --git-dir` fails), the slice folder's own file decides,
    and the condition holds with or without a `prd.md` there: there is no ref to land it on, and on
    `require-on-main`'s `unmanaged` each of the two's *Gate the PRD* goes on either way — where one
    is there, `/product-workflows:create-prd` is left out as on `<default-ref>` (below). A slice
    folder outside the work tree of the repository `$SPECS_PATH` stands in —
    `git -C '<the slice folder>' rev-parse --show-toplevel`
    failing, or printing other than `git -C "$SPECS_PATH" rev-parse --show-toplevel` prints — is read
    as `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's *The first missing document* reads
    one (`Skill(skill: "workflows-core:reference", args: "phase-handoff")`),
    its own `prd.md` deciding: the condition holds —
    `/product-workflows:create-prd` left out where that file is there, as on `<default-ref>` (below)
    — and each command the offer names for that folder is followed, in the prose beside the list, by
    that rule's sentence.
    Otherwise test the ref first,
    `git -C "$SPECS_PATH" rev-parse --verify --quiet "<default-ref>"`, `<default-ref>` being the ref
    `workflows-core:specs-repo-git` §3.2 resolves for the default branch; then read the slice's
    `prd.md` by its state, as `phase-handoff.md` §4.4's *The first missing document* reads a
    document (`Skill(skill: "workflows-core:reference", args: "phase-handoff")`) — with `phase-handoff.md` §3.2's read-only primitives and a look in the slice folder,
    one that is nowhere being no gap on a slice that passed the tests. Then:
    - **On the default branch, or nowhere** — on `<default-ref>`, or in no folder and on no branch this plugin hands off — the
      condition holds, and all three are named, save `/product-workflows:create-prd` where the file is
      on `<default-ref>`, in whose place it offers `/product-workflows:update-prd <SLICE-KEY>`
      first, recommended, with `<merge-clause>`, since that run reads the register and the ledger as `<default-ref>`
      holds them;
      `/product-workflows:create-prd` counts the file as found and opens on its existing-PRD question, whose
      recommended answer stops for `/product-workflows:update-prd`, as it does beside an unlanded one.
    - **Not landed** — on a plugin branch and not on `<default-ref>` (`phase-handoff.md` §3.3's rows
      D and E), or in the slice folder and on no branch this plugin hands off (row F) — none of the three is named. In their
      place the offering run prints
      `<SLICE-KEY>'s prd.md is not on the specs repository's default branch yet, and /product-workflows:create-ard and /product-workflows:specify stop until it is — land it first:`,
      `<SLICE-KEY>` being the key the offer names, then its landing as that rule names it: the file
      with its path and state, then the commands `phase-handoff.md` §4.4 gives its row — row F's in
      the form its HEAD test selects, a `<new-branch>` among them named as row F names it, under
      `prd/`; rows D and E's with the branch and pull request found as `phase-handoff.md` §3.5 finds
      them — each on a line of its own with no `#` comment and `$SPECS_PATH` substituted, then, in
      prose, the pull request to open and merge, or the open one to merge. The offering command says
      in its own words why `/product-workflows:create-prd` is left out beside them.
    - **A draft** — a file the last case would land that is a draft by `epic-picker.md`'s *Finished, or a
      draft* test — is not to be landed: print no landing for it, drop `/product-workflows:create-ard` and
      `/product-workflows:specify` as on any `prd.md` not landed, and name
      `/product-workflows:create-prd <SLICE-KEY>` in prose, whose first question starts it again.
    - **`<default-ref>` does not exist** (`phase-handoff.md` §3.3's row G) → §4.4's *The first missing
      document* reads nothing: none of the three is named, and in their place the offering run says
      that the specs repository's default branch could not be read and names row G's commands, as
      that rule says.

  **Where each condition is enforced is why the offer carries it, and it matters:** the level test,
  the slice's ledger tests and *The landed condition* are each met in the offered commands' own runs
  before they author — the first two in all three's Phase 0s, the last by `/create-ard`'s and
  `/specify`'s *Gate the PRD* and by `/create-prd`'s existing-PRD question (its Phase 1 step 2, on a
  file its Phase 0 step 6 counts as found) — so offering any of them wrongly hands over a run
  that stops, or, for `/create-prd`, one that asks to refresh a PRD the offer has just said to land,
  or one the slice already holds on the default branch;
  the advance/re-entry split is enforced **nowhere downstream** — `/create-ard` on the BRD route and
  `/specify` on the BRD route treat an `open` or `reopened` record as an open question to record rather
  than as a stop — so the station that offers them must make it: `/product-workflows:brd-reconcile` for a slice the customer reviewed, and `/product-workflows:brd-interview`, whose `nothing-to-review` state keeps a reopened record's list apart from the one that offers the three, for a slice that needs no review. **All
  three carry `<merge-clause>`**: on the BRD route each runs `require-on-main` against the slice's
  `decisions.md` (`phase-handoff.md` §3.4), which this run's second handoff — the reconciliation
  record's — lands, so each stops while that pull request is open and the clause resolves from that
  handoff's line (the multi-handoff rule, *Where a run emitted more than one*).
<!-- /part -->

<!-- part: proposals -->
**PM — effort proposals (optional, and they gate nothing on the build ladder)**

- `/product-workflows:prd-proposal <PRD-KEY>` — **depth** → `/product-workflows:brd-proposal <BRD-KEY>`
  (PM), where the folder has a parent BRD, **carrying `<merge-clause>`**: that command runs
  `require-on-main` against the very `proposal.md` this run wrote. **Breadth** →
  `/product-workflows:prd-proposal <SIBLING-SLICE-KEY>` (PM), for the next sibling holding no current
  proposal — never one whose proposal only waits to be merged, which the run names with its
  branch instead. And, below tier 4, **the command that would raise the tier** —
  `/product-workflows:prd-ground <KEY>` or `/product-workflows:brd-interview <KEY>` at tier 1 on a slice,
  `/product-workflows:create-ard <KEY>` at tier 2, `/product-workflows:specify <KEY>` at tier 3 — named
  together with the plain statement that re-running the proposal afterwards narrows the range. None of
  them carries a clause: none gates on what a proposal run writes. On a
  BRD-route slice — the folder carrying a `brd-link.md` — the one named is named as it stands, since
  `/product-workflows:prd-proposal` names it on the tier it graded and reads no slice's ledger for it, and
  is followed, once, at tiers 2 and 3, by `On a BRD-route slice that run applies the slice's ledger tests and stops where they fail, naming the run its stop names — '/product-workflows:brd-split' in the form that applies, or '/product-workflows:prd-ground' — or no command (workflows-core:phase-handoff §4.4, The first missing document).`
  — which that command prints citing `coverage-ledger-format.md` §5 in its own text, once and in
  this sentence's place.
- `/product-workflows:brd-proposal <BRD-KEY>` — **no forward advance.** The umbrella is the end of this
  branch, not a phase in the build ladder. It offers re-runs: `/product-workflows:prd-proposal
  <SLICE-KEY>` for each slice its readiness walk found stale or unreadable, or left out though it holds a merged `prd.md`,
  never one whose proposal only waits to be merged, and itself once those land.
- **Neither is a prerequisite for the build ladder.** `/product-workflows:create-ard`,
  `/product-workflows:specify`, `/product-workflows:epics`, `/dev-workflows:design`,
  `/dev-workflows:implement` and `/dev-workflows:ready` each resolve the same folder and neither know
  nor care whether it holds a proposal — none reads `proposal.md`, requires one, or behaves
  differently because one exists, and no readiness tier withholds permission to begin work
  (`product-workflows:proposal-format` §1). The pair's own internal read above is real and stays
  inside the pair: `/product-workflows:brd-proposal`'s `require-on-main` against a slice's
  `proposal.md` never reaches into the pipeline above it. These two are offered *from* the pipeline
  and never gate *into* it.
<!-- /part -->

<!-- part: pa -->
**PA — architecture (optional)**

- `/product-workflows:create-ard <PRD>` (PRD-level) → PE → `/product-workflows:epics <PRD>` (recommended) or `/product-workflows:specify <PRD>` — the two swap where the ARD's `components:` holds two or more `kind: code` entries and the PRD has no Epics (`${CLAUDE_PLUGIN_ROOT}/references/components.md` §3), the PRD-level spec being what `/epics` splits. *(No `/dev-workflows:design` — no Epics yet.)* Where the PRD has Epics already, `/product-workflows:specify <PRD>`, and one `/product-workflows:epics <EPIC> [<EPIC> …]` with every Epic that cites a decision the run superseded or withdrew.
- `/product-workflows:create-ard <EPIC>` (Epic-level) → `/product-workflows:specify <EPIC>` (recommended) or Dev →
  `/dev-workflows:design <EPIC>` — the second only where the Epic's `specification.md` is on the default branch, since
  `/dev-workflows:design` stops without one: its Phase 0 step 3's gate stops with `DESIGN_NO_SPEC` neither the default branch nor a branch this plugin hands off carries
  the Epic's `specification.md` (none written, or written and never handed off), and with `require-on-main`'s stop naming
  the branch or pull request where a plugin branch carries it.
<!-- /part -->

<!-- part: pe -->
**PE — breakdown & specification**

- `/product-workflows:specify <PRD>` (PRD-level spec) → `/product-workflows:epics <PRD>`, or, where the PRD folder holds Epics, one `/product-workflows:epics <EPIC> [<EPIC> …]` with them all, which folds the spec into each; or Dev → `/dev-workflows:design <PRD>` to design
  the spec whole rather than through Epics — on a multi-component PRD only as `/dev-workflows:design`'s override where the
  PRD folder holds no Epic folder, and, where it holds Epics, as designing those Epics — only where an
  Epic's `specification.md` is on the default branch, since `/dev-workflows:design` stops without
  one: on the PRD's address, its Phase 0 step 4 stops with the excluded-count report, naming, for
  each Epic whose `specification.md` is not on the default branch, what that Epic needs first, as
  that step words it; on an Epic's own address, step 3's
  gate stops with `DESIGN_NO_SPEC` neither the default branch nor a branch this plugin hands off carries the Epic's `specification.md` (none written,
  or written and never handed off), and with `require-on-main`'s stop naming the branch or pull
  request where a plugin branch carries it.
- `/product-workflows:epics <PRD>` → `/product-workflows:specify <EPIC>` (per Epic, save one whose `epic.md`
  says `code: none`, which needs no specification, design or build and gets no command), or, for an Epic whose
  `specification.md` the default branch holds, as after a refine, `/product-workflows:update-spec <EPIC>`
  (*A specification that is there is revised*, in the offer contract); optional PA → `/product-workflows:create-ard <EPIC>`.
  Both stop on the PRD folder until its `prd.md` is on the default branch, wherever the specs tree
  is a git repository, and `/product-workflows:epics` now stops on that file first (its Phase 0,
  *Gate the PRD*), so on such a tree a run that reaches these offers has found that file on the
  default branch already, and they name no landing of it — save where that gate returned
  `pass_amending`: the copy the run read is then its own `epics/` branch's, which carries a change
  to `prd.md` the default branch lacks; until that change is merged, neither command reads it —
  from that branch each stops on the difference or offers to switch to the default branch, whose
  copy lacks the change — and the offers name that change's merge first
  (`/product-workflows:epics` Phase 9). On a BRD-route slice — the PRD folder carrying a
  `brd-link.md` — both are named as they stand, since `/product-workflows:epics` names them on no test
  of the slice's ledger and reads none for them, and are followed, once, by `On a BRD-route slice that run applies the slice's ledger tests and stops where they fail, naming the run its stop names — '/product-workflows:brd-split' in the form that applies, or '/product-workflows:prd-ground' — or no command (workflows-core:phase-handoff §4.4, The first missing document).`
  — which that command prints citing `coverage-ledger-format.md` §5 in its own text, once and in
  this sentence's place.
- `/product-workflows:update-spec <KEY>` (a merged specification revised in place) → for each design it
  names — one citing an ID that changed, or one built on the specification it replaced — Dev →
  `/dev-workflows:design <ITS-KEY>` `<merge-clause>` to revise it; for each Epic's `specification.md` it names,
  `/product-workflows:update-spec <EPIC>` `<merge-clause>`;
  for the Epics whose `## Covers` it names, one `/product-workflows:epics <EPIC> [<EPIC> …]` with them all, to refine them, and,
  where the PRD has Epics and the revision added an item that replaces none, or `_coverage.md` was
  named for an ID no Epic covers, `/product-workflows:epics <PRD>` to draft for what none covers;
  where it names nothing, the next step `/product-workflows:specify` gives a specification at
  the same altitude. Where the PRD folder holds no `prd.md`, or its Phase 0 went on past a PRD
  `/product-workflows:specify` stops on, its Phase 8 says what it names first and names no run that
  would stop on that PRD. On a BRD-route slice — the PRD folder carrying a `brd-link.md` — each
  `/product-workflows:create-prd` and `/product-workflows:specify` run its Phase 8 names is named as
  it stands, since `/product-workflows:update-spec` takes no ledger test and reads no slice's ledger,
  and they are followed, once, by `On a BRD-route slice that run applies the slice's ledger tests and stops where they fail, naming the run its stop names — '/product-workflows:brd-split' in the form that applies, or '/product-workflows:prd-ground' — or no command (workflows-core:phase-handoff §4.4, The first missing document).`
  — which that command prints citing `coverage-ledger-format.md` §5 in its own text, once and in
  this sentence's place.
<!-- /part -->

<!-- part: epics-precondition -->
**Every `/product-workflows:epics` option the routing graph names is conditional on the folder it names
holding an authored `prd.md`** (`kind: prd`): `/epics` accepts a PRD folder or an `EPIC-` folder
under one and refuses everything else (`/product-workflows:epics` Phase 0 step 1b). `/epics` also
stops while that `prd.md` is on no branch this plugin hands off or only on an unmerged branch, and after a revision it stops
on the difference, or asks before it reads the default branch's earlier copy, without the revision, until that
revision is merged (its Phase 0, *Gate the PRD*), so an offer of it by a run that has just written
or edited the PRD carries `<merge-clause>`. Where the
caller's PRD folder — the resolved folder itself on a PRD-level run, its parent on an Epic-level
one — holds no `prd.md`, which the BRD route reaches legitimately since `/product-workflows:create-prd`
is not a prerequisite for `/product-workflows:create-ard` there, the offer is
`/product-workflows:create-prd <PRD>` instead, `<PRD>` being that tested folder's own key and
never an Epic's — save where that folder holds the PRD under its pre-rename file name (the test
`${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's `prd.md` rung makes), on which
`/product-workflows:create-prd` would write a second PRD: there the offer names the rename, never
`/product-workflows:create-prd`, as §4.4's *The first missing document* names it, through
`/product-workflows:specify <PRD>`, whose own stop prints the rename's commands, saying that run
stops — **and only where `/product-workflows:create-prd` can itself run**: it refuses more than one shape —
three on the BRD route, and an `EPIC-` folder on either, which is why the key is the PRD folder's
— so on a BRD-route slice the slice's ledger tests are read first, and each offering command
names what `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's *The first missing document*
names for them at its `prd.md` rung, which restates them for a plugin that cannot read their
authority, `product-workflows:coverage-ledger-format` §5.2 — a naming, as that rung is, never a stop
that applies them, which is `/product-workflows:create-prd`'s own, taken in its Phase 0; where the
slice's `brd-link.md` names no `parent:`, which that rung reads first, no option at all, the offer
printing in its place the rung's no-`parent:` line; and where they fail the offer resolves to what the
failing outcome names: `/product-workflows:brd-split` against one of two keys; no option at all
where none applies — the gate set non-empty and no row `covered-here`, the offer saying where the
requirements went, or the gate set empty and the parent's ledger unreadable, that ledger reported by
path; and, where the slice's `coverage-ledger.md` is missing or unreadable while `claims:` names
rows, no option either, the file reported by path and `/product-workflows:prd-ground <PRD>` named
beside the dropped option, in prose, never as an option or `(Recommended)`, as the run whose stop
tells an interrupted carve from a lost file and names the repair, saying it stops there by design.
Where the slice's folder holds its `brd-link.md` or its `coverage-ledger.md` and the default branch
does not — that rung's *not landed* state, which reads no test — there is no option either: the offer
names in its place each such file by path, its state and its landing, as that rung words them; and
where a failing outcome is read past a working copy of either that differs from the default branch's,
the offer prints, after what that outcome names, that rung's landing line and its landing.
Where the caller's PRD folder holds a `prd.md` asserting no `kind: prd`
— which `/epics` reads as no PRD and `/product-workflows:create-prd` counts as found, offering
`/product-workflows:update-prd` or an overwrite — the offer names neither: in their place it says
that the file asserts no `kind: prd`, and that adding the `kind: prd` and `key: <PRD>` its format
carries (`workflows-core:addressing` §5) is what lets
`/product-workflows:epics <PRD>` read it, once that edit is merged to the default branch or, on a
specs tree that is no git repository, once it is made — where the offer is an option of a
question, the option left out and that said in the question's own text. An offer whose run stops the moment it starts is the same defect the
`<merge-clause>` rules exist to prevent, one command further on: a next step the operator
cannot take from the state the report describes.
<!-- /part -->

<!-- part: pe -->
- `/product-workflows:specify <EPIC>` (Epic-level spec) → Dev → `/dev-workflows:design <EPIC>`.
<!-- /part -->

<!-- part: dev -->
**Dev — build, verify & deliver**

**The `/dev-workflows:implement` precondition.** `/dev-workflows:implement <KEY>` stops on arrival where the unit it builds — the Epic's folder on an Epic's address, the PRD folder on a PRD's address with no Epic folder under it, and, on a PRD's address with Epic folders, the unit its picker settles, which leaves out every Epic lacking either file and stops where nothing is left — lacks its `specification.md` or its `design.md` on the default branch (`/dev-workflows:implement` Phase 0, *Gate the unit's specification and design*; `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §3.4). So every offer of it in this lane is conditional. Where the offering run has just written or annotated a file of the unit's pair, the offer carries `<merge-clause>` for it, as every offer of a command whose gate its run feeds does (*A next-step offer that names a downstream command must also name the merge*). Every other file of the pair must already be on the default branch for the offer to name the command — `git -C "$SPECS_PATH" ls-tree --name-only "<default-ref>" -- './<path>' 2>/dev/null` printing it, or, on a specs tree that is no git repository, the file in the unit's folder (where that read exits other than 0, git could not tell: the offer names the command, which tests the file itself, and says so) — and where one is not, the offer names in its place what the unit's first missing document needs (`${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4, *The first missing document*), as that run's own stop would. On a PRD's address with Epic folders the offer names the command where at least one unit that run would offer — an Epic, or, on a PRD that is not multi-component, the PRD folder's own broad slice — holds both and holds no implementation record, since that run asks before it implements a unit already built (`/dev-workflows:implement` Phase 0); otherwise it names in its place what each Epic lacking either file needs first, and the broad slice's where the PRD folder's `specification.md` is written, as `/dev-workflows:implement <PRD>`'s left-out lines name them, and nothing where none lacks one. An offer to fix a unit's built work — `/dev-workflows:conformance`'s on a discrepancy or `/security-workflows:scan`'s on a finding — names `/dev-workflows:fix`, which needs neither document of the unit, so none of this reaches it; a fix that lands on a unit holding no `implementation.md` block (`${CLAUDE_PLUGIN_ROOT}/references/implementation-format.md` §1), which only a `/dev-workflows:conformance` PRD run meets and which `/dev-workflows:fix` refuses, is offered as `/dev-workflows:implement <KEY>`, on this paragraph's terms (`/dev-workflows:conformance` Phase 5, *A fix-code line's command*). A direct `/dev-workflows:implement`, which resolves no unit, has no such condition.

**A reported code defect's fix is routed, never applied in the session.** Where `/dev-workflows:conformance` reports a discrepancy, or `/security-workflows:scan` a finding, that the person has settled or confirmed as a defect in the code — at the run's own question, or in conversation after its report — a delivered unit's fix is made by `/dev-workflows:fix`, and the fix of a unit holding no `implementation.md` block by `/dev-workflows:implement`, which builds it (*The `/dev-workflows:implement` precondition*, above), as the run's *Next step* names it: `<KEY>` from the repository `<slug>` its follow-up names, or, after a `/security-workflows:scan` run on a path, which has no key, a direct run with the prompt lines that step gives. `/dev-workflows:fix` captures a test baseline, writes the fix and its regression test, reviews it and runs the suite again, and on a key run records the fix in the unit's `implementation.md`; where it finds a fix is not small or cannot make it, it hands the fix over to `/dev-workflows:implement` and prints the command to run, so the report never names `/dev-workflows:implement` for a delivered unit's code fix itself. Neither the run nor the session after it edits the code to fix one, and neither offers to; this binds after the report as well as during the run. Where the person asks for the fix at once, the run, or the session after it, names that command to type as the *Next step* names it — on a key run with its key and its repository, a delivered unit's `/dev-workflows:fix` needing neither document of the unit, so *The `/dev-workflows:implement` precondition* above does not reach it — and does not make the edit itself. A routed fix is guidance like every other offer here (rule 1): the session never runs the command for the person.

- `/dev-workflows:design <EPIC>` → optionally `/dev-workflows:ready <EPIC>` (verify readiness) →
  `/dev-workflows:implement <EPIC>` — each `<PRD>` in place of `<EPIC>` after a broad PRD-level
  design, whose Epic is null: the next address is the folder the design was written into.
- `/dev-workflows:ready <ADDRESS>` → **SUPPORTED** → `/dev-workflows:implement <ADDRESS>` (the same address) where the unit's `specification.md` and `design.md` are on the default branch, or, on a specs tree that is no git repository, in the unit's folder — a condition `/dev-workflows:ready`'s Phase 1 has already read for each unit it located — and otherwise, in its place, what the unit's first missing document needs (*`/dev-workflows:implement` precondition*) — SUPPORTED judges the phase the artifacts reach, not that the pair is there; **PARTIAL / NOT-SUPPORTED**
  → resolve the named gaps, then re-run `/dev-workflows:ready`. Whatever the verdict, a PRD at
  *Implementation* or later whose delivery is not verified → PE → `/dev-workflows:conformance <PRD>` (PE, every
  Epic merged), whose settled record verifies it — lifting a PRD at *Implementation* to the optional *Delivery verified* rung. *(Read-only verifier;
  not itself a linear pipeline node — an optional gate before build.)*
- `/dev-workflows:implement <EPIC>` → first, where it answered a follow-up task its Phase 1 printed, each such task its file still holds open, to tick once its change merges; where it chose a departure from an `[AD#N]` Rule that no document of the unit records, the line it prints, put into the unit's `design.md` by hand, or `/dev-workflows:design <EPIC>`, which records it, either merged before the runs that follow, and neither a condition of them; and, where it recorded a change another code repository needs, the run from that repository, addressed to the unit the run implemented (the Epic itself, where it was one); then, before its pull request merges, `/dev-workflows:conformance <EPIC>` and then `/security-workflows:scan <EPIC>` (Dev), from the repository that run branched — the fixes from either go to `/dev-workflows:fix <EPIC>`, which continues on the Epic's branch (`workflows-core:implementation-format` §5); then the remaining Epics (breadth), each named and placed with this Epic's pull request in the ARD's landing order (*The remaining Epics are named*); once ALL Epics implemented and merged →
  PE → `/dev-workflows:conformance <PRD>` → `/docs-workflows:document <PRD>` → `/docs-workflows:release-notes <PRD>`. *(Direct mode → no forward offer.)*
- `/dev-workflows:conformance <EPIC>` (Dev, before its pull request merges) → a `fix-code` decision, or a fix asked for again → first, where the question or its row named what asks for the code as it is, the run that changes that document, then `/dev-workflows:fix <EPIC>`, which continues on the Epic's branch while its pull request is open and needs neither document of the Epic, then `/dev-workflows:conformance <EPIC>` again; an `amend-document` decision → beside what else the run routes, `/dev-workflows:design <KEY>` for quoted work whose Epic still has its folder, and, for a requirement of an Epic that was taken over, quoted work whose Epic's folder is gone among them, the run `/dev-workflows:conformance` Phase 5 names, with what to tell it; every other, a `[DT#N]` aside (the threats' line below), is a proposal the PE's run takes up; no `fix-code` decision and no fix asked for again → where the run traced the Epic's branch before the merge (its `after_merge` false), `/security-workflows:scan <EPIC>` (Dev — a key run is the `dev` role's scan) from each repository whose branch the run traced before the merge, then the pull request's review and merge and the remaining Epics, ordered together by the ARD's landing order (*The remaining Epics are named*); then the PE's `/dev-workflows:conformance <PRD>` — the whole route after an Epic run that traced no branch before the merge, its pull request having merged.
  `/dev-workflows:conformance <PRD>` (PE, every Epic merged) → a `fix-code` decision, or a fix asked for again → first, where the question or its row named what asks for the code as it is, the run that changes that document, then `/dev-workflows:fix <EPIC>` (`<PRD>` where the PRD has no Epics), which needs neither document of the unit — `/dev-workflows:implement <EPIC>` for an Epic holding no `implementation.md` block, on *The `/dev-workflows:implement` precondition*'s terms; an `amend-document` decision → the command its note names, on the key of the document that holds it and with `<merge-clause>`, since a checkout that lacks the note leaves it out, `/product-workflows:epics <EPIC>` for an `epic.md`, since a run on the PRD changes no Epic that exists — `/product-workflows:update-spec <KEY>` only where `<KEY>`'s `specification.md` is on the default branch (on a specs tree that is no git repository, none: the note's change is made by hand there) and, on a `PRD-` slice or an Epic under one, the slice's `brd-link.md` names a `parent:` — where it names none, the no-`parent:` line of `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's *The first missing document* in its place, since that run stops there — and `/product-workflows:create-ard` or `/product-workflows:epics` only where the PRD folder's `prd.md` is (on a specs tree that is no git repository, in its folder), and otherwise, in its place, what that document needs (`${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4, *The first missing document*), save `/product-workflows:create-ard` on a BRD-route slice, whatever its `prd.md`'s state, for which that rule's `prd.md` rung reads the slice's ledger tests first — `/product-workflows:create-ard` where the slice's `brd-link.md` names a `parent:`, they pass and its `prd.md` needs no landing, one that is nowhere being no gap there, and otherwise, in its place, what the rung names — and `/product-workflows:epics` where the folder holds no `prd.md`, or one asserting no `kind: prd`, for which the *`/epics` precondition* names what stands in its place; or `/dev-workflows:design <KEY>` for a `[DT#N]` or for quoted work whose Epic still has its folder, neither of which takes a note; or, for a requirement of an Epic that was taken over, quoted work whose Epic's folder is gone among them, the run `/dev-workflows:conformance` Phase 5 names, with what to tell it; once settled → `/docs-workflows:document <PRD>`.
  Either run, each threat, stand-alone design entry or stand-alone ARD Rule its `### Threats` lists → Dev → `/dev-workflows:design <KEY>` for `unanswered — no design answers it`, a `[DT#N]` decided *Amend the document*, a stand-alone entry that is `unreadable`, a stand-alone entry that is `unanswered — returned to the architect` and stands alone because `it answers no live threat with a deferred part` or because `its threat is in no model a refine reads beside this design`, and a threat that is `unanswered — returned to the architect`, on each design that returned it, after the PA's route below where that route is offered: a refine puts that threat to the architect on each run until the Dev answers it again there, or, once the architect has answered it, on the first run after that design changes on the default branch; PA → `/product-workflows:create-ard <KEY>` for `stale`, `review due` — a threat whose reason names `the accepted part review due` among them, whatever its state — and a threat that is `unreadable`, and for `unanswered — returned to the architect`, save those two stand-alone entries, `unanswered — no design takes it` and `open` on a decision the team will not build, which an entry of the run's record on a decision its pairs name nominates (`${CLAUDE_PLUGIN_ROOT}/references/threat-intake.md` §4) — each, on a BRD-route slice or an Epic under one, on the terms the `amend-document` decision's `/product-workflows:create-ard` takes there above, since the run printing these lines names what `${CLAUDE_PLUGIN_ROOT}/references/phase-handoff.md` §4.4's *The first missing document* names in place of each of its offers of that run: `/product-workflows:create-ard` where that rule's `prd.md` rung finds the slice's `brd-link.md` naming a `parent:`, its ledger tests passing and its `prd.md` needing no landing, and otherwise, in its place, what the rung names; a threat's own line that is `unanswered — returned to the architect`, `unanswered — no design takes it` or `open` on a decision the team will not build, and that the architect has answered already — `${CLAUDE_PLUGIN_ROOT}/references/threat-model-format.md` §11's test, applied to the sources the run holds for that line, where the format the run loaded holds that section's heading — takes no PA route for its being sent back: its route reads `answered by the architect <date> — /product-workflows:create-ard puts it again once what sent it back changes`, and every other route the line takes stays — a returned threat's `/dev-workflows:design` on each design that returned it, an `open` line's route for whatever else holds it, and the PA's for an accepted part `review due` — so such a line that is `unanswered — no design takes it`, or `open` on such a decision and on nothing else, its accepted part, where it has one, not `review due`, names no command to run; since that test asks only that every source a run sees be named, an Epic run, which sees fewer sources than a PRD-level refine, offers the PA route wherever it sees a source the architect's answer does not name; the scan after an Epic run with no `fix-code` decision stays.
- `/security-workflows:scan <EPIC>` (Dev, before its pull request merges) → a `fix` decision, or a finding still reported after its fix was queued → first, where the question or its row named what asks for the code as it is, the run that changes that document, then `/dev-workflows:fix <EPIC>` (continues on the Epic's branch until that branch merges; needs neither document of the Epic), then the pull request's review and merge — where the scan ran under `after_merge`, whose pull request has merged already, the review and merge of the pull request that run opens; after the merge, `/security-workflows:scan <repo-path> --verify-fixes` (Security Engineer; register `security/<repo-slug>/`); none → the pull request's review and merge — none under `after_merge` — and the remaining Epics, ordered together by the ARD's landing order (*The remaining Epics are named*), then the PE's `/dev-workflows:conformance <PRD>`. Either way, `/security-workflows:scan <EPIC>` (Dev) from each other repository the Epic's `implementation.md` names, since a change scan reads the repository it is run from; and, where accepted risks are past their review-by date or decisions await security review, `/security-workflows:scan <repo-path> --triage` (Security Engineer; register `security/<repo-slug>/`).
- `/docs-workflows:document <PRD>` (PRD-level, after all Epics) → `/docs-workflows:release-notes <PRD>`. *(Doc-edit mode → no
  forward offer.)*
- `/docs-workflows:release-notes <PRD>` (PRD-level) → leaf/closure: release note drafted; continue any pending
  PA/PE phase, else the PRD is fully processed.
<!-- /part -->

<!-- part: after-merge -->
## After the merge

How `/workflows-core:after-merge` finds the next step where its script leaves that open. The script has done the rest: every command of the family leaves a resume pointer, so its report ends with the step itself wherever a unit's folder holds an open one or a pull request still has to merge. What is left comes as `next_step`, whose values are data. Print each command fully qualified, with one address and its role, for the user to type. None carries a `<merge-clause>`: what it waited for has merged.

**1. A unit's step.** `units` holds the units whose pull requests merged, the newest first, and after them those with a step that comes before the merge of their code. A `step` that is not null is the unit's step, printed unchanged. It is null only where the unit's `folder` holds no open pointer. `command` is then the one that recorded the unit's newest merged pull request, `role` who runs it, and `lane` the part that holds its routing: load it, `Skill(skill: "workflows-core:reference", args: "next-phase-offer <lane>")`, and take that command's line as it stands once the work has merged, `/dev-workflows:implement`'s for `/dev-workflows:fix`. What the line has you read stands in the specs repository `specs`, at `default_ref`.

- `ran` holds the commands recorded on the unit since `command`: leave them out.
- `code_merged` says whether the unit's newest code pull request in each repository has merged; it is null where this run holds none. Where it is true, leave the unit's conformance check and scan out: the report lists those that did not run. Where it is null and the line names either, write `before its code pull request merges: ` in front of that one.
- Where the line turns on an outcome nothing here gives, a verdict or a decision, print each branch with its condition, as in `where the verdict was SUPPORTED: …`.
- An Epic that has an implementation record gets no command of its own. It goes into the condition of the PRD's step: `once PRD-12-1 and PRD-12-2 have merged too: /dev-workflows:conformance PRD-12 (PE)`.

The step is the first command left that stands under no condition, or else the first left; one the line calls optional, only where nothing else is.

**2. Work with no key.** `keyless` holds each recorded command once, the newest first. What follows it, where an entry above it has not run it since:

| Recorded command | What follows, in this order |
|---|---|
| `/product-workflows:init-architecture` | `where it is not set yet:` `set ARCHITECTURE_REPO_PATH='<repo_path>' in your shell profile`; `where the specs repository holds an ARD:` `/product-workflows:harvest-decisions` there, then `/product-workflows:promote-decisions` and `/product-workflows:apply-decisions` in `<repo_path>` |
| `/product-workflows:harvest-decisions` | `where there is an architecture repository, in it:` `/product-workflows:promote-decisions`, then `/product-workflows:apply-decisions` |
| `/product-workflows:promote-decisions` | `/product-workflows:promote-decisions --outcomes`, which records what became of the ADRs, then `/product-workflows:apply-decisions`. Where `adr_here` is false: `/product-workflows:apply-decisions`, then `where an ADR pull request has been decided since that run:` `/product-workflows:promote-decisions --outcomes` |
| `/product-workflows:apply-decisions` | `where it settled an ARD's review:` `/product-workflows:create-ard` for that ARD; `where it asked for an ADR:` `/product-workflows:promote-decisions`; `where it left rows out:` `/product-workflows:apply-decisions` again |
| `/docs-workflows:docs-init` | `/docs-workflows:docs-serve <repo_path>`, to look at the portal; `where no brand was applied:` `/docs-workflows:docs-brand <repo_path>`; then `/docs-workflows:docs-audit <repo_path>`, to find out what it is still missing |
| `/docs-workflows:docs-brand` | `/docs-workflows:docs-serve <repo_path>`, to look at the branded site |
| `/docs-workflows:docs-capture` | `where the unit was captured:` `/docs-workflows:docs-write <unit-id>`, which drafts its page; `where it was discarded:` `/docs-workflows:docs-capture <unit-id>` |
| `/docs-workflows:docs-write` | `/docs-workflows:docs-verify <unit-id>` for each page drafted, then `/docs-workflows:docs-write --next` |
| `/docs-workflows:docs-verify` | `where the unit was verified:` `/docs-workflows:docs-verify --next`; `otherwise:` what that run's report says to change first |

Nothing follows any other. No record holds a unit's id, so print `<unit-id>` as it stands.

**3. What has to merge first.** `first` gives, by key or by command, what is still to merge; each `step` you were given holds it already. Before any other command on such a key, or such a command, write `<its words>, then `; after one on a key that extends it, ` — <its words> first where it needs what that carries`.

**4. The lines.** `Next: ` and the step of the first unit that has one, a `step` that opens `nothing follows`, `cannot be told` or `the resume pointer` being none, with the other commands its line leaves under it, one a line; then `<KEY>: <its step>` for each other unit, save one whose step is the same; then `after <recorded command>: <what follows>` for each entry of `keyless`. Without a unit, the first entry's first step is `Next:`. Where none leads, `Next:` is the first unit's `step`, or, without a unit, `nothing follows in the pipeline`.

**`Context:` comes last**, by `session-hygiene` §2: compare the first unit's `role`, or else the first entry's, with the role of each command after `Next:` and of each check the report lists, never of one a pointer's line names. `staying <role> → /compact` for the same; for others, all of them in one, `handing to the PM or the Dev → /clear`; joined by `; ` where both occur. No `/rename` line.
<!-- /part -->

<!-- part: not-pipeline -->
## Not pipeline nodes

`/dev-workflows:vuln`, `/dev-workflows:upgrade`, `/workflows-core:feedback`, `/workflows-core:prompt*`, `/docs-workflows:docs-profile`, `/workflows-core:statusline`, `/workflows-core:frames`, `/workflows-core:after-merge`, `/workflows-core:epic-report`, `/workflows-core:answer-recommended`, and the reviewer
commands are NOT part of the linear PRD→docs pipeline and carry no next-phase offer of their own — `/workflows-core:after-merge` prints the one
that follows the work it found merged, by *After the merge*, and `/workflows-core:epic-report` names the next step of each Epic, which its script finds. `/workflows-core:frames`
repairs a folder's frame-set indexes and advances no phase; it makes the `phase-handoff.md` §4.3 handoff offer its
deliverables require and no next-phase offer at all, so no `<merge-clause>` arises — nothing runs
`require-on-main` on a frame-set index.

**`/docs-workflows:docs-init`, `/docs-workflows:docs-brand`, `/docs-workflows:docs-serve`, `/docs-workflows:docs-audit`, `/docs-workflows:docs-write`, `/docs-workflows:docs-verify`, `/docs-workflows:docs-capture` and `/docs-workflows:docs-drift` are not pipeline nodes either, but each does print a `### Next step`** — in `next-phase-offer`'s universal-minimum prose form, guidance only and never auto-invoked, because such a run leaves the operator with an obvious next action (push the drafted docs-repo pull request; serve the site; write its pages; read the backlog, correct what is wrong in it and commit it; push the branch and open the pull request from the printed draft, after a draft, a verification or a capture alike; look at the pages a change touched) even though it advances no PRD phase. None of the eight carries a `<merge-clause>`: the pull requests `/docs-init` and a standalone `/docs-brand` draft target the docs repository, not `$SPECS_PATH`, `/docs-audit` leaves one tracked file in that repository and drafts no pull request at all, the pull requests `/docs-write`, `/docs-verify` and `/docs-capture` print a draft for target a docs-repository branch, `/docs-drift` writes no deliverable at all, and none of the eight runs `handoff-to-main` or feeds any command's `require-on-main` gate. Each states that omission in its own body; `scripts/check-docs.sh` check 11 does not see it, since no `/docs-*` glob is in its scope.
<!-- /part -->

<!-- part: contract -->
## Session hygiene co-fires here

The `### Next step` this contract produces is immediately followed by a
`### Context hygiene` block (`${CLAUDE_PLUGIN_ROOT}/references/session-hygiene.md` §2): the compact-vs-clear
choice reads the SAME role labels computed here (same role → `/compact`; role handoff →
`/clear`). This reference owns the role graph; `session-hygiene.md` only reads it.
<!-- /part -->
