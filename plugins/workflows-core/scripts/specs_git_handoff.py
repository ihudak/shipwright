"""specs_git_handoff.py — for specs-git.py, the code of the calls that move the specs checkout.

It holds others_open, the open-run test a call makes before it moves the checkout, and the question that test returns
(workflows-core:specs-repo-git §3.5's *A re-run asks before it moves*). specs-git.py loads it only where a start
--rerun reaches one of its moves (_before_move), as specs_git_tail.py is loaded only by tail and end --profile, so a
copy of that script without this module still runs its primitives and every start but a re-run's moves. Its functions
take as host the namespace specs-git.py's _handoff_host() builds, and import nothing from that script. Every line it
returns is a template of specs_git_lines, pinned to the reference that words it, so no wording lives here. Python
standard library only.
"""

import time

VERSION = 1


def others_open(host, specs, session, own_started, ended, move):
    """specs-repo-git §3.5's *A re-run asks before it moves*, made before one move of the checkout: the open-run test
    (host.open_runs_of) on HEAD's branch in the repository whose top level is <specs>, over every record of the session
    <session> but the run's own -- the one state.find names by <own_started> for move["command"] -- whichever run
    started first. Where every run it finds is named by a stamp of <ended> (the call's --ended), (None, the stamps
    whose protection it ended, host.end_protection -- none where it found none), and the move goes on. Otherwise
    (ask, []), nothing written: ask is the question, kind moving; runs, each run it found that no stamp names, as the
    start's question names them (host.ask_runs); print, ask.open-run.moving, the line above the array; choices, the
    moving array, ask.choice.finished then ask.choice.wait; and on, what each option leads to -- "1" the answer call,
    move["call"] given every stamp of <ended> and then each run of this ask's, each once, in move["timeout_ms"], and
    "2" the wait, ask.wait naming the move, and wait: true. <move> is {command, the move, call, timeout_ms}: the
    command now running, the move's name as ask.wait's <the move> takes it, rendered, and the answer call's builder,
    which takes the stamps, and timeout."""
    state, lines = host.state, host.lines
    head = host.head_branch(specs)
    own = state.find(session, move["command"], own_started)[0]
    found = host.open_runs_of(state, session, head, specs, time.time(), own=own)
    unnamed = [(full, rec) for full, rec in found if rec.get("started") not in ended]
    if not unnamed:
        return None, host.end_protection(state, session, move["command"], found, ended)
    runs, shown = host.ask_runs(lines, head, unnamed)
    pins = {"<branch>": head, "<runs>": shown, "<this command>": move["command"]}
    stamps = list(dict.fromkeys(list(ended) + [r["started"] for r in runs]))
    wait = lines.fill("ask.wait", {"<runs>": shown, "<branch>": head, "<the move>": move["the move"]})
    return {"kind": "moving", "runs": runs, "print": [lines.fill("ask.open-run.moving", pins)],
            "choices": [lines.T["ask.choice.finished"], lines.T["ask.choice.wait"]],
            "on": {"1": {"run": move["call"](stamps), "timeout_ms": move["timeout_ms"]},
                   "2": {"print": [wait], "wait": True}}}, []
