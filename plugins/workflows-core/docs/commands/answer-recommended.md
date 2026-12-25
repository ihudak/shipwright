# /answer-recommended

A long command such as `/specify` or `/design` asks many questions, and most of them mark one option as recommended. With this switched on, the recommended option is taken for you, and only the questions that need you reach you.

## Synopsis

```
/workflows-core:answer-recommended [on|off|status]
```

- **`on`**, or nothing: from now on, in this session.
- **`off`**: every question reaches you again.
- **`status`**: whether it is on, how many answers it has taken, and the file that lists them.

It is off until you type this. It holds for one session: another session is not touched, and after `/clear` it is off again. So type it first in each session that should run on its own, and then the command:

```
/workflows-core:answer-recommended
/dev-workflows:design ACME-7-02
```

## Who runs it

Anybody, in any role, before a command that asks a lot. It belongs to no phase of the pipeline; [Workflow overview](../workflow.md#cross-cutting-commands) lists it with the other commands that stand beside one. Claude never starts it by itself.

## What it takes, and what it leaves to you

It answers only where each question of the dialog has **exactly one** recommended option. You are still asked:

- to approve a plan, and to start the next Epic;
- where the recommendation is to stop, or to cancel — as where a newer version of a document waits on a branch that is not merged;
- before something is deleted, replaced, archived, stashed, reverted or merged, and before a finding is overridden;
- where the answer says that you did or found something, or records that you accepted something;
- where the answer needs a text from you;
- before a download of more than a gigabyte;
- when the same question comes back for the third time, so that no run goes round in circles.

**Know what that includes.** Commands recommend *Branch + commit + push + open PR* at their end, so with this switched on a run pushes its branch and opens the pull request without asking. It never merges one. What a run decided is in that pull request, for you to read before you merge.

It works on every question Claude asks in that session, also outside the commands of this plugin family.

**An answer you gave in person wins.** The hook cannot know what you said before. So it tells Claude not to use an automatic answer that would replace or narrow one of yours, and to ask you again where the two cannot both stand.

## What you see

Claude Code shows a line for each answer taken, `answer-recommended took: <the option>`. All of them, with their questions, stand in `~/.claude/dev-workflows/answer-recommended/<session>.md` on this machine. `status` names the file. Such files go after 30 days, when a session next switches this on.

## What it needs

`python3` on your `PATH`, and a Claude Code that tells its commands the session's id. Without that id, the command says so and switches nothing. It takes no [run flag](../reference/environment.md#run-flags) and writes nothing in any repository. The hook behind it is described on the [Hooks](../reference/hooks.md#answer-recommended-hooksanswer-recommendedsh) page.
