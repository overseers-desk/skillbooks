# construction-module-against-inhuman-builds

This folder holds the tests of prose-stethoscope's `construction` module, which hears sentences built as no person builds them. It also holds the candidates tried for the same hearing before it: `inhuman`, `faults-inhuman` and `officialese`. A fourth candidate, `tenor`, was tried for a different fault, a line pitched wrongly for who the reader is to the writer. Construction ships as `skills/prose-stethoscope/construction.md`. The other candidates did not ship and stay in `candidates/`, and the shipped `stethoscope.py` runs any of them from its path. The folder's first name was voice-into-stethoscope.

On 4 December 2026 the owner ruled that speak-like and this-guy-aint come to depend on prose-stethoscope and keep no list of faults of their own. Inhuman and tenor take the part of those lists that no score of prose-stethoscope asks about. Inhuman takes this-guy-aint's officialese, a sentence built as no person builds one. Tenor takes its secretary, a line pitched wrongly for who the reader is to the writer. The design behind them was settled that day in a page that is not in this repository and is not public. What an evaluation needs from it is in these files: the criteria, and which score should hear each leak of the test email.

The test email is from issue #170 of this repository (overseers-desk/skillbooks). An AI agent drafted it for its sender, who held it and sent a version of his own. The issue lists nine leaks in the draft in an answer key at its foot, a table of what the AI wrote, what the human sent and why the AI's form leaks.

## The files

- `candidates/inhuman.md` asks `inhuman` alone, in the frame of the skill's one-score questions. It scores a sentence built as no person builds one: an action with nobody doing it, a clause standing where a person would stand, a filename where the thing itself belongs.
- `candidates/faults-inhuman.md` is faults' question rewritten as a whole with `inhuman` as its sixth score. The five shipped criteria keep their wording. Inhuman's criterion, the sixth, leaves a line shaped as a saying to glib. In the rest of the question only the counts change.
- `candidates/tenor.md` asks three scores in one question, each scored apart. `distance` hears a line that assumes more or less closeness than there is. `power` hears a line that speaks down or up where the writer has no such standing. `imposition` hears an ask made without the care it calls for. The module needs the fact `relation`, a sentence saying who the reader is to the writer, and stops without it.
- `texts/170-draft.md` is the email as the AI agent drafted it, and `texts/170-sent.md` is the email as its sender sent it. The signature line is dropped from each.

## The texts' front matter

The lines follow the texts of `../2026-11-reader-stumble-scores/`, whose README describes them under Layout. `reader` is the reader line, and `relation` is tenor's fact. `role` says what the text is. A `flag` line is a place where a score should reach 4, and a `quiet` line is a place where none should. Each names its scores, its sentences and what is there. `[owner]` marks a change the owner made in the email he sent.

Two things differ from that lab. Sentences are named as `stethoscope.py`'s table names them, as paragraph.sentence, counted by its `units` and `SPLIT`. A flag carries `any` where the design names no score for its leak.

The draft carries one flag for each of the nine leaks in the issue's answer key, quoting the line and what was sent in its place. The design expects inhuman, tenor's three scores and flow's long-dependency between them to flag all nine, and it names the score for seven. The flag for the filenames and the flag for the list's heading share sentences 5.1 to 9.1, so a row's reason tells which of the two it hears. The email as sent should be quiet throughout for inhuman and tenor. So should the three lines of the draft that it keeps word for word, among them the agentless "The notifier patch is withdrawn."

## Running a candidate

`stethoscope.py` reads front matter as text, so strip it first. From the repository's root, with `<dir>` a new folder the readers can write in:

```
sed '1,/^---$/d' labs/prose-stethoscope/2026-12-construction-module-against-inhuman-builds/texts/170-draft.md > <scratch>/draft.md
python3 skills/prose-stethoscope/stethoscope.py <scratch>/draft.md --prompts <dir> --reader "<the text's reader line>" --modules <path to candidate> [--fact relation="..."]
```

- Flow and faults run by default, and a candidate runs after them. A minus leaves faults out, as in `--modules -faults,<path>`.
- `faults-inhuman.md` runs beside the shipped faults unless faults is left out, so name it with `-faults`. Its `runs: by-default` line takes effect only when the file sits beside the script as `faults.md`.
- `tenor.md` takes `--fact relation="..."`, the text's `relation` line. Without it the script stops and names the fact.

The readers then answer the prompts, and `--replies <dir>` prints the table, as the skill's `SKILL.md` describes. A candidate's column is headed by its file's name, as in `faults-inhuman:total,defensive,glib,explained-to,shouted,inhuman`.

### The bench

`private/` holds the texts the results below were read on, and git ignores it. They were copied from the job-application method's round 2:

- the method's sixteen CVs (`r2-NN`);
- the eight CVs by other people (`pool-NN`);
- December's nineteen CV versions (`dec-NN`), with the key to their findings;
- the eight lists of issue #232's questions (`q232-*`), with their key;
- the owner's marks on nineteen sentences.

`private/runs/` keeps the prompts and replies of the runs reported here. A clone without `private/` can read the results but cannot repeat the runs.

`bench/` is committed and holds:

- `texts.tsv` gives each private text's set, reader (a key into `readers.tsv`) and SHA-256.
- `readers.tsv` holds the reader lines.
- `targets.tsv` holds the sentences scored by hand, with the session's scores.
- `marks.tsv` holds the owner's verdicts, by sentence. Both tables keep a checksum of each sentence, so `score.py` warns when a change to the skill's split puts another sentence at a recorded number.

From the repository's root:

```
python3 labs/prose-stethoscope/2026-12-construction-module-against-inhuman-builds/bench/run.py <candidate.md> <out> --sets targets,marks,pool,dec,q232,email [--runs 2]
python3 labs/prose-stethoscope/2026-12-construction-module-against-inhuman-builds/bench/score.py <out> [--flags]
```

`run.py` refuses a text whose checksum differs from the one recorded, and an `<out>` that is not empty, so each wording gets a folder of its own. It writes each text's prompts with flow first and faults left out, as the results below were run; `--faults` puts faults between flow and the candidate. It prints one line for each reader. Each line is answered by one `stethoscope-reader` agent, which is sent the line's next path after each `done`, as the skill's step 4 says.

`score.py` prints, for whatever has replies:

- the targets, against the session's scores;
- the owner's marks;
- December's findings;
- issue #232's questions as shown, against their rewrites;
- flags a text-run for each set, split by score.

## What the evaluation decides

- Whether inhuman and tenor hear what they are for. The nine leaks should be flagged in the draft, and the email as sent should stay quiet. Issue #232 gives a second test of the same kind: 355 questions that the owner reads mostly as inhuman, each with a plain rewrite, in a file linked from the issue and not copied here.
- Whether inhuman can share faults' question. `../2026-11-how-many-scores/README.md` gives the rule under "Second rule for tests 3, 5 and 6". The shared question fails if one of the five scores falls past its spread between runs, and by at least a third, on flags a run or on objections met, or rises so on kept lines scored. Inhuman would then be asked as a further question of faults, from `inhuman.md`.
- Whether inhuman stays quiet on CVs that people other than the owner wrote. Inside faults it reaches every CV by default, and a CV's fragments and passives are where it may fire without cause. The reader-stumble-scores lab ran each of its scores on four such CVs, which stay private.
- Whether tenor's three scores hear three things. Two that flag the same lines for the same reason are one score, and the owner decides before fewer than three ship.

## Results

Run on 4 December 2026, each candidate asked alone. No person has judged a sentence here; where a line below reads a result, the reading is the evaluating session's.

### Who ran it, and on what

The evaluation was made for a job-application method that is kept outside this repository. That method writes a CV and has this skill's readers score it. Until 4 December it also ran two other skills over each CV, speak-like's labelling pass and this-guy-aint's judge, and on that day it stopped. Inhuman is meant to hear what those two heard and this skill did not, so the method's own CVs are among the texts.

- **Wordings.** The candidates changed while the readers ran, so inhuman was run in three wordings that differ by one line: with "Here the construction of a sentence counts. Spelling does not." (commit 0ec1569b), with "Spelling and grammar do not count." (95d62ed8), and with neither (e4cacdb1), which is the wording in this folder. Tenor was run with the sentence on grammar, as first committed (e8f00204), and without it (e4cacdb1). A second candidate for inhuman's place, `candidates/officialese.md` (e944ee44), came after those runs and was run on the same texts; it has its own section below.
- **The two emails** of this folder, three runs of each wording.
- **Issue #232's questions.** The issue's file holds 355 decision cards, each with its question as shown to the owner and a plain rewrite of it. 120 cards were drawn by seed. Each stands once as shown and once as its rewrite, mixed half and half in eight texts of thirty, so no text holds a card twice. Two runs of each text give 240 readings of the questions as shown and 240 of the rewrites.
- **Eight CVs by other people**, drawn by seed from thirty that the method's own tests use. Four runs with the sentence on grammar, four with neither, two with the line on construction.
- **The method's sixteen CVs** of 4 December, written without the other two skills. Two runs of each wording.
- **Nineteen CVs of December.** That month the other two skills made findings on the method's CVs. Twenty of them, of the kind this-guy-aint calls officialese, sat on sentences this skill's readers had not flagged, and had been put to two blind checkers, a GPT model and a Sonnet, each asked whether the finding's claim was true of its sentence. Both said yes of seventeen. The twenty sit in nineteen CVs. Two runs, the wording in this folder only.
- **Readers.** The skill's `stethoscope-reader` agent on Opus, one question a reader. 416 prompts: 210 for inhuman's three wordings on the first four sets, 32 for the further runs on the other people's CVs, 38 for December's CVs, 12 for tenor and 124 for officialese. The readers cost 29.69 dollars, and the agents that launched them, with two that read this page cold, 7.26. Asked beforehand what it held besides its prompt, a reader named no git status, no commit message and no person, so nothing of the session that launched it reached a reader.
- A file written before the first call says what would count. It, the prompts and the replies are kept with the CVs, which are private, outside this repository; the CVs' results are given here as counts.

A flag is a score of 4 or more. An expectation of a text's front matter is met when a score it names flags one of its sentences in more than half the runs.

### Inhuman, the wording in this folder

| Text | Result |
|---|---|
| The draft, 3 runs: 3.1, "Re-reviewing my own set after sending it is what triggered the hold" | flagged in 3 of 3 |
| The draft: a filename where the thing belongs, 5.1 to 10.1 | flagged in 0 of 3, and in 0 of the 9 runs of the three wordings |
| The draft: the two `any` flags, 3.2 and 4.1 to 9.1 | flagged in 0 of 3 |
| The draft's quiet lines | 11.1, "The notifier patch is withdrawn.", flagged in 2 of 3 (4, 3, 4) |
| The email as sent, 3 runs | not quiet: "The notifier patch is withdrawn." scores 5, 4, 4, and "I had to admit I don't know what … mean either; they first arrived with checkin …" 5, 5, 6. It draws 2.00 flags a run, and the draft 2.33 |
| Issue #232 | the questions as shown are flagged in 104 of 240 readings (43%), their rewrites in 9 of 240 (4%) |
| Eight CVs by other people, 4 runs | 2.53 flags a run a CV, one CV at 7.0; 3.63 for each thousand words |
| The method's sixteen CVs, 2 runs | 3.47 flags a run a CV; 3.86 for each thousand words |
| December's seventeen findings that both checkers upheld | flagged in both runs 7, in one run 3, in neither 7. A sentence of those CVs taken at random is flagged in 10.2% of its runs |

- **What it flags.** On the method's sixteen CVs it raises 111 flags over the two runs, on 69 sentences. 81 of the 111 give as their reason that nobody is doing the action, or name a passive. About six of the 69 are a CV's own form, a bold label or a subjectless fragment. On the CVs by other people the reasons are of the same kind: a duty stated with nobody acting, a passive in a thesis abstract, a result stated as a noun. On one of those CVs they fall on a footer the PDF extraction left in the text.
- **Issue #232.** The questions come from one business's product studies. It flags the ones in the studies' own terms ("Which surface does this offering own the demand on") and passes the ones written in a buyer's voice ("Am I the kind of person you do this for, and do you do it for people like the ones I am arranging it for?"). The issue lists a question in that voice among its six examples of what the owner reads as inhuman.
- **Against the two skills it is to stand in for.** Both were run once more on the method's sixteen CVs for this comparison. speak-like's labelling pass coded 51 lines for a passive, a nominalisation or the like, and inhuman flags 25 of them. this-guy-aint's judge made 11 findings of officialese, and inhuman flags 3. Of those 62, 13 sat on sentences this skill's readers had not flagged when the CVs were written, and inhuman flags 2 of the 13.

### The three wordings

| | With the line on construction | With the sentence on grammar | With neither |
|---|---|---|---|
| The draft, flags a run; sentences flagged in more than half the runs | 2.00; 3.1, 11.1 | 2.33; 3.1, 11.1, 12.1 | 2.33; 3.1, 11.1, 12.1 |
| The email as sent, the same | 0.67; none | 1.33; 11.1 | 2.00; 10.1, 11.1 |
| Issue #232: as shown, rewrites | 40%, 4% | 39%, 4% | 43%, 4% |
| CVs by other people, flags a run a CV | 3.19 over 16 CV-runs | 1.53 over 32 | 2.53 over 32 |
| The method's CVs, flags a run a CV | 3.81 | 3.78 | 3.47 |

The method's CVs and issue #232 score alike under the three. On the CVs by other people the sentence "Spelling and grammar do not count." goes with fewer flags: 49 over 32 CV-runs with it against 81 with neither, and fewer on seven of the eight CVs. Those texts are PDF extractions with broken lines, and some are by writers whose first language is not English. Commit e4cacdb1 took that sentence out of every question on the ground that no run on record showed it changing a score. These runs, finished after that commit, are the first on record to compare a question with the sentence and without it.

### Officialese, the second candidate

`candidates/officialese.md` carries this-guy-aint's officialese entry word for word, its definition, its question ("is the sentence built the way the claimed author would say it out loud?") and its examples, and asks for a score on it. It differs from `stance.md` only in its front matter and its criterion. The December findings above were made by this-guy-aint's judge under this entry.

this-guy-aint's page names issue #170 as the reference case for the entry, and the entry's examples are that email's faults in other words: a filename leading each item, a long parenthetical between two verbs, "which precedes". So the two emails are the text it was written on. The questions, the CVs and December's sentences it had not met.

| | Inhuman | Officialese | Officialese, a flag read at 3 |
|---|---|---|---|
| The draft's flags at 3.1, on the filenames, and the two `any` flags | 1 of the 4 met | 4 met, each in 3 of 3 runs | |
| The draft's quiet lines | one flagged in 2 of 3 | none flagged | one flagged |
| The email as sent, flags a run | 2.00 | 0.00 | 0.33 |
| Issue #232: as shown, rewrites | 43%, 4% | 29%, 0% | 46%, 3% |
| CVs by other people, flags a run a CV; for each thousand words | 2.53; 3.63 | 1.34; 1.93 | 4.91; 7.04 |
| The method's CVs, flags a run a CV; for each thousand words | 3.47; 3.86 | 1.62; 1.81 | 4.88; 5.43 |
| December's seventeen upheld findings: flagged in at least one run, in both | 10, 7 | 4, 2 | 12, 8 |
| A sentence of those CVs taken at random, share of its runs flagged | 10.2% | 2.9% | 11.4% |
| The method's CVs: speak-like's 51 coded lines | 25 | 12 | 26 |
| The method's CVs: this-guy-aint's 11 findings of officialese | 3 | 5 | 7 |
| The 13 of those 62 that this skill's readers had not flagged | 2 | 3 | 5 |

- **Where it is quiet.** The email as sent draws no flag in three runs, no rewrite of issue #232 is flagged in 240 readings, and a CV by another person draws 1.34 flags a run, the highest of the eight at 4.5.
- **What it flags.** On the method's CVs, 33 sentences over the two runs: passives with nobody acting, an aim stated as a noun, relatives of the "through which" kind, and sentences with an abstract subject. This skill's readers had flagged 27 of the 33 for another reason when the CVs were written. On the CVs by other people it flags thesis-abstract passives, "utilize", "subsequently" and stock phrases of management.
- **Against the judge it copies.** The row for December's findings sets a second reading against a first reading's hits, so it needs the judge's own second reading beside it. In December two of this-guy-aint's judges read each CV version, one as a person and one as a member of the reader's trade. Over 668 readings they gave the officialese finding to 0.87 sentences a reading. On the 314 versions both read, each gave it to 35% to 37% of the sentences the other did. Of the twenty blind-checked findings, the other judge reading the same version gave the same sentence the finding in three. Officialese as a score flags four of the twenty in at least one of two readings, 1.76 sentences a reading on those December CVs and 1.62 on the method's sixteen. On the method's sixteen it flags five of the eleven sentences the judge found there in one reading. So against the judge it copies it shows no loss, and flags about twice as many sentences a reading.
- **Its scores for the judge's findings sit at 3.** Twelve of December's seventeen upheld findings score 3 or more in at least one run, and four reach 4. Read at 3 it flags a CV by another person 4.91 times a run.

### Construction, the third candidate

`candidates/construction.md` (8ba9ab00) splits officialese into three scores in one question: agent-demotion, bookish and long-winding. It ran on officialese's texts, by the same readers and runs, 124 prompts.

| | Officialese | Agent-demotion | Bookish | Long-winding | Any of the three |
|---|---|---|---|---|---|
| CVs by other people, flags a run a CV | 1.34 | 3.38 | 1.12 | 4.00 | 6.59 |
| The method's CVs, flags a run a CV | 1.62 | 4.19 | 0.28 | 9.94 | 12.75 |
| The email as sent: flags a run; sentences flagged in more than half the runs | 0.00; none | 0.33; none | 0.00; none | 2.33; two | |
| The draft: sentences flagged in more than half the runs | 3.1, 3.2, 5.1 to 9.1, 12.1 | 3.1 | 12.1 | 3.2, 12.1 | |
| Issue #232: as shown, rewrites | 29%, 0% | 12%, 2% | 3%, 0% | 18%, 1% | |
| December's seventeen upheld findings: flagged in at least one run, in both | 4, 2 | 9, 8 | 1, 1 | 4, 4 | |
| A sentence of those CVs taken at random, share of its runs flagged | 2.9% | 10.2% | 0.2% | 19.4% | |

- **Agent-demotion** flags more of December's findings than officialese, eight of seventeen in both runs, and at the rate inhuman flagged any sentence of those CVs. It leaves the email as sent alone and misses the draft's filenames, whose clause it does not carry.
- **Bookish** is nearly silent: about one flag a CV by another person and one of the seventeen findings.
- **Long-winding** flags six of the seven chained sentences on the method's CVs that long-dependency scored 0 (4 to 7 in both runs). It also flags two sentences of the email as sent in most runs, and about ten sentences on each of the method's CVs.
- No score of the three was asked alone, so whether sharing one question lowered any of them is not measured.

### Tenor

The draft's front matter has five flags that name distance, power or imposition. The result is the same with the sentence on grammar and without it; the scores below are without it, three runs.

- **The draft's five flags.** Four are met by no score in any run: "Here is the corrected set" (2.1), "Marc, your event-loop change …" (11.2), "Kevin, no rush given the travel." (13.1) and "say so and I will rebase and resend" (13.2). The fifth is the admission about the vocabulary, expected at 12.2 for distance. The readers score it for power, 5 in each run, and number it 12.1, counting the clause before the colon as part of it; their reason is that it puts the unclear terms on the maintainer's own checkin, which is not the reason the front matter gives.
- **The email as sent.** Flagged in 3 of 3 runs. "Kevin: I see you are still committing while travelling?" scores 7, 7, 7 for distance and "Take care!" 5, 4, 4, the reasons naming a familiarity a newcomer has not earned. "I had to admit I don't know what … mean either" scores 7, 6, 6 for power.
- **The lines those replaced.** In the draft, "Kevin, no rush given the travel." scores 2, 3, 3 for distance, and "If the tip has moved by the time you get to these, say so and I will rebase and resend." scores 2, 3, 3 for imposition.
- **The three scores.** Imposition flags nothing in either email. In the email as sent, distance raises 7 flags over the three runs and power 4, and 2 of them are the same sentence in the same run.

The readers pass the lines the AI wrote and flag the lines the sender wrote in their place.

### What it settles

- **Whether they hear what they are for.** Inhuman hears a sentence in which nobody does the action. That covers the flag at 3.1, the questions of issue #232 written in the studies' terms, and ten of December's seventeen upheld findings in at least one run. It does not tell such a sentence by a machine from one by a person: it flags the sender's own "The notifier patch is withdrawn." in the email he sent, and its clause on a filename draws nothing. Officialese hears all four of the draft's flags and leaves the email as sent alone, on the text it was written from. On the CVs it does what the judge it copies did: it finds as many of the judge's December findings as the judge's own second reading found, and flags about twice as many sentences a reading. Tenor does not hear what it was written for on this pair of texts.
- **CVs that people wrote.** Inhuman is not quiet on them. Officialese is, at 1.34 flags a run a CV. For its length a CV by another person draws as many flags as one of the method's under either score.
- **Sharing faults' question.** Not run for either. By a line fixed before the first call it was to be run only on a wording that first met its expectations on the two emails. Inhuman flags a line the draft keeps and two sentences of the email as sent. Officialese meets them, and has no file that puts it into faults' question; its criterion alone is longer than faults' five together.
- **Tenor's three scores.** Not reached, since four of the five flags are heard by none of them.
- **What is left to decide.** Which of the two takes the place. No CV has been written with either score in the method's readings.

### Construction, two scores (skillbooks 52a70dc4)

`candidates/construction.md` asks agent-demotion and long-winding in one question, long-winding worded from the owner's definition and tuned on his 19 marked sentences. Run by the skill's reader agent on Opus on the texts above and on the 19 sentences, 127 prompts.

| | Officialese | Agent-demotion | Long-winding |
|---|---|---|---|
| Owner's 11 machine-written sentences, flagged in most runs | 8 | 5 | 5 (all four he called too long, and one more) |
| Owner's 8 passed sentences, flagged in most runs | 3 | 1 | 0 |
| The email as sent, flags a run | 0.00 | 0.67 | 0.00 |
| Issue #232: as shown, rewrites | 29%, 0% | 13%, 2% | 12%, 0% |
| CVs by other people, flags a run a CV | 1.34 | 3.06 | 4.22 |
| The method's sixteen CVs, flags a run a CV | 1.62 | 4.94 | 6.34 |
| December's seventeen upheld findings, flagged in at least one run | 4 | 9 | 4 |
| A sentence of those CVs taken at random, share of runs flagged | 2.9% | 10.3% | 11.3% |

Between them the two scores flag nine of the owner's eleven machine-written sentences in most runs, where officialese flags eight, and one sentence he passes, where officialese flags three. Long-winding was tuned on those sentences, so that row is not a test of it. On the texts it was not tuned on, the question flags CVs by other people about five times as often as officialese, 7.3 sentences a CV against 1.34, and for their length nearly as often as the method's CVs. Agent-demotion behaves as inhuman did.

So construction does not take officialese's place in the method: on CVs it would add some seven flags a reading, most of them on sentences a person writes.

### Construction asked after flow, each score in another dimension (skillbooks c12926b4)

At c12926b4, `candidates/construction.md` asks agent demotion by officialese's test: whether the author would say the sentence this way out loud. A plain passive, or a thing as the subject in everyday use, scores low. It asks long-winding the way restate asks its score: whether the reader loses the thread and has to go back because of how the sentence is built. It names two builds, a phrase wedged between a verb and its object, and a second sentence's worth after a colon or semicolon that follows a long first part. It names no kind of text.

**What it was set against.** Eleven sentences were drawn from construction's flags at 52a70dc4 on seven of the method's sixteen CVs, named here as `r2-NN` with paragraph.sentence. A session asked whether each reads as machine-written scored them by hand. On 4 December the owner, shown that scoring beside the readers', said the session's was the better in every case. Six of the eleven are his marked sentences or near copies, which the session had read before scoring. The session's scores, agent demotion then long-winding, and this wording's in two runs:

| Sentence | Session | This wording, two runs |
|---|---|---|
| r2-38 11.2 | 7, 1 | 5, 0; 6, 2 |
| r2-24 14.1 | 3, 0 | 3, 0; 3, 0 |
| r2-09 17.2 | 2, 0 | 3, 0; 4, 1 |
| r2-40 17.1 | 5, 0 | 5, 0; 4, 0 |
| r2-23 22.3 | 5, 0 | 3, 0; 4, 0 |
| r2-35 2.2 | 1, 6 | 0, 4; 0, 3 |
| r2-35 23.1 | 1, 7 | 0, 5; 1, 5 |
| r2-24 26.1 | 1, 3 | 2, 5; 0, 4 |
| r2-05 30.1 | 1, 2 | 0, 4; 0, 4 |
| r2-24 21.2, one sentence that the script cuts at its colon | 2, 6 | 1, 6; 0, 6 |
| r2-38 16.1 with the first sentence of 16.2 | 1, 3 | 0, 3; 0, 4 |

The session's 5 for r2-23 22.3 was for a person's wording that leaves out who issued the tickets, not for how the sentence is built. The count of targets met below takes the 5 as it stands.

**How it was run.** Each reader answered flow's two questions and then construction, with faults left out. On three of the CVs a reader was also asked faults between flow and construction. It gave construction 10.7 flags a run, against 11.5 without. The sentences it flagged overlapped those of a run without faults as much as two runs without faults overlap each other.

**The wordings tried**, each on the same seven CVs. Each of the eleven sentences is a target for both scores. A target is met when both scores fall on the session's side of 4 (a flag) in more than half the runs, so a target split between two runs counts as missed.

| Wording | Agent demotion asks | Long-winding asks | Runs | Targets met, of 11 | Flags a CV-run |
|---|---|---|---|---|---|
| 1 | whether the reader feels no person would put it so; an everyday passive scores low | the owner's definition; one thing, or a list of like things, has a reason | 1 | 6 | 8.9 |
| 2 | whether a person in the author's place would have written it differently | the same comparison | 1 | 4 | 9.7 |
| 3 | whether the author would say it this way out loud; a plain passive scores low | whether the reader loses the thread and goes back | 1 | 6 | 12.4 |
| 4 | as 3, and a thing as the subject in everyday use also scores low | as 3 | 2 | 5 | 10.5 |
| 5, c12926b4 | as 4 | as 3, naming the two builds | 2 | 5 | 11.3 |

**Results of c12926b4.**

- **Agent demotion.** It puts r2-38 11.2, r2-24 14.1 and r2-40 17.1 on the session's side of 4 in both runs. The sentence the session put at 2, r2-09 17.2, scores 3 and 4. r2-23 22.3 scores 3 and 4, against the session's 5. Wordings 1 and 2 put r2-24 14.1, a plain passive, at 4; every wording with the test of saying it aloud put it at 3.
- **Long-winding: the session's long targets.** It flags r2-35 23.1 and r2-24 21.2 in both runs. It flags r2-35 2.2 in one run of two. No earlier wording flagged r2-35 2.2 above 3, and flow's long-dependency scored it 2 at most in all eight runs of flow on r2-35 across the five wordings.
- **Long-winding: the session's short targets.** It also flags r2-05 30.1 and r2-24 26.1 in both runs, which the session scored 2 and 3.
- **The owner's nineteen sentences.** These are two runs on seven CVs and one run on the other four. It flags 9 of his 11 machine-written sentences in every run, and r2-35 2.2 in one. It flags three of his eight passes, two of them for long-winding (r2-29 20.2 and 25.1). Officialese flagged 8 and 3; construction at 52a70dc4, tuned on these sentences, 9 and 1.
- **CVs by other people.** In one run on the eight, against four runs for the candidates above, agent demotion raises 1.4 flags a CV and long-winding 3.4. Most of long-winding's flags fall on stretches where the PDF extraction lost the stops. Officialese raised 1.34 flags a CV, and construction at 52a70dc4 raised 7.3.
- **The email as sent.** In one run it flags one sentence on both scores, 11.1, the sender's own admission (5, 5). Officialese raised no flag there in three runs, and construction at 52a70dc4 raised 0.67 a run.
- **December's findings and issue #232**, one run each. Of December's seventeen upheld findings it flags five, four for agent demotion and one for long-winding. Officialese flagged four of them in at least one of two runs, and construction at 52a70dc4 nine. One of the five is a sentence on how many wallets used products "built under my leadership", the kind of sentence the owner passed on r2-38 16.2. On issue #232 it flags the questions as shown in 38 of 120 card-runs (32%) and their plain rewrites in 2 (2%); officialese flagged 29% and 0%.
- **Not run.** The method's other five CVs were not read with this wording.

**What it settles.** Agent demotion asked by the test of saying it aloud scores as the session did. On CVs by other people, December's findings and issue #232 its flags come about as often as officialese's. Long-winding does not score as the session did. In five wordings the readers put long sentences that read straight through one to two points above the session, at or just past the cut-off. It flags long sentences people write: two of the owner's passes and a sentence of the email he sent. The session scored r2-35 2.2 at 6 after reading the owner's "drags too long" on it. No reader in five wordings scored that sentence above 4.

**Long-winding read at 5.** The owner judged long-winding's scores about a point high: the scores as they stand forgivable, and a point less right. So `candidates/construction.md` sets that score's cut-off at 5 with a `cut-off:` line. `stethoscope.py` reads the line from skillbooks 70271a81 on, and `bench/score.py` reads it too. Read again at 5, the same replies give:

- **The session's targets:** 7 of 11 met, against 5 at 4.
- **The owner's sentences:** 8 of his 11 machine-written ones flagged in every run and one in some, against 9 and 1. 2 of his 8 passes flagged, against 3.
- **December's upheld findings:** 4 of 17 flagged.
- **Issue #232:** the questions as shown flagged in 25% of card-runs, their rewrites in 2%.
- **Long-winding flags a CV-run:** 1.5 on the CVs by other people and 4.1 on the method's.

Two sentences stay flagged: the owner's pass r2-29 20.2 and the email's 11.1. r2-35 2.2, the sentence the owner called "drags too long", is no longer flagged in either run. The owner accepts both disagreements at 5.

This wording ships as the skill's module `construction`, in `skills/prose-stethoscope/construction.md`. A later wording is tested on the bench under a name of its own.
