# Contributing

## Review

Every change goes through a pull request. **Approves decisions: {{APPROVER}}.** An ADR becomes `accepted`, and a standard `active`, only once they agree.

## Rules for a change

- Add, rename or change the status of an artifact and its `index.yaml` entry in the same pull request.
- An ADR goes in `decisions/` as `ADR-NNNN-<slug>.md`, from `templates/ADR-template.md`, and gets a row in `decisions/README.md`.
- Never edit an accepted ADR's decision. Write a new one that supersedes it, and set the old one to `superseded` when the new one is accepted.
- Every rule cites where it comes from: a document and its section, an ADR, a team decision (`<KEY>-AD<N>`), or code as `<repository> <path>:<line>`.
- A standard, pattern or principle takes an ADR's rule only once that ADR is accepted.
- A rule the system does not meet yet is listed under *Known gaps* in its own file.
- When something a chapter cites is superseded, move the citation to its successor and check that the text still holds.
- Run the checks in [`README.md`](README.md#run-the-checks) before you open the pull request.
