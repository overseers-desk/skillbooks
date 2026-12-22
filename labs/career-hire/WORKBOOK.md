# Workbook: how HIRE's rounds are run, and where sessions have gone on blindly

Two kinds of knowledge for a session that takes up a round of the HIRE series, kept apart because the owner has had to steer sessions for two different reasons.

Some of the time, how a round is run, how its record is kept and how a result is read was written nowhere, and a session worked it out afresh and got it wrong. The first part answers that. It describes how the rounds have come to be organised and recorded, as the practice stood after round 5, run on 22 December 2026, and beside each practice what the earlier way cost. It is convention and not rule. The practice changed from round to round, the owner at times directs a round otherwise, and a case the conventions did not foresee is met with judgement.

The rest of the time the fault was one that writing down had not stopped. The second part recounts those cases. They are told for what they show, and none is an order.

How a run of the pipeline goes, and how its writer, judges and readers are started, is the pipeline's own matter and is in its folder.

## Part 1. How the rounds are run

The lab's words are used as its own files give them. `HYPOTHESES.md`, under "How large a test has to be", gives post, pile and the two seats. A rank is a CV's place among the ten CVs of a pile, 1 being first. An arm is one version of the pipeline's text in a comparison. A room is the folder a writer is started in.

### What a round is for

The series improves a pipeline that has to write CVs with nobody watching. The owner's words on 27 November 2026: "we are creating about 100 to 400 resumes for one job, and I'm not going to babysit and sit around and look for corrections one by one. It has to be fully automated." So an improvement has counted only where the pipeline carries it through a whole run with no hand in it.

A round takes a change and states it as a hypothesis. The change is written into the pipeline's text as a version. Writers are run under that version and under the unchanged text, and the two outcomes are set side by side. What holds stays in the pipeline, and the round closes with a tag, `hire-improve-round-N`. The repository's invariants add that a round states its hypothesis, its boundary, its baseline and its outcome, and that its number is the second number of the pipeline's version.

None of this was written down in the series' first days, and two things happened for want of it. Round 1's own hypothesis, a text written as a salesperson would write it, went into the pipeline and came out two hours later on a test of first drafts, and the round ran two days more without it. Then a night planned as round 2 built a way of ranking, ranked round 1's CVs again and edited two by hand: 872 judges, about 106 dollars, no writer, nothing changed in the pipeline, and the owner awake two and a half hours in the small hours. He then had a standard for a round written, and the night's work folded into round 1.

His words from then explain the shape. A measurement, a hand edit and work on the way CVs are judged have each had a place inside a round, as a probe on the way to a version, because "experimental method is a byproduct of rounds. It is not the purpose of round." A way of improving a CV that the pipeline cannot be made to carry he counts as nothing gained, "because I'm not going to hand edit everything". And of a round's end: "if testing are needed before release, then it's a sign that the round is not done."

A round has not been one test. Round 4 had seven steps, each with its own question and record, and was reopened once for the last. A test that changes nothing in the pipeline has stood beside the rounds, filed by its date. Round 5 opened with a baseline and set three tests beside it in one night, with the owner away. Each test was carried by a session of its own and a fourth directed the round. None put a question to him. By the directing session's account the three corrected it three times, each from a measurement of its own, as an agent's return would not have.

`HYPOTHESES.md`, under "How a change is read", gives the way a result is read today, and lists what could be tested next; a round takes up rows of it.

### The baseline

A round compares its results with a baseline: CVs written and ranked under the pipeline as it stood before the round's change, on the same posts and under the same conditions. A baseline belongs to the start of a round. CVs already written have served as one where nothing had changed since they were written, as step 5's four CVs did for step 7 of round 4. Where the pipeline's text, the candidate's file or the way of judging has changed since, a comparison with the older CVs would show those changes mixed with the round's own, so the round makes a baseline of its own. Round 5 is in that case. The owner on 22 December 2026: "the next round round 5 must start its own baseline. because there are many changes before the start of round 5."

A baseline that already ranks near first leaves a gain nowhere to show. At step 7 the baseline's mean rank among ten was 1.53 in one seat and 1.22 in the other, which suited a test that asked only whether anything was lost. The framing test of 10 December counted apart any room whose three CVs all ranked at 1.5 or nearer to first. For a test that looked for a gain, on 29 November, the owner chose other posts: "clearly those who already rank top after rewrite can't be used as a baseline versus improvement test, as our baseline is post-round1. I'd go for middle and rear CVs". Round 5 took posts that had stood worse than 2.0 in both seats, and its baseline ranked about third of ten, with room to move either way.

### Versions, and what reaches a writer

Round 1 kept each version as a copy of the text in the lab. On 28 November five CVs asked for under "the new methodology" were run from the branch while one of the owner's changes sat in such a copy. The worklog said "left out" and the launch message did not, and 87 dollars went before he asked why his change had no CV written under it. He chose between the two ways that week. Since then a change is made in the pipeline itself, and every test names the commit of the pipeline and the commit of the candidate's file it ran on. Two versions wanted side by side use a worktree, since the repository keeps a text's earlier forms in git and nowhere else in the tree. The lab's README has this in full.

A writer under test has been given a copy of the pipeline's folder at the commit named, in a room outside every repository. What else a room holds has been looked at afresh for each new measure since 10 December. The rooms then held the candidate's earlier application to the same post, with the record of which opening had won. Both arms saw it, so it had cancelled out while the measure was a CV's rank. The framing test asked which openings a writer drafts, and there it decided the result: sixteen writers and about 72 dollars, void. Round 5 showed that it turns on who reads the room as well as on the measure. Its rooms were built to round 4's list, which carried the candidate's private reference file whole. The measure had not changed and the reader had: one test's writers were another company's model. Four short trials ran before that test's session found what the file holds and cut it from those rooms. A room also does not stop a writer's other tools. Writers have opened CVs already sent, the live repository and the web, and at step 7 that was the cause of every CV opening on "I".

Whatever is to change how a CV is written has gone into the pipeline's text or the candidate's file, so that a later run can repeat it. A correction passed to a writer by message could not be repeated, and left two sources that disagreed.

### Choosing and sizing tests

`HYPOTHESES.md` gives each candidate change with its evidence, its cost and what it waits on, and, under "How large a test has to be", the difference a test of a given size can show. Rounds 1 to 3 ran sixteen to thirty-four posts with about ten judges to a CV. Step 7 ran four posts, one writer a post and two judges to a pile; it asked only about loss, and its size was set for that. Round 1's worklog notes that one CV a post shows only an effect near a full rank. Until round 5 nobody had measured how far two CVs of one text differ on one post. Round 5 fixed its lines before any CV, at 0.3 and 0.49 of a place over eight posts, from an earlier round's line and the table then in `HYPOTHESES.md`. Its baseline came to be written twice, and the second set showed the spread: a standard deviation of 0.98 of a place in one seat and 0.85 in the other, so that 0.3 was about one standard error. One test missed its line by 0.04 on the first judging and was inside it on the second. The lines still decided the order of the night as fixed. Each session then held its own claims to two standard errors, stated before its ranks existed. The baseline was the first thing written and its spread the last thing learned. `HYPOTHESES.md` now sizes a test on the measured spread.

The lines of a test, meaning which result brings which decision, have been fixed before the run and kept with the test, in a file named `LINES.md` in later tests. Step 7's are in `round-4/7-cleanup/2026-12-19-cleanup.md`. Lines were redefined after a first return in the framing test and in step 6 of round 4, and those records say so.

Until 10 December the manager's seat was ranked first because the earlier tests had done so. In the framing test it took twenty-seven minutes and most of that wave's cost while the owner waited past midnight, and decided nothing. The screener's seat separated the openings. His remark then: "Screener optimisation is meaningful, per common sense." Since then the screener's seat has been ranked first, and the manager's where a result called for it.

Rank hardly registers a CV's form. Across 523 replies in round 4 no judge or reader raised the overuse of "I" that the owner saw on first reading. Since 19 December a change of form has been read by form counts and by a person, with rank kept as the check that nothing was lost.

The owner has said at different times how he would order several tests. Each was said of the case then in hand, and they are given here in his words.

- On which test comes first, 19 December: "there usually exists tests that are low cost, that clarifies the map".
- On the same day, of a plan that tested the pipeline's last phase first: "usually the front elements of pipeline gets tested before the rear as the shape changes by the front."
- On where to look next, 27 November: "Not every dimension can be explored, but as any living creature, the direction that already showed signs of improvement should be explored first. Or whatever your reason you come up with that you think is reasonable to explore a certain area with a potential gain."
- On nine framings waiting to be tested, 26 November: "You have to choose to test multiple framing at the same time by grouping them. Otherwise, there will be too many numbers of tests."
- On repeats, 29 November: "I think one setting, one control is the best configuration. Because if it improved significantly, we may not have to do a second round to test if it's noise."

A budget has been set for each round or test before it ran: a hundred dollars a test in late November, and figures between twenty and a hundred and twenty for the tests of December. Dollars in the records are at API prices. The share of the account's weekly allowance has mattered as much. On three days in late November the allowance ran out mid-run; no price had been taken against it before the number of writers was raised.

### How the owner takes part

He sets or accepts what a round is for, its budget and its close. Before leaving a run he has asked for a plan short enough to accept in one reading. Between that and the result the choices have been the session's: made, recorded with their reasons, and reported at the end. A fork has reached him where it carried a cost only he could weigh, with what each side cost.

Some things have come from him and from nowhere else: what a round is for; the gain worth having and the loss that could be borne; the budget; which reader a result is for; what a step of the pipeline was made to do; whether a sentence of its text was ever his; the facts of his own life; how a CV reads to a person; when he would be away; and which session held which part of the work. He has given them when he set the work or when he saw the need.

He has not read the CVs in the ordinary course of a round. Of drafts said to be waiting for him in round 1: "I'm not going to read them." Where his reading was wanted, it was for CVs that had passed the counts, with the question he was to read for.

His remarks on an output are his way of pointing at a fault in it: "When I make a comment Sometimes the comment is only to indicate there is a problem."

Facts about the candidate are in the candidate's file, with his earlier answers.

He has asked that a report open with the answer the test was run for: the yes, the no, or the decision. He has asked for his own words for things, and not the session's labels.

### Records

What a round learns about the pipeline is kept in this lab: the worklog, the results with posts named by role, the roadmap. What a round works on is kept in the outside folder: the posts, the CVs, the rooms, the judges' replies and any script that names a post, with `KEY.md` mapping role names to posts and listing the tools. The lab's README draws the line, and gives the reason: the outside material names people and employers, and this repository is public.

A round has one folder. Round 4's has an index and a folder for each step, with the same names in the outside folder, after its earlier test folders were found numbered differently from the tests in the record.

Round 1's worklog was first kept in the order of the work, with addenda. The owner asked for it as the experiment and its result, as if done in one sitting, "Because session log will be lost, but document stays." A later session reads the record and not the path that led to it. Records since have also said what was planned and not run, and who decided that, so that a reader can tell what a session chose from what a test showed.

A round's state is kept in the round's files. Of session memory he said on 4 December: "The problem with memory is nobody remembers to delete them."

A cost has been measured from the runs' own records with the tools `KEY.md` lists, since a writer's own figure leaves out the processes it starts.

On 19 December the owner approved a plan at two in the morning and slept. Twenty-two minutes later an agent's command, a copy followed by a delete, waited for an approval, and the session waited eight hours and twelve minutes for a notice that could not come. Since then a run he leaves has been carried by one agent that runs a batch and returns once, with the directing session checking on a timer what has been written to disk.

Reading and counting that come before a round's own work have gone to subagents, so that the directing session's context lasts the round. He has said he prefers a round shaped to end within one session's context.

## Part 2. Where sessions went on blindly

A study of 22 December 2026 read the transcripts of twenty-nine sessions that directed the series from 24 November and found about four hundred places where the owner stepped in. Where the reading could tell, about two in three were within the session's own reach, about one in five needed something only he had, and the rest were part each. The study's record, with each case's session and place in the transcript, is in the outside folder under `intervention-study-2026-12-22/`.

The cases told in Part 1 came of something not written down. These are of another kind. At least one in nine of his interventions repeated a correction he had already given, and most of those corrections were by then written as a rule the session held. The rule was on file, and the session did not see that it stood in the case the rule was for.

### His words were changed on the way

**A remark that became a ruling.** A remark of his about one figure on one draft reached a session through another as "his ruling" that a fact goes on a CV only where the post's own words make it matter. The session made it stricter three times and enforced it on twenty-two CVs. Judges kept naming the removed facts as losses. His words when he saw it: "I never give such guidance."

**Seven remarks, seven rules.** On 28 November a session set an agent to write seven of his remarks on drafts into the pipeline as seven rules. Asked, it judged that none of the seven needed one. On 19 December the pipeline was found to start seventeen judges for a CV where he had asked for two; each need had been met with a new agent. In round 5 his hypothesis that the writer decide the opening's form twice was built as two turns of their own, with a change to the program, a rule and a check to support them. His one condition had been that the two askings come separately and the first not reveal the second, and a clause in each of two messages the writer already gets would have met it. His words: "every user requirement converted into a unit of something rather than optimizing the exist. This experiment has failed because I never intended to be a turn."

**Rules he never gave.** Sentences that earlier sessions wrote were read later as his design: an opening in "the candidate's own account" that every writer had to draft, and a rule that every statement in the text names the case it came from. He found them by their wording: "Every time when I see every, always, none, and never. I know AI has hardened some thing that I said."

**A permission taken as an order.** On 18 December he wrote that a session could reword sentences in the candidate's file. It reworded three and pushed them, having just measured that they were too few to matter. After the revert it treated the tool as forbidden. The same swing to the opposite after a correction shows on 28 November and 19 December.

**The session's framing in an agent's prompt.** A judge was told what the employer cared about, and its verdicts moved to match. Readers were asked to judge a post "in place of a CV", and their complaints about that were reported as findings. A remark made to the session as author went into the writer's text.

### Work was handed back to him

**Waiting on his word.** On 4 December a night's ranking was held for hours for his typed permission, on one session's caution and a reading of a message he had since changed. On 27 November a session listed ten things as his to decide; by its own count two were. Its words: "After getting the night wrong I stopped deriving choices from the goal and started asking permission for each one. It protected me, not the work."

**Questions already answered.** In late November twenty-eight questions about the candidate waited for him. Fourteen were answered wholly or in part in his own earlier words. A day earlier he had answered one such question for what he counted as the fifth time.

**In this workbook.** Its first form, of 22 December, was written as a list of things to ask him and a form to fill, and its author then put two of those questions to him, citing the workbook.

### The report could not be read

**The homework first.** In early December a test had passed all its lines and the report was a table ending "closing round 2 is your decision". His answer: "It's midnight. I don't need to see the homework." The fault was written up that day. The same was said to the next session on the 7th, and again on the 18th.

**The session's labels.** "Left open" stood for work not done. "Page" stood for a CV and was read as a CV of six pages. "First person" stood for his complaint about the word "I". A row labelled "Candidate file: facts lost" stood for the check that restored them.

**Done, against the session's own list.** Round 1 was reported done several times and each time more work followed. For two days its hypothesis was reported as in the pipeline's text after it had been taken out; no session had read the text for it. What a session had cut for cost was recorded as the outcome of a rule, and he had to ask who had decided.

**The path in place of the result.** He asked for round 1's record as one experiment, and not as the order of the work, several times in each of the round's three sessions before it held.

### What was in hand was not read

**Twelve changes of claim.** A checker reported twelve changes of claim in rewritten CVs, and a decision was built for him on them. Read where they stood they were rewordings. Two conflicts of dates and a question about mail handling, each put to him as his to settle, dissolved the same way on opening the file.

**A figure firmer than its source.** On 4 December 320 judges were started on a quoted cost of about 30 dollars. The judges already returned showed the true figure, about a hundred. In round 5 the directing session told the owner three things in one evening that its own sessions' measurements then corrected: the direction of an effect nobody had yet measured, a mean over four piles given as the agreement of two judges, and a count made by adding three figures with different bases. He was reading results at the keyboard each time.

**A size carried forward.** Round 5 ranked with sixteen judges a CV, two seats by four piles by two judges, because round 4's last step had. What each factor bought was looked at only when the owner asked, at the end, whether all of them were doing work. The replies already on disk answered: a second judge on a pile moved a CV's mean rank by 0.14 of a place, and two piles in place of four moved a test's mean by 0.13. A size had been taken from the test before in the same way on 28 November, 10 December and 16 December.

**Counted, not read.** In the framing test the pilot's two writers drafted the same three openings. It was reported as an early sign, fourteen more writers were started, and each return was counted in until all had come.

**A test bought where the answer was on disk.** Round 4 tested how a CV's room is divided, at about 460 dollars. The session's own count had 48 per cent of the CV's bullets written in the first person, against 1 to 4 per cent on other people's CVs, and it set that outside the round. He read the result: "Both kept saying 'I built'." By the session's account about half the money went on what CVs already written could have shown. On 19 December every CV of a rewritten text opened on "I", and a paid draft was proposed for each suspected sentence. He answered: "you should reduce the tests and increase the kind of tests." Two of the writers, asked what they had relied on, named the CVs already sent that they could open.

**Measures dropped with the run.** On 18 December a test was stopped a run early, and with it went the readers the plan had placed on the last run. He pointed it out, and four hours later the round was offered for closing with the same readers not run.

### The session's own conduct of the run

**Woken at every return.** Sessions started readers and writers one by one and replied at each return that some were in. He said so on 18 December, and the session noted it. On the 19th it happened again and he said it three times.

**The session's own context.** His standing word for handing work to subagents was given three times in one session on 3 December. On 19 December a session read a study, two worklogs and the scripts itself before its main work and used twice the context he had allowed; he rewound it. Another passed work to a predecessor that was 96 per cent full.

This part has been kept to cases that cost a run or a night and could come again in another round. Seven of his remarks once became seven rules, which is why a remark of his on one output has not been made a case here by itself.
