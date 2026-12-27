# A PRD run sees that a new file broke a requirement on a whole surface

**Why.** On a PRD, `/conformance` traces a requirement that an Epic's record lists as satisfied again only where a file at its evidence has changed. One that speaks of a whole surface (*every list shows …*) can be broken by another Epic's new file, which is no evidence of the older record. Nothing named it, and the PRD's record called it satisfied.

**What stood in the way.** Most criteria speak of a whole surface, and by the time of a PRD run the other Epics' files have nearly always changed. The condition a second run on one Epic has, to trace such a requirement again as soon as any file has changed, would trace about three in four of all criteria on every PRD run.

## Approaches

1. **Trace each such requirement again.** Safe and plain. Refused for its price.
2. **Go by the names of the changed files**, by a script. A name says little: a route can be registered in a file with a plain name. It would pass over what it cannot see, without a word.
3. **An agent looks through them, and only what is doubtful goes further.** Chosen, by the maintainer's wish for long lists. It is asked a smaller question than the tracer, *could one of these files belong to that surface*, and one reading of the changed files serves many requirements.

## Decisions

1. The read stands in Phase 1, after the paragraph on a re-run and before the scale is printed, so that the scale counts what it sends on.
2. A list of changed files goes from the commit the Epic's record names to the one this run traces, one for each repository and commit. That holds all the Epic's run did not see, on a later PRD run too, so a file that broke a requirement never leaves its list.
3. It fails towards a trace. Only `untouched`, alone on its line, leaves a requirement passed over; a script holds each answer to what was asked, since an eye that compares 150 lines misses one.
4. The reader never says whether a requirement is met. The tracer is handed the file and judges, and no word of the reader's is shown or written.
5. A requirement sent on is traced in every repository it is routed to, not only where the file was found: one repository's verdict alone would read a requirement another one carries as missing.
6. A requirement the PRD's own record holds an open point on is traced without asking. The Epic's older record still calls it satisfied, and an `untouched` would hide the point. So is one an Epic's record holds as an entry, resolved or not, and the entry's flag goes by that trace: its evidence is the one place that fell short, and says nothing of a list added since.
7. The model's tier is settled in Phase 1.5. Where there is something to read, that phase's classification is made ahead, at the read, since all it goes by is known there.
8. A saved answer is reused by its inputs alone, which each session writes anew: the read stands before the inventory, so nothing says yet that an earlier session's list of requirements still holds.
9. No second reader and no second question. What the first leaves open, the trace settles.
10. What the PRD's own record passes over is spared the read only where that record holds a `Whole surfaces:` line. An older release wrote a record without looking, and its *satisfied* would stand for good.
11. Between repositories, a `partial` outweighs a `satisfied` on a whole surface, on every run: one repository's lists do not make up for another's. It errs towards asking, and Phase 3 reads each `partial` before anyone is asked. A repository that holds none of the surface answers `missing`, which gives way.

**Known limits.** A file the reader wrongly takes for one that touches nothing leaves its requirement passed over. The run says that new code elsewhere can still break one, and words that ask for everything to be checked again set the read aside with the skip. Threat mitigations are traced on every run and never read this way. An Epic's requirement is routed to that Epic's repositories alone, so a page another Epic added in a repository of its own is held against it by no run; the routing is left as it is.

## Done when

- `trace-check.py --selftest` holds each shape of an answer, and every one but a clean `untouched` comes out as traced again.
- The scale, the report's *Scope* and the record's header carry one line with the same count.
- A run on one Epic, and a second run on the PRD's own requirements, read as before, but for decision 11.
- A live PRD run traces again what a new file broke: `SURFACE-TOUCHED` in `to-test-on-real-project.md`. Not run yet.
