# The customer's prompt: short questions, and nothing lost when the conversation ends

**Status:** approved by the maintainer, 2026-12-28.

**Why.** Customers who review a package liked it and ask for it again. What annoyed them were repeated questions, and questions their earlier answers had already settled. The wish was a plugin for the customer's side that puts no such question.

**What a trial showed.** The plugin was built (a skill, one helper that holds each answer against the open questions, one that checks the finished file) and played against the prompt alone: a made-up package of 60 questions, 18 of them settled by an answer to another, 8 that only look settled, real sessions, a second model as the customer with an answer sheet written beforehand. One run each, on Sonnet 5.6 and, where it says so, Opus 5.6.

| | Plugin | Prompt of today | Prompt with the rules of before November |
|---|---|---|---|
| Settled questions put all the same | 1, and 2 in a second run | 0 (Opus 0), and 1 in a second run | 2 |
| Questions closed wrongly | 0 | 0 | 0 |
| Words for one question | 79 to 97 | about 200 (Opus 265) | not comparable: a dozen questions in each message |
| Identifiers such as `[CG#n]` shown | 0 | 72 to 97 | 7 |
| The conversation closed in the middle, a new one begun | no answered question put again | nothing was saved: all 19 put again | not tried |

So the rule against repeats, in the prompt since `product-workflows` 3.92.0, does its work, and the models have become good at it. What the plugin did better, the prompt can do too, for every customer and with nothing to install.

## Approaches

1. **Publish the plugin.** Fresh eyes on the finished file and an easier handover to a colleague, for customers who use Claude Code and install it. The gain it was meant for is not there. Not chosen; it is kept outside the repository.
2. **Improve the prompt (chosen).** Reaches every customer, whatever AI they use. It stays a request that nothing enforces.
3. **Leave it.** A customer who closes the conversation before the twenty-fifth question loses everything.

## Decisions

1. **Every answer is saved at once.** The review is created before the first question, with a row for everything the prompt asks, and each answer goes into its row before the next question. Until now the first save came after 25 questions.
2. **An unfinished review has a name that says so**, `<BRD-KEY> Customer Review - unfinished.md`, and gets the name with the date only when nothing is open and the reviewer agrees to send it. It is still the one new file. In the trial the prompt alone saved its draft under the final name.
3. **A review goes on from that file**, in a new conversation, on another day or by a colleague, and nothing that has an answer is asked again.
4. **The review opens with a few plain sentences and the question who is answering.** The trial's first runs began with the first question at once.
5. **A question is short and plain**: about 100 words at most, in the reviewer's language, without the package's identifiers and file names, with options to choose from where the tool can show them so.
6. **A point of the package's own review comes right after the question it concerns**, with what the answer just given means for it. Seven of the fifteen questions in the bookstore example have such a point, and asked apart it feels like the same question twice.
7. **A strategic answer may settle the questions it names.** The prompt said that it does. In the trial's package, 8 of the questions such answers name are not settled by them. It did no harm there, but another AI may take it at its word.
8. **When an answer leaves something open** is said in one sentence: a number, a role, an exception, a moment, or what becomes of what is there already.
9. **`/brd-reconcile` takes a row that still says `OPEN` for no answer**, names an unfinished review as one, finds one in the specs repository, and recommends no group of answers in it for confirming.
10. **The prompt goes on only from a file that names the same package**, says what an AI does that cannot write or rename files, and that a new conversation needs the prompt again. An independent review of the change found these three, and the two places of `/brd-reconcile`.

Packages already sent stay as they are.

## How we will know it works

The same trial, with the package's prompt rendered anew: once to the end on Sonnet and on Opus, and once closed in the middle. Expected: no more needless questions than before, none closed wrongly, no answered question put again after the break, and questions about half as long. Then the gates, and `bundle-scan.py` over the package.

**What it showed**, one run each, the opening sentences added after the three whole runs and tried on their own:

| | Before | After |
|---|---|---|
| Settled questions put all the same, of 18 | 0 (Sonnet), 0 (Opus), 1 (Sonnet, broken off) | 1, 1, 0 |
| Questions closed wrongly | 0 | 0 |
| Words for one question | 202 (Sonnet), 265 (Opus) | 64, 144 |
| Words to read in the whole review | 14,268 and 15,172 | 5,842 and 10,865 |
| Broken off after 19 questions, gone on in a new conversation | all 19 put again | one, which had been left for a technician |
| Time for a review | 8 minutes | 10 and 11 minutes |

`customer-review-reader` read all 60 answers of a finished review, and named an unfinished one as such with its open questions.

**What it does not show.** One made-up package, a model in the customer's place, Claude alone. Whether another AI keeps the file at once is not known; there the rule may be no more than a wish.
