# /answer-recommended

A long command such as `/specify` or `/design` asks many questions, and most of them mark one option as recommended. With this switched on, the recommended option is taken for you, and only the questions that need you reach you.

## Synopsis

```
/workflows-core:answer-recommended [on|threats|off|status]
```

- **`on`**, or nothing: from now on, in this session.
- **`threats`**: the same, and the [answers about threats](#threats) too, and that an Epic [relies on another one](#an-epic-that-holds-the-work-already) which holds the work already.
- **`off`**: every question reaches you again.
- **`status`**: whether it is on, at which level and by what, how many answers it has taken, and the file that lists them.

It is off until you type this, or [set a variable](#for-every-session-of-a-project-or-a-container). What you type holds for one session, and **it is still on when you come back to that session**, after a restart and with `claude --resume` or `--continue`, days later too: `status` tells you, `off` ends it. No other session is touched. After `/clear` you are in a new one, and so you are in a copy made with `/branch` or `--fork-session`: there it is off, or what the variable says.

So, without the variable, type it first in each session that should run on its own, and then the command:

```
/workflows-core:answer-recommended
/dev-workflows:design ACME-7-02
```

## Who runs it

Anybody, in any role, before a command that asks a lot. It belongs to no phase of the pipeline; [Workflow overview](../workflow.md#cross-cutting-commands) lists it with the other commands that stand beside one. Claude never starts it by itself.

## For every session of a project or a container

Set the environment variable `WORKFLOWS_ANSWER_RECOMMENDED` to `on` or to `threats`, and every session there starts with it. What you type in a session wins over it: `off` there keeps that session asking, also when you resume it. `status` says where the level comes from.

| Where | How | For whom |
|---|---|---|
| A container | `WORKFLOWS_ANSWER_RECOMMENDED=threats` in the file its environment comes from ([Getting started](../getting-started.md#workflows_answer_recommended) names it) | everybody who starts one from that file, so all who work on the project where the file is committed |
| One project on your machine | `{"env": {"WORKFLOWS_ANSWER_RECOMMENDED": "threats"}}` in the project's `.claude/settings.local.json`; where the file is there already, add the `env` part to it | you alone, in that project |

**Never set it in your shell's profile.** Every session on the machine would have it, also those in the background, and those share the environment of the session that started their service. In a team, say so before you commit it: a colleague's run then also pushes its branches without asking.

A session reads it as it starts, so restart one that is running. `1`, `true` and `yes` mean `on`. Any other value counts as `off`, and a line at each question says so until you mend it. [Environment](../reference/environment.md#workflows_answer_recommended) has the exact rules.

## What it takes, and what it leaves to you

It answers only where each question of the dialog has **exactly one** recommended option. You are still asked:

- to approve a plan, and to start the next Epic;
- where the recommendation is to stop, or to cancel — as where a newer version of a document waits on a branch that is not merged, or where [a document holds what looks like a secret](../reference/environment.md#a-question-about-what-a-commit-adds);
- before something is deleted, replaced, archived, stashed, reverted or merged, and before a finding is overridden;
- where the answer says that you did or found something, or records that you accepted something;
- to confirm what the run assumed itself in what it is about to write, and a summary of what it did ([below](#what-is-shown-and-no-longer-confirmed));
- to confirm what your customer answered, before `/brd-reconcile` records it as their decision;
- for each decision of your team in `/brd-interview`, its table and its closing list among them, since the register goes to your customer; and where `/brd-intake` takes two of their requirements for one;
- where the recommended answer would undo one you gave yourself on that very point, in this run or in an earlier one whose record the run has read, as where a rule of the architecture document speaks against what you decided, unless a document above has changed since. Claude still says what it recommends: the option then ends in `(Recommended — reverses your answer: …)`;
- where the option ends in `(Recommended — yours to decide: …)`. `/product-workflows:update-spec` recommends an answer to nearly every question with options, and marks so each one that is yours, as what became of a request or whether the text before the review is right;
- before a review that ended in BLOCK is passed after all, also with a fix that the run has drafted, since no review reads that fix;
- unless you [switched that on too](#threats): before a threat is dropped, given to another Epic or to the architect, or its risk accepted (save, in `/design`, one that a line of the documents or of the code makes impossible, as a second agent found: it is written down as not arising, with that line);
- before what another run or Epic asks for is taken in where that is in doubt, before a [request of another Epic](../requests-between-epics.md) is accepted, as asked or with a change, or refused, before another Epic is asked for something or told that its design has to change, and before a decision of an ARD is changed or upheld;
- before a request of your own Epic that was refused gets a solution, and before work that your Epic leaves to one that does not hold it is given to somebody or taken in, save, with `threats`, where the recommendation is to [rely on an Epic that holds the work already](#an-epic-that-holds-the-work-already); and to say whether a change is enough, or what became of a request whose Epic no longer exists or whose work a check could not tell from the code ([After a refusal](../requests-between-epics.md#after-a-refusal));
- for the profile a proposal is priced against and for the hours of its packages, and before `/brd-reconcile` turns down or puts off a change your customer asked for;
- where the answer needs a text from you;
- to go on over tests that fail before the run has changed anything, or to repair them first;
- before a download of more than a gigabyte;
- when the same question comes back for the third time, so that no run goes round in circles.

**Know what that includes.** Commands recommend *Branch + commit + push + open PR* at their end, so with this switched on a run pushes its branch and opens the pull request without asking. It never merges one. What a run decided is in that pull request, for you to read before you merge. And `/implement` recommends Fable for the code of a high-risk change, at a multiple of the price: set `WORKFLOWS_FABLE_ESCALATION` to `never` before the session, and it neither asks nor does it.

It works on every question Claude asks in that session, also outside the commands of this plugin family.

**One answer about another Epic is taken**: where your document says something of the other Epic's work that the document of that Epic does not bear out, and the run proposes to settle the point in your own document, *settle it here as proposed*. It asks nothing of the other Epic, and stands in the pull request.

### Threats

`/product-workflows:create-ard` and `/dev-workflows:design` can go through a list of threats with you: first those with a number, then the candidates, which an agent found new. Each question gives one threat, and the run marks the answer that its own reading supports.

| The recommended answer | `on` | `threats` |
|---|---|---|
| Answer it in this design, defer it to the design (asked where that replaces an answer after the ARD's review), record a decision for it, or it does not arise here | taken | taken |
| Not a threat: drop it, or withdraw it | asked | taken |
| Another Epic has it, or it is not this design's | asked | taken |
| Return it to the architect | asked | taken |
| Nothing of the threat is left beside a decision that answers it (`/create-ard` alone) | asked | taken |
| Accept the risk (`/create-ard` alone) | asked | taken, in your name, for 90 days; you confirm it once at the end |
| An answer that the checking agent does not bear out | asked | asked |
| No recommendation | asked | asked |

- **The checking agent** is `threat-checker`, a second agent and no person. Where a run says that another Epic's document answers a threat, this agent reads the document and tries to show that it does not. Where it disagrees, or cannot tell, the option ends in `(Recommended — the check does not bear it out: …)`, and you answer.
- **A risk is accepted in the name of whoever runs the command**: the owner is your `git config user.name`, the reason is the one the question gives, and the review is due in 90 days. The architect alone accepts a risk, so before the threat model is written one question lists them all, and you confirm them or take one back. `/design` never accepts a risk.
- **At either level the run no longer asks for threats of your own** after the last candidate. It says where you can still add one.
- **You see every answer taken so once**, in one list before the document is written: the risks accepted and the threats given away or dropped first. An answer to a finding of the review comes later, and stands in the final report.
- **An accepted risk whose review date has passed** stays a person's to answer. A threat that a design sent back to the architect is taken automatically only where the checking agent finds that the architecture has to answer it, or that one line rules it out, where it is kept as it stands; `/create-ard` then does not record it as answered by you, and puts it again while the design still sends it back.

### An Epic that holds the work already

Another Epic can have refused what yours asks for, or your document can leave work to an Epic that does not hold it. `/epics`, `/specify`, `/update-spec` and `/design` then ask you for a solution.

| The recommended answer | `on` | `threats` |
|---|---|---|
| Rely on a third Epic, whose documents hold the work already | asked | taken |
| Ask another Epic, take the work in, find a way without it, plan a new Epic, or leave the text as it is | asked | asked |

Relying on such an Epic gives nobody new work. It is recommended only where an agent has found the work in that Epic's merged documents, and a script has found the quoted words there. The report and the pull request say that the answer was taken automatically.

### What is shown and no longer confirmed

A command that interviews you, such as `/specify`, `/design` or `/create-prd`, plays each part back before it writes it, and asks you to confirm it. With this switched on, that question holds only **what the run assumed itself**: what it took for your intent, and each choice, limit or exception that no document, no code and no answer of yours gives. The rest of the part is shown and waits for nothing. Where the run assumed nothing, there is no question.

`/specify` then asks at most three times in place of five or more: at the scope, for the problem statement too; at the acceptance criteria, for the stories too; and before the review, for what came up since.

**What the review leads to is asked about once more, before the pull request.** An assumption made after the last of these questions, a test case that says what its criterion leaves open, and a change to words you confirmed or gave yourself are listed in one question, with no recommended answer, so it waits for you. Where there is none, there is no question. `/specify`, `/update-spec`, `/design`, `/create-prd`, `/update-prd` and `/create-ard` ask it.

What was only shown was not confirmed by you. So the final report and the pull request carry one line, `Shown, not confirmed in person: <the parts>`. Read those parts in the pull request before you merge it.

**An answer you gave in person wins.** The hook cannot know what you said before. So it tells Claude not to use an automatic answer that would replace or narrow one of yours, and to ask you again where the two cannot both stand.

## What you see

Claude Code shows a line for each answer taken, `answer-recommended took: <the option>`.

## Where the answers are kept

**In your specs repository, in Git.** When a run ends, also when it stops early, it writes the questions with the answers taken to a new file, `dev-workflows/answers/<time>-<session>.md` in the folder of the PRD, and commits it with the run's cost and feedback files. For an Epic that is the folder of the PRD above it. The end of the run names the file:

```
Automatic answers: 48 taken for you in session a7a0c745, listed in specifications/PRD-ACME-7-checkout/dev-workflows/answers/20261226T102653Z-a7a0c745.md
```

- **A session that was killed**, with its container for instance: the next run on the same PRD lists its answers too, where it runs on the same machine, or in a container with the same home folder, and within a week. Later than that they stay in the file under `~/.claude` that the next point names.
- **A run with no folder in the specs repository**, as `/vuln` without a key: its answers stay on the machine, in `~/.claude/dev-workflows/answer-recommended/<session>.md`, and the end of the run says so. The next run of that session that has a folder lists them.
- **Where the run keeps a record of its decisions**, as `/specify` and `/design` do in their session files, Claude is told to write `(auto)` behind each decision that rests on such an answer. Where a question or a report names one later, it says *taken automatically*, never that you confirmed it.

That file under `~/.claude` holds each answer from the moment it is taken; `status` names it. It goes after 30 days, when another session switches this on or takes its first answer, and only if each answer in it is in the specs repository.

## What it needs

`python3` on your `PATH`, and a Claude Code that tells its commands the session's id. Without that id, the command says so and switches nothing. It takes no [run flag](../reference/environment.md#run-flags) and the command itself writes nothing in any repository. The hook behind it is described on the [Hooks](../reference/hooks.md#answer-recommended-hooksanswer-recommendedsh) page.
