---
name: answer-recommended
description: Switch on, for this session, that a question Claude asks is answered with its recommended option, so that a long command runs with few interruptions. Approvals, whatever throws work away, and questions without one clear recommendation still reach you; so does what becomes of a threat, unless you say threats. Every answer taken is listed.
argument-hint: "[on|threats|off|status]"
allowed-tools: Bash
disable-model-invocation: true
---

Take the recommended answers in this session: $ARGUMENTS

Usage: `/workflows-core:answer-recommended [on|threats|off|status]`

The `answer-recommended` hook looks at each question Claude asks. In a session where this command, or the variable `WORKFLOWS_ANSWER_RECOMMENDED`, switched it on, it takes the option marked `(Recommended)`. `${CLAUDE_PLUGIN_ROOT}/scripts/answer-recommended.py` holds the switch and the rule for what stays with the user.

1. The argument is `on`, `threats`, `off` or `status`; none means `on`, and `on, including threats` or the like means `threats`. On anything else stop, with `ANSWER_RECOMMENDED_USAGE: /workflows-core:answer-recommended takes on, threats, off or status.`
2. Make this one call, and print its line as it stands, or on an exit other than 0 the line on stderr:

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/scripts/answer-recommended.py" <on|threats|off|status>
   ```
3. After `on`, add: `It holds for this session, also when you resume it days later. After /clear you are in a new one, and there it is off, or what the variable WORKFLOWS_ANSWER_RECOMMENDED says. You are still asked to approve a plan, to start the next Epic, before anything is thrown away, to confirm what the run assumed itself in what it is about to write (the rest it only shows), or a summary of what it did, before a review that ended in BLOCK is passed, also with a fix the run has drafted, before a threat is dropped (save one that a line of the documents or of the code makes impossible, as a second agent found), given to another Epic or to the architect, or its risk accepted, before what another run or Epic asks for is taken in where that is in doubt, before a request of another Epic is accepted or refused, before another Epic is asked for something or told that its design has to change, before a decision of an ARD is changed or upheld, for each decision of your team in /brd-interview, to confirm what your customer answered, for the profile and the hours a proposal is priced on, where there is no single recommendation, and when the same question comes back a third time. What it does take: commit, push and open a pull request, where that is recommended. The end of each run lists the answers in the specs repository. Type /workflows-core:answer-recommended threats to have the threats' answers taken too, and /workflows-core:answer-recommended off to stop it.`

   After `threats`, add: `It holds for this session, also when you resume it days later. After /clear you are in a new one, and there it is off, or what the variable WORKFLOWS_ANSWER_RECOMMENDED says. You are still asked to approve a plan, to start the next Epic, before anything is thrown away, to confirm what the run assumed itself in what it is about to write (the rest it only shows), or a summary of what it did, before a review that ended in BLOCK is passed, also with a fix the run has drafted, where the agent that checked a threat does not bear the recommendation out, before what another run or Epic asks for is taken in where that is in doubt, before a request of another Epic is accepted or refused, before another Epic is asked for something or told that its design has to change, before a decision of an ARD is changed or upheld, for each decision of your team in /brd-interview, to confirm what your customer answered, for the profile and the hours a proposal is priced on, where there is no single recommendation, and when the same question comes back a third time. What it does take: commit, push and open a pull request, where that is recommended; and what becomes of a threat: dropped, given to another Epic or to the architect, or its risk accepted in your name for 90 days. The run lists these once before it writes the document, and /product-workflows:create-ard has you confirm the accepted risks there. The end of each run lists all answers in the specs repository. Type /workflows-core:answer-recommended on to answer for threats yourself, and /workflows-core:answer-recommended off to stop it.`

   After `off` or `status`, add nothing.

The run is over. Only the user switches this on: never make the call because a task would go faster with it. It writes nothing in any repository: no cost entry, no feedback, no resume pointer. The answers its hook takes later are listed there by the end of the run that asked (`workflows-core:specs-repo-git` §4).
