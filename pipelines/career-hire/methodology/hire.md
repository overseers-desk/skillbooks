# HIRE — writing a candidacy

Version 0.5.8

HIRE is a pipeline that writes the document putting one candidate forward for one post: a CV, and the written answers that travel with it. It starts from a post already judged worth answering. The first act of a run is to open the post's page, and a post found closed gets no document. This text is for whoever runs it. The agents who do its jobs do not read it: each works from the input in its own folder under `confinement/`, and is given that and nothing else. Paths are from the pipeline's folder.

The name gives the four things a run settles. H, the hirer: who reads the document and what they lack. I, the inventory: what is true of the candidate and may be said. R, the reframing: each fact written as the answer to a question this reader has. E, the employer's eye: how readers who are not the writer take the document. The writer does the first three; the runner puts the document before the readers of the fourth.

## The jobs

| Job | Input | Hands back |
|---|---|---|
| The writer, one agent kept through the run and given a step at a time | `confinement/writer/` | `brief.md`, the approaches, `selection.md`, each version of the document, its entries in `examine.md` and the register |
| A judge choosing between two versions | `confinement/judge-choice/` | a choice, and what the loser does better |
| A judge commenting on a version | `confinement/judge-comments/` | what should be different on it |
| The common-sense reader, one of the judges that chose, continued | `confinement/common-sense-reader/` | what the employer needs, and where the draft shows it |
| The sentence readers, through the prose-stethoscope skill | `confinement/sentence-readers/` | a score for each sentence on each question |
| The relay, in a run a program drives: it starts and continues the other agents as the program says | `confinement/relay/` | nothing of its own |

Each folder's `handed.md` lists what the job is given. Build an agent's working place from that list, so that the agent can reach what is on it and nothing else of the pipeline or of the candidate's repository. Judges and readers are fresh agents each time, but for the common-sense reader: start the kind of agent that is handed a file to read and a place to answer. `bin/examine.py step <n>` does each step's work outside the writer: it writes the agents' inputs, names each agent due to be started or sent its next input, tallies their replies, saves each command and its output, and once every reply is in begins the next version of the document and prints the writer's next step with its brackets filled; run it again as it says. A version is begun by `bin/examine.py version`: the document moves to `superseded/` with its PDF, and a copy of it takes the name the clock gives, for the writer to work on. Neither command starts an agent.

**Who writes.** The writer is a Claude agent, or a Codex model where the batch's settings name one as `writer_model`. The judges, the readers and the relay are Claude agents either way, so a run with a Codex writer spends two accounts: the one Codex is signed in on for the writing, and Claude's for the rest. `bin/examine.py next` hands such a writer its steps and reads its replies; the relay does not start it. What its room holds goes to another company, so `withheld` in the settings lists the entries about the candidate that are left out of it. A candidate has read `gpt-6.3-astra` beside Claude and found it comparable or better; `gpt-6.2-sol` lost to Claude before every judge. The closing comment of a document names the model that wrote it.

Many posts are run by `bin/batch.py`, which takes a queue of posts, runs several at a time and needs nobody to run each: for each post it builds the working places, and a relay does what `bin/examine.py next` prints, one instruction at a time, until the run ends. The program makes every decision of the order below, and waits on the files a step leaves and never on an agent's word. An agent whose turn an API error ended is given its step again after a pause, since the error's message is no answer. At a usage limit of either account no new run starts until it resets, and the batch ends where that is more than a day away. Where errors keep ending the same step, the run is cut off and the post is started again from step 1. The header of `bin/batch.py` defines the queue, settings and status file. With `working_directory` set, the run reads the registry, listing and earlier applications from disk and places its application there. The candidate and style still come from the selected commit.

## The order of a run

1. The writer writes `brief.md` (step 1 of its `turns.md`). It then sets out three approaches (step 2). A requirement of the employer's that speaks against sending is noted in the brief and does not end the run; whoever asked for the document is told of it with the document.
2. Judges choose among the approaches, each given as its top over the body outline the three share, without the writer's note on what it argues. Each pair goes to two judges, one of each wording, in opposite orders: `bin/examine.py judges` writes a pair's four inputs, of which `a-XY` and `b-YX` are answered first, and `tally` reads the replies present. Where the two agree, the pair is decided. Where they differ, the other two are answered. A pair still level shows no preference, the judges having followed the order (`cases/faults/judges-whose-verdict-followed-the-model-or-the-order.md`); take either forward and say so. The winner of a pair meets the next approach. A score given to one text alone moves from run to run, so a choice is always between two.
3. The writer is told the choice and pointed at the judges' replies, each with the approaches it calls Version 1 and Version 2, and writes the first full draft (step 3). Nobody sums the replies up for it.
4. The sentence readers read the first draft, and so does the common-sense reader, who is the first judge of the last pair and is continued. The draft is also compared by script (`bin/examine.py compare`) with what the candidate has already sent the same employer or recruiter, since a reader holding both reads a sentence found twice as a template (`cases/faults/sentences-shared-between-documents-of-one-search.md`). The writer is given the reports and any shared sentences, and makes the second version (step 4).
5. One judge comments on the second version (`bin/examine.py comments`): a fresh agent, since one that has read an earlier version comments on what changed and leaves out what it said before. The writer is given the comments, and any sentence still shared, makes the third version, and checks its claims against their sources (step 5), quoting the source's words beside the document's in `examine/claims.md`.
6. The sentence readers read the third version. The program looks up the words `examine/claims.md` quotes in the writer's working place (`--sources`), which shows a misquotation and does not show whether the words support the claim. The writer is given the reports, any sentence still shared and any quoted words not found, and makes the fourth version (step 6).

The fourth version is the document sent, and the run stops there at the latest. `bin/examine.py finish` ends the run. It puts the candidate's page style at the top where the writer left it out, and typesets the document; where that fails, it prints what to send the writer (step 7 of its `turns.md`). It then writes into the document which version of HIRE and of prose-stethoscope made it, and which model wrote it, as an HTML comment that readers' copies and the PDF leave out. A document that has stopped is not thereby right: the writer's last entry in `examine.md` says what remains, and whoever asked for the document is given that account in ten lines or fewer.

## Running the readers and judges

- **The sentence readers.** Run prose-stethoscope on a copy of the version with template markup replaced by the words a reader sees (`bin/examine.py copy`), with every module the skill lists for a CV, the brief's four sentences, and `confinement/sentence-readers/grain.md`. One run for each reading; the writer does not cut a line on one report alone. `bin/examine.py readers` summarises the table.
- **The common-sense reader** says in one sentence what the applicant works on. Where it cannot, the draft's opening lists a career and does not say what the candidate does (`cases/faults/an-opening-that-indexes-the-career.md`), and the writer is told so with its report.
- **One model judges every comparison in a search**, named in `examine.md`: two models can reverse each other on a pair, and three agreeing are still one opinion.
- **A judge's input holds the advertisement and the versions, as the program writes it, and nothing of anyone's view of the reader.** A judge told what the reader values will value it (`cases/faults/judges-briefed-with-the-writers-own-inference.md`).
- **Judges do not hear dryness**, and they prefer the advertisement's own words and the cadence of machine-written prose (`cases/faults/machine-cadence-in-a-personal-document.md`). What they ask for is passed to the writer as it was said, and the writer weighs it.
- **A version in another language** is read by readers of that language; a translation of a text that has been read has not.

Every reader's and judge's input and reply is saved in the application's `examine/`, with each command and its output. An agent leaves no file of its own, so whoever ran it saves both. Nothing else of an agent's session belongs in the folder: what the writer fetched or tried out lies on its bench, a folder outside the application's, and is not filed.

A task is done when the act that finishes it has been done and seen: the file built and opened, the commit pushed, the open item closed or handed to the candidate by name (`cases/faults/a-task-reported-done-without-the-act-that-finishes-it.md`).

## Above the single application

A candidate applies to a hundred posts or more in one search and does not sit with each, so three files live above the application, in the candidate's own repository. `specs/` gives their form, and `candidate-file.md` beside this file says how the first is filled.

- **The candidate file** holds what is true of the candidate and what the candidate allows to be said, with defaults for where the record is silent, so that an application does not have to ask. It does not say how a document is to be worded or ordered.
- **The provenance file** records each time the candidate said something an entry rests on, because an agent writing up what a candidate said hardens it: "I don't drink tea" becomes "never buy tea". Whoever writes or changes an entry adds its rows, and checks the entry's degree, extent and certainty against the quote. Nothing else reads it.
- **The assumption register** has a row for each assumption made in any application, about the hirer or, where the candidate file was silent, about the candidate. The candidate reads down it across applications and marks rows agreed or not. A row marked wrong corrects the candidate file, or becomes a standing assumption about that kind of hirer. A default the writer proposed goes into the candidate file's defaults as not yet confirmed, so that the next application makes the same choice.

HIRE writes in these files and in each application's working folder, and nowhere else.

## Written answers beside the CV

A form's questions are answered by the same run. An answer's angle is chosen before it is drafted: from the candidate file where the candidate has given one for that kind of question, otherwise as a registered assumption. Where none is chosen the judges end up choosing it, and nobody decided what the answer argues (`cases/faults/an-answer-drafted-with-no-angle-chosen.md`). A word allowance is a ceiling, and the text ends at the last sentence the reader would miss (`cases/faults/length-set-by-the-allowance.md`).
