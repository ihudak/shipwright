# /project

A [Watchbill](https://github.com/ihudak/shipwright-watchbill) server shows which project each of your Claude Code sessions works on. Until the project has a name of its own, your own server shows it under a name made from the repository's address, such as `lantern` for `ana/lantern-specs`, and a team's server does not show it at all.

`/workflows-core:project` gives a specs repository that name, and changes it later. It writes the file `.dev-workflows/project.yml` and sends it to your git host as a pull request of its own. **Your checkout is not touched**: no switch of a branch, no change of your files, no local branch, also where you are in the middle of a merge. Nothing is pushed to your main branch.

Where a server is connected, the start of a Shipwright command that works with your specs repository tells you of a project without a name, once a week at most:

```
This project has no name on your Watchbill server yet: /workflows-core:project gives it one.
```

## Who runs it

Anyone who may push a branch to the specs repository. It belongs to no phase of the pipeline. Type it: Claude never starts it.

## Synopsis

```
/workflows-core:project [<path of a specs repository>]
```

Without a path it takes the folder that [`SPECS_PATH`](../reference/environment.md#specs_path) names. Where that is a folder inside a larger repository, such as `docs/specs`, the file goes into that folder, and the command says so: whoever has another folder as `SPECS_PATH` does not read it there.

## What the file holds

The project's name, a random id, a random key that begins `wbp_`, and, where you choose them, your team's server and `approval: admin`. **The key is what lets a person join the project**, and everybody who can read the repository can see it. Where everybody in the world can read the repository, the command therefore makes an admin of the server let each person in, and where it cannot tell who can read it, it asks you.

A private repository that is opened to everybody later shows its key: then run the command and choose *Who joins needs the admin*.

**A secret scanner can report the key** in this file, such as GitGuardian or the one of GitHub or GitLab. It is meant to stand there: it tells the server who can read the repository.

The command never shows you the key, and you never type it. A server that receives everything, your own, is never written into the file.

## A new repository

The repository has a first commit on your git host and no `project.yml`:

```
/workflows-core:project ~/specs/lantern-specs
```

It asks, at once, what the project is called (it suggests a name), which team's server shows it where you have one connected, and who can read the repository where it cannot tell. You answer, and it ends with:

```
The branch is pushed. Open the link and press the button that makes the pull request.
https://bitbucket.org/ana/lantern-specs/pull-requests/new?source=watchbill%2Fproject-1a2b3c4d&dest=main
Merge it. From then on the next Shipwright command on each machine reads it.
After you merge, run /workflows-core:after-merge.
```

*Leave it without a name* writes nothing into the repository, and ends the reminder about it on this machine. Run the command again whenever you want a name.

## A repository that has a name

```
/workflows-core:project
```

It shows the name, the team's server and who joins, and asks what to change: the name, the team's server, a new key, or that an admin lets people in. Every change is a pull request of its own.

Where a change to the file is on your git host already and is not merged yet, the command says so, gives you the link and changes nothing. If it has a pull request, merge it. If not, make one from the link, then merge it. If it is merged already, delete the branch on your git host. To drop the change, close its pull request, if there is one, and delete the branch.

## A new key

Make one when somebody who could read the repository no longer can, and should leave the project too. Somebody who can still read it gets the new key as well: an admin removes them on the page **Projects**.

```
/workflows-core:project
```

Pick *A new key* and merge the pull request. The key counts once an admin accepts it on the server's page **Projects**. Until then everybody who is in stays in. After that, whoever still has the old key waits until their machine has pulled the new one. Where an admin lets people in already, whoever an admin let in stays in.

## An admin lets people in

Pick *Who joins needs the admin*. This makes a new key too. As soon as a machine reports the change after the merge, **everybody waits whom no admin has let in by name**, you too unless you are an admin. An admin accepts the new key and lets each person in, on the page **Projects**.

## Your git host

| Host | What you get after the push |
|---|---|
| GitHub | An open pull request where `gh` is installed and signed in, else the link of the page that makes it. |
| GitLab | An open merge request, made by the push itself. |
| Bitbucket | The link of the page that makes the pull request: one click. |
| Any other | The link your host gave, or the branch's name: make the pull request on your host's page. |

## When it does nothing

| What it says | What to do |
|---|---|
| Your git host cannot be reached | Check the network and your sign-in. Nothing is written from an old state. |
| No repository, no `origin`, or no commit on your git host | Clone the specs repository. Or make one on your git host, add it as `origin` and push your first commit. |
| A change is on your git host and not merged yet | Make its pull request if there is none, and merge it. Or close it and delete the branch. |
| A file is there but does not count | Mend it on your main branch, or replace it: a new file makes a new project, which everybody joins anew. |

## See also

- [Workflow overview](../workflow.md#cross-cutting-commands): where this command sits among the others.
- [`/watchbill`](watchbill.md): connect a machine to a server.
- [`/after-merge`](after-merge.md): tidy up once you have merged the pull request.
- [What is sent to whom](https://github.com/ihudak/shipwright-watchbill/blob/main/docs/what-is-sent.md): what each server gets.
