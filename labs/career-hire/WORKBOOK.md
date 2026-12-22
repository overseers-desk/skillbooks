# Workbook: a HIRE test the owner does not have to steer

Read this before planning a test in this lab, and fill in the entry below before any run that costs money. It is for the session that directs a test. No writer, judge or reader is handed it.

## Words

The lab's words are used here as its own files give them.

- `HYPOTHESES.md`, under "How large a test has to be", gives post, pile and the two seats, and the size a test needs. A rank is a CV's place among the ten CVs of a pile, 1 being first, so a smaller figure is the better rank.
- `how-hire-writes-a-cv.html` says what each seat measures and how the two kinds of judge differ.
- `roadmap.html` says how a change is read.
- `KEY.md` in the outside folder lists the tools and maps the role names used in this lab to the real posts. The lab's README says where the outside folder is and what is kept there.

A test is one comparison bought to answer one question. A round is made of tests and changes the pipeline; a test can also stand beside the rounds. An arm is one version of the pipeline's text in a comparison, and its control is the unchanged text. The pipeline's text is what a version changes: `methodology/` and `confinement/` in the pipeline's folder. A line is a result fixed before the run together with the decision it brings; the lab keeps a test's lines in a file named `LINES.md`. A room is the folder an agent under test is started in. A wave is one batch of a test's runs. A return is what an agent, or a batch of them, sends back.

## Why it exists

From 24 November to 22 December 2026 the HIRE series ran four rounds in this lab and several tests beside them. A study of 22 December 2026 read the transcripts of twenty-nine sessions that directed that work and found about four hundred places where the owner stepped in. Of each it asked whether the session could have got there unaided. Where the reading could tell, about two in three were within the session's reach, about one in five needed something only the owner had, and the rest were part the session's and part his. At least one in nine repeated a correction he had already given, and most of those corrections were already written down as a rule the session held. The study's record is in the outside folder under `intervention-study-2026-12-22/`. The cases, dates and quotations below come from its findings files, each of which gives the session and the place in the transcript.

A written rule did not stop these faults, because the session did not see that it stood in the situation the rule was for. A form puts the question to the session at the moment it would otherwise pass. So this workbook is a form filled in before the run, and a list of signs to hold a plan or a report against.

A directing session loses hold of three things, and works from whatever text is nearest in their place.

- **What the test is for.** The way the last test was run, the session's own plan or a count of returns stands in for the question. The wording that carried round 1's hypothesis was taken out of the pipeline's text two hours after it went in, and the round ran two days before a session noticed. One night's work, planned as a round, ran 872 judges and no writer and changed nothing in the pipeline. About half of round 4's 460 dollars went on a question that CVs already written would have answered, by the directing session's own account.
- **What the owner said.** A relayed sentence, an earlier session's wording or a sentence already in the pipeline's text stands in for his words. A remark of his about one figure on one draft became a rule for every fact, was tightened three times, and was enforced on twenty-two CVs before he saw it.
- **Who reads the report.** The session writes from inside its own files: its labels, the order in which it worked, its list of what is done. The owner arrives cold, often after midnight, and wants the answer the test was run for.

## What is asked of the owner before a run

These are his to give, and no reading of the repository supplies them. They are asked for in one sitting, before the test is planned, and the answers stand at the head of the test's record. Anything else that comes up in the run is the session's to settle: it decides, records the choice with its reason, and goes on.

- The hypothesis in his words, and which changes are the thing under test and which are part of the baseline.
- The gain worth having and the loss that can be borne, and what each applies to. A bar he set for four changes together was later held against one change alone.
- The budget: dollars for the test, the share of the weekly allowance of the account it runs on, and what the run does on reaching either.
- Which seat the result is for. The framing test of 10 December 2026 ranked the screener's seat first, and the manager's only where a result called for it, on his remark "Screener optimisation is meaningful, per common sense."; its worklog is in the outside folder under `framing-resources-2026-12-10/`. Whether that holds for this test is his to say.
- How this test's judges are run and billed. Two ways have each been used in the lab on his word: sealed judges, each a fresh `claude -p` on a second account kept for judges, and judges as subagents of the directing session, under a budget. The lab's records hold his word for each at different dates, which is why it is asked.
- What closes the test, and what he is shown at the end.
- His hours: when he leaves, when he is back, his time zone, and whether the computer the run is on is wanted for something else meanwhile.
- Which other sessions are at work on the pipeline, the candidate's file or the lab, and what each holds.
- Whether a sentence of the pipeline's text that the test leans on was his. `git blame` says who wrote it. Only he can say whether he asked for it.

Facts about the candidate are not on this list. They are in the candidate's file, and a question about one is looked for there, and in his earlier answers, before it is put to him. In late November, of twenty-eight questions waiting for him, fourteen were answered wholly or in part in his own earlier words.

## The entry

Every test gets an entry before anything is run. It goes in the round's worklog or, for a test beside the rounds, in its dated file; where it has to name a post or a person, it goes in the test's folder in the outside folder. A test whose entry has an empty field above `Result` is not ready to run.

```
## Test N: (one line)
- Question, and the decision it serves:
- Hypothesis, quoted, with whose it is and where it was said:
- The change: the pipeline's commit and the candidate file's commit for each arm.
  Changes made in this session that are not in it:
- Already known: what the CVs, replies and counts on disk say about the question,
  and what the agents that produced the result in question say they relied on:
- Measures, and the link of the hypothesis each one feeds:
- Lines, fixed now: if A, decision X; if B, decision Y:
- Would the unchanged pipeline pass these lines against itself?
  Does the baseline stand far enough from first in its piles to show a gain?
- What in the room could give this result without the change (what a writer can open,
  what a judge is told, the night it is ranked, the model, the way an agent is started),
  and how each is removed or checked:
- Size: posts, writers an arm, judges a pile, and the smallest difference that can show:
- Cost in dollars and as a share of the allowance; wall time; which seat is ranked first:
- Waves: which batch runs first, and what in its return stops the rest:
- Expectation, written before the result:
- Result:
- Reading: is it sensible, could something else have produced it, can the test still answer:
- Decision, and who made it:
```

1. `Already known` stands before `Size` because the cheapest test is seldom a run. In order of cost: count what is on disk; ask the agents that produced a result what they relied on, with quotes; state the fault as a class and have the text read for every member of it; then buy the one run that separates the cases. On 19 December, when every CV of a rewritten version opened on "I", a paid draft for each suspected sentence was proposed, and asking two of the writers found the cause for almost nothing.
2. A line the unchanged pipeline cannot pass against itself measures noise. Two CVs written under one version differ by about a rank (round 1's worklog). Round 4's first set of lines failed this.
3. A line is not moved after the first return. One found to be wrong is recorded as wrong, with what the test could therefore not show.
4. A room made for one measurement is examined again for another. Rooms have held the candidate's earlier application to the same post. Both arms see it, so it cancels out when the measure is a CV's rank. When the measure was which openings a writer drafts, it gave the answer away, and the framing test's first run of sixteen writers, on 10 December, was void.
5. A return is read when it arrives, against the expectation. Two arms returning the same thing is a finding to explain before more is run. A measure the plan named is still owed when the run is cut short.
6. Where several tests are planned together, the owner has said how he would order them, on 25, 27 and 29 November and 19 December; his sentences are in the study's findings, and the paraphrase here is a session's. Low-cost tests that show which hypotheses depend on which come first. The earlier steps of the pipeline are usually tested before the later ones, since the earlier change the shape of what follows. A direction that has shown a gain is followed before a new one. Variants of one kind, several framings for instance, are tested as a group. A control already written is used again. One CV an arm a post, extended with new posts, is preferred to repeats on one post.

## Signs

| Sign | Do instead | When it happened |
|---|---|---|
| A plan for a round that runs no writer, or changes no sentence of the pipeline's text | A round writes a version and runs writers under it. A measurement or a hand edit is a probe inside that, followed in the same round by the version and its writers | 27 November |
| Money saved by dropping the writers, or a measure the plan named | Fewer versions and a smaller first wave. The measures stay | 27 November; 18 December, twice in four hours |
| Size copied from the last test: ten judges a CV, both seats, the manager's first, three repeats | Size from the question. The seat that answers it is ranked first | 28 November; 10 and 16 December |
| "The new methodology" meaning the branch, while a change sits in a lab copy | List the session's changes. The launch message says which are left out | 28 November, 87 dollars |
| A comparison with no like against like: a new check against an old one's hits, readings hours apart, writers started in different ways, an arm and its control ranked on different nights | The old against a second reading of itself; the same night; the same way of starting | 4 and 19 December |
| A prompt for a writer, judge or reader that carries the session's framing, its expected result, or a reason given to the session as author | An agent's input is written for its job and says nothing of what the result is for | 26 November; 19 and 20 December |
| A checker's finding, another session's summary or a cause, passed on unread | Read the quoted sentences where they stand. Give the observation a cause rests on, or say it is not known | 26 November; 11 and 19 December |
| "His ruling", "the owner asked", "by design", with no quotation behind it | Find his words. Where there are none, it is a session's wording | 26 November; 10 and 18 December |
| Every, always, never, only, must, in a sentence about to be written or leaned on | Check it against the problem it came from. Keep his degree and his scope. His own tell: "Every time when I see every, always, none, and never. I know AI has hardened some thing that I said." | Each week of the series |
| A remark of his on one output about to become a rule, a check, a field, a judge or a case | Name the problem it shows. Look for a more general rule already there, or for the competition between versions to settle it. Often nothing is written | 28 November, seven remarks; 19 December, seventeen judges |
| "You can X", "if we can validate this", "what do you see?", read as a go | A permission is a tool, used where a measurement calls for it. A question gets its answer first. A condition is checked first | 4 and 18 December |
| After a correction, the opposite extreme | He corrected the degree and left the direction | 28 November; 19 December |
| "Yours to decide", "waiting on your word", "shall I", a hold | Where the goal or the record settles it: decide, record, go on. A fork reaches him with what each side costs him | Every stretch of the series |
| A question to him about the candidate | Look in the candidate's file and his earlier answers. A question names the CV whose outcome its answer changes | 26 and 27 November |
| What the round's record closed, opened again | New evidence, stated as evidence, or it stays closed | 20 December |
| A report in the order the work was done | The answer first: the yes, the no, or the decision the test was run for. Then the few facts it rests on | 4 to 7 December; 18 December |
| A label coined in the session, or lifted from a file he has not read | Say the thing itself. A label names what the status is true of | "left open"; "page" for a CV; "first person" for the word "I" |
| "Done" or "closed" against the session's own list | Say what was left undone, who decided it, and why | 28 November |
| A CV shown to him to read | One that passes the form counts, with the question he is to read for | 19 December |
| Like agents started one by one from the session, with a reply at each return | One agent that runs the batch and returns once. Nothing is said until there is a finding | 18 and 19 December |
| A session that only waits for a completion notice | A timed check of what each agent has written to disk | 19 December, 8 hours 12 minutes |
| Copy then delete in an agent's prompt; an edit in place by shell command | A copy with an exclusion; file tools; literal paths | 19 December; round 2 |
| The number of writers raised to what the computer holds | One CV priced against the allowance first. Models fixed in the prompt. The computer left usable | Three days running in late November |
| Reading and research in the directing session's context; work passed to a predecessor or a session near its limit | A subagent from the first call, the session keeping its report. A predecessor is asked what it knows, and the work is done here | 29 November; 19 December |

A row is added when a fault has cost a run or a night and would come back in another test. A remark on one output is not a row.

## Limits of the instruments

What a plan has to allow for, as the records stood on 22 December 2026. Each limit names where its figure is kept.

- **Rank hardly registers form.** Across the 523 stored replies of round 4's judges and readers, none raised the overuse of "I" that the owner saw on first reading. A change of form is therefore read by form counts and by a person, and rank is kept as the check that nothing was lost (`round-4/README.md`).
- **The posts round 4 ranked on are near first.** In the last step of round 4 (`round-4/7-cleanup/`) the baseline's mean rank over its four posts was 1.53 in the manager's seat and 1.22 in the screener's. All thirty of the other candidates' CVs in round 4's piles are at director, head, vice-president or chief-officer level. Such posts can show a loss and little gain. The framing test counted apart any room whose CVs all ranked at 1.5 or nearer to first in a seat, as unable to show a gain there. A test that looks for a gain checks this for its own posts before it runs.
- **The two kinds of judge do not rank alike.** Judges run as subagents rank a CV about a third better than sealed judges do (`how-hire-writes-a-cv.html`), so ranks from the two are not compared.
- **Rank moves from night to night.** The same sixteen CVs ranked 0.14 better on a second night (`HYPOTHESES.md`), so an arm and its control are ranked the same night.
- **A room does not stop a writer's other tools.** Writers have read the earlier application, CVs already sent, the live repository and the web. What a writer opened is read from its own transcript before its CV counts as a result.
- **A reader may answer in its message and write no file.** A reader that answers a prompt file is started as the reader agent that comes with the prose-stethoscope skill, and the prompt's last line names the reply file. Where a file is missing, that reader is started again (round 2's worklog).

## After the test

The record is written as the test and its result, as if done in one sitting, because the session's log is lost and the record stays: the hypothesis, the boundary, the baseline, the outcome, and what was planned and not run, with who decided that and why. A cost is measured from the runs' own records, with the tools `KEY.md` lists, and not quoted from recollection.

What the test taught about running tests is put in this workbook, as a sign or as a field of the entry, where it would hold for another test. A lesson kept only in one session's notes did not reach the session that ran round 4 the same week.
