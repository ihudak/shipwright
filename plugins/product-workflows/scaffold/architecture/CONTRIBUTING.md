# Contributing

## Review

Every change goes through a pull request. **Approves decisions: {{APPROVER}}.** An ADR becomes `accepted`, and a standard `active`, only once they agree.

## Rules for a change

- Add, rename or change the status of an artifact, its `index.yaml` entry and, for an ADR, its row in `decisions/README.md` in the same pull request.
- An ADR goes in `decisions/` as `ADR-NNNN-<slug>.md`, from `templates/ADR-template.md`, and gets a row in `decisions/README.md`.
- Never edit an accepted ADR's decision. Write a new one that supersedes it, and, when the new one is accepted, set the old one to `superseded` in the same three places, with `superseded_by:` naming the new one in its file.
- Every rule cites where it comes from: a document and its section, an ADR, a team decision (`<KEY>-AD<N>`), or code as `<repository> <path>:<line>`.
- A standard, pattern or principle takes an ADR's rule only once that ADR is accepted.
- A rule the system does not meet yet is listed under *Known gaps* in its own file.
- When something a chapter cites is superseded, move the citation to its successor and check that the text still holds.
- Run the checks in [`README.md`](README.md#run-the-checks) before you open the pull request.
