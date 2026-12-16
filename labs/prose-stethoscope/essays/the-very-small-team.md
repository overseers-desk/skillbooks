# A fault any reader of a CV notices took three sessions and a new kind of module before prose-stethoscope flagged it

This is the record of how prose-stethoscope came to flag "a very small team". It is written so that another agent can repeat each step from the files of the prose-stethoscope lab, and so that a person can follow why a fault a human sees at once was so hard to make a model see.

**The terms used.** The owner is the repository's owner, who is also the author of the CVs; they are private, and only short phrases from them appear here. prose-stethoscope puts a draft before model readers. A reader is a model agent (in every test here, Opus at medium effort) that scores each sentence on named vectors. A score runs from 0 to 9 and stands for how many intended readers in ten would meet the problem; 4 or more is a flag. Vectors are grouped into modules. One reader is asked a draft's modules one after another, a turn each: flow, faults, impression, construction, stance, selection. A reading is one reader's score for one sentence.

## The fault

A CV written for a post that leads engineering managers said that its author had built a system "working with a very small team through coding agents". The sentence does its job, and "a team" would have been as true. "Very small" tells the reader that the author lately led few people. The phrase stood on 138 of 183 CVs. An AI had once asked the owner whether the team was big; he answered that it was very small; the answer was stored in his candidate file as a fact about him.

It had been noticed before: by a judge in June, in a recorded case of the owner's CV-writing method in November, and by a few writers who cut it. It was also heard. Across 124 applications the vectors `level` and `unwanted` were asked 1,450 times, and the reader's reason named the small team in 787 of them, almost always at 2 or 3. Only 27 readings reached 4. The method showed its writers flags only, and where a flag did show, writers kept the line as the candidate's own words.

`level`, `unwanted` and their module `impression` were made by none of the sessions in this story. They shipped on 30 November 2026 (commit df990aec, issue #278) from the lab `2026-11-how-many-scores`. `unwanted` flags a sentence that leads to a conclusion the author has listed as unwanted; `level` flags a detail that places the author lower than they mean to be taken.

The owner could have deleted two words from the candidate file. He wrote instead: "The problem is 'very small', not 'team'", and that editing the file "will be treating just one symptom". A writer cannot be instructed out of every such slip, so the checker has to catch it.

## What a person does

A friend reading that CV says at once: you are applying to lead managers, why tell them your team was tiny? The hiring manager notices too, and that is the harm. Neither needs a list of things to watch for. Each reads with one question in mind, whether this person can do this job, and a detail that bears on the question registers.

The model readers quoted the phrase and gave the right reason in nearly every run, then wrote 3.

## The first session and its fork: four ideas

The first session (10 to 14 December; its tests ran under session e3dc37d2-e2c2-4754-9b41-b74b22915865, its later context under 5fcd9cef-657e-45f0-9e49-43128690e266) took four ideas from the owner and wrote a vector for each. The ideas were all his; so were two of the names.

| Vector | What it scores | Result on "very small" at 4 or more |
|---|---|---|
| `unforced-concession` | words that grant a weakness the reader had not raised | first wording 7 of 18 readings; reworded, 17 of 28 |
| `stray-inference` | a detail that leads the reader to a conclusion the sentence has no use for | 0 |
| `unnecessary-downtoner` | a word that makes the claim sound less than it is | 1 of 18; dropped |
| `undercut` | a word that works against what the sentence is there to establish | 0 of 18; dropped |

They ran as a trial module, `purpose`, in the skill for one day (commit 79bc28f6), each asked by a reader given nothing but that module; the lab is `2026-12-purpose-module`. That session read every other flag and judged whether the sentence would be better with the flagged words corrected. `unforced-concession`: 15 better, 13 worse. `stray-inference`: 26 better and 2 worse of 33, or about 20 and 3 once the owner judged one recurring catch over-scored. He called it the best of the four for those other catches. The session had expected that a reader could not hear one word inside a sentence that does its job, and that `undercut` would be the strongest; both proved wrong.

It also regenerated 13 first drafts: 5 still wrote "very small", and none wrote "with a team". The rest dropped the team altogether.

Then the skill was simplified so that every module is one turn (commits a85605df and 8410b075). A fork of the first session tried the two surviving vectors inside impression's turn and stance's, where they scored "very small" 2 or 3, removed the trial module (dcd78881) and filed issue #294 in this repository.

## The second session: what was tried, in order

The session named `what-vector-fixes-very-small-team-2` (12 to 17 December; session 56ff6593-3a9e-4cc4-8afe-673958811b14) ran the rounds below, in the lab folder `2026-12-three-module-release`. Rounds r7 to r22 each have a file in its `rounds/` and their prompts in `candidates/` under the round's number. Later rounds are single turns built by the skill's own script; their prompts are in `candidates/r26-*` and their replies, like every round's, in the lab's `private/` folder under the round's name.

"Caught" below means flagged at 4 or more on the three sentences where the phrase works against the post, three readers each, so out of 9.

| Round | What was asked | What came back |
|---|---|---|
| r7 | `stray-inference` listed first or last among impression's vectors | it flagged 1.0 to 1.4 sentences per CV, against 3.1 when its module was the only thing asked |
| r9 | the same, under four different opening sentences of impression's prompt | no difference; the opening sentence was not what lowered it |
| r10 | impression with and without its opening sentence, and with `stray-inference` added, on the two CVs holding sentences the owner had objected to | without the opening sentence `level` flagged his five objections in 12 of 15 readings, against 8 with it, so the sentence was removed (5efad92c); with `stray-inference` added, 4 or 5 |
| r11 | `stray-inference` alone, in a turn after the six modules, in three wordings | "very small" scored 3 |
| r12 | `dilution`: a word that makes its sentence no stronger than it would be without it | flagged "a very useful part"; "very small" 2 or 3 |
| r13 | the conclusion "has lately led only a few people" added to the `unwanted` list; and four new vectors: a word pulling against whom the author means to be taken for, a phrase the subject would look better without, a step down from a size the text set up, a detail that cuts both ways | the listed conclusion: flagged in 18 of 18 readings; none of the four vectors caught all the sentences |
| blind test | a reader given only the CV, the post and the owner's one line (see "The turn"), asked to list the details working against the case | named "very small team" on both CVs where it hurts, every time, and on neither CV where it carries the sentence |
| r14, r15 | the same line asked as a score; then as "how many readers asked to pick would pick this sentence" | 3; then 4, 3, 4 |
| r16 | `better-dropped`: how likely the sentence holds a qualifier whose removal brings the reader closer to what the text wants | asked as a reader's only turn: 17 of 18 readings; as a seventh turn: 1 of 9 |
| r17, r18, r22 | that vector inside impression or selection, listed first or last, or in a turn of its own before impression | 0 to 2 of 9 |
| r19 to r21 | that vector as the turn that opens the conversation, alone or inside selection | alone 9 of 9; inside selection 0 of 9, and the modules asked after it flagged a quarter fewer sentences than in the shipped order |
| r23 to r25 | impression or selection as a reader's only turn, holding the vector | inside impression 5 of 9; inside selection 0 of 9 |
| acceptance, r26 | the module as released, on twelve CVs, seven of them never used in any round | see "The release" |

## What the detours showed

**Naming a conclusion makes readers flag it, and proves little.** The clause added to the `unwanted` list was written after seeing the sentence. A caller who knew to list it would not have written the phrase.

**A vector can lower its neighbour without touching the same sentences.** `stray-inference` scored the owner's objection sentences 0, and `level` beside it still fell a point on them. `dilution`, the picking vector and `better-dropped` in the same place cost `level` nothing. No test explained the difference.

**Picking finds the fault and buries it.** Readers asked to list the details that work against the case named "very small team", together with about ten true facts per CV that sell, such as a well-known backer's name. Agreement between readers did not filter those.

**Judges do not tell an author to cut what hurts.** The owner's CV-writing method has AI judges rank a CV among rivals and then advise its author. A subagent of this session counted that advice in the method's stored answers, which are outside this repository: in 30 answers mentioning the phrase, none advised removing it and 27 asked for more words around it, while the backer's name was marked for cutting 20 times.

**A stereotype outvotes knowledge the model has.** In the acceptance run, readers flagged that backer's name on the CV for a bank's risk post, reasoning that a bank is cautious. Asked to explain, the same readers knew the bank runs its own digital-asset exchange.

## The turn

The owner reduced his guidance to one line: every detail the author chose either works for the case the text makes to this reader or works against it. He then held the test to one thing, in his words "finding bad qualifiers whose non-existence helps". The vector `better-dropped` came from that.

With it came the fact that decided the shape of the release. The vector is heard only by a reader who has been asked nothing before it and nothing with it. After any other turn it scores the three sentences 3. Sharing a reader's only turn with impression's vectors halves it; sharing one with selection's silences it.

So the skill gained a type of module, which the owner named golden-snitch: one that is the only thing its reader is asked. The first such module is `detraction`, holding the vector under the name `backfiring-qualifier`.

## The release, and the flaw found at the gate

On twelve CVs the module flagged the four sentences where the phrase hurts. It also flagged a line the owner had kept on purpose, a claim to a "first" narrowed by several qualifiers. Until then the module asked a reader only to quote the words that would go. Asked afterwards to write that line without them, one reader produced a version it then said sounded like "an ordinary pilot", and another saw that plain deletion left a false claim. They had scored a qualifier that looked suspect, and had not looked at the sentence without it.

The cure was one change: the reader must write the sentence as it reads with the words taken out. With that the kept line fell to 3 and the four catches stayed (r26). The module shipped in commits 15494e78, 5b05811f, b25eb1af and bce06371, and issue #294 was closed.

What the module catches is a family, each member seen on these CVs: praise of one's own work that reads as selling ("a very useful part"), a reassurance that raises the doubt it answers ("native-level"), a hedge that shrinks the author's part ("held at different times"), a claim to have been first that reads as point-scoring. "A very small team" is its hardest member, because the post decides whether it is a fault.

## What it cost, and the errors on the way

The second session spent about $230 on reader calls. That is its own estimate from the cost of a reader; no bill was checked. Part of it went on that session's mistakes: a round run with the vector under study left out; the owner's "front row", meaning first among a module's vectors, read as "the turn that opens the conversation" (r19 and r21); a round launched twice across an interruption (r22); arms added that nobody asked for; and results reported in words only the session could follow. Each time the owner caught it.

## What is still not understood

- Why a reader who has answered anything else scores these sentences a point lower.
- Why sharing a turn with impression's vectors halves the vector and sharing one with selection's silences it.
- Why `stray-inference` lowered `level` and three later vectors did not.
- Whether any of this holds for another author's texts, another model, or a reader working at higher effort.

## To repeat it

The lab `2026-12-purpose-module` gives the first session's commands in its README. In the lab `2026-12-three-module-release`, `scripts/run.py prompts <round>` builds a round's prompts and prints a line for each reader, holding the paths of that reader's prompt files in order; each path goes to a `stethoscope-reader` agent, one at a time; `scripts/run.py table <round>` joins the replies. The single-turn rounds and the acceptance run call the skill's `stethoscope.py` with the module's path. The texts, their reader lines and the facts each module takes are listed in that lab's `private/texts.tsv`; the sentences the owner objected to and the lines he kept are in `private/r10/objections.tsv`.
