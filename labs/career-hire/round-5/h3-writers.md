# Round 5, h3: who writes the CV

**State, 22 December 2026:** the ways of reaching the three writers are built and are being tried on the writer's first two steps, on a post outside the test. No CV has been written.

## The question

Whether a CV ranks better, or as well for less money, when another model writes it. The owner on 22 December: "h3 should be testing 2 codex models and opus 4.8 into matrix for writing", and of the round's order, "the hypothesis that codex does better in writing or in judge or both appear to be the top. because it affects how everything else runs."

| Column | Writer | How it is reached |
|---|---|---|
| Control | Claude Opus 5.5, medium effort | an agent of the agent that runs HIRE (the runner) |
| 1 | gpt-6.2-sol, medium effort | a Codex session, given a message at a time by `bin/writer.py` |
| 2 | gpt-6.1-terra, medium effort | the same |
| 3 | Claude Opus 4.8, medium effort | an agent of the runner, of a type whose definition names the model |

The owner ruled out astra, OpenAI's dearest model, as a writer: "no astra is too expensive, choose another suitable for CV writing". The two Codex models are the directing session's choice. OpenAI's own price page, read on 22 December, gives gpt-6.2-sol at 2 dollars a million tokens in and 10 out, and gpt-6.1-terra at 1 and 5; Opus 5.5 is at 4 and 20, and Opus 4.8 at 5 and 25.

The writer is the only job that changes. The runner, the judges and the sentence readers are the control's, on Opus 5.5. The posts, the rooms and the ranking are the round's.

## How a Codex writer is run

Branch `round-5-h3-writers` adds one file to the pipeline, `bin/writer.py`, and changes none, so it sits on the round's start commit or on h1's version alike. The runner writes each of the writer's messages as a file and runs one command, the same each time. The command hands the message to the writer's session, waits, and prints the reply. A step that ends without a reply is given once more, and then the run stops.

- **What it can reach.** Its sandbox reads and writes the writer's room and reads the system's programs. The rest of the candidate's files, the lab and the pipeline are closed to it. It can search the web, as the control's writer can.
- **What it is given.** The words the control's writer is given, with two differences. One sentence is added: Codex cuts the middle out of any output longer than about 40,000 characters, and the candidate file is longer, so the writer is told to read it in parts. In the first trial neither Codex writer had been shown the whole file by the time it wrote its brief, while the one Claude writer of round 4 that was looked at had read it whole. With the sentence, gpt-6.1-terra read all 1,325 lines. The block that the office requires at the head of a message to an agent is absent, because a Codex session is not started as an agent.
- **What it is not handed.** The candidate's family file is cut, in every room of the round, to the three values the candidate file points to.

## How the Opus 4.8 writer is run

An agent can be started on Opus 4.8 only through an agent type whose definition names that version, since the call itself can say no more than "opus". The type is `writer-opus-4-8`, with the standing instructions of the general-purpose agent the control's writer is. Its runs are launched from this test's session and the other columns' from the directing session: that one runs on Fable, where an office rule refuses an agent start that names no model, and a model named in the call replaces the type's own.

"Opus" in a call means the version of the agent that makes the call, where that agent is itself an Opus, and Opus 5.5 where it is not. This was read off some fifty transcripts of the day. This test's session runs on Opus 5.6, so its launcher is a Sonnet agent, and the runner, the judges and the readers below it are then on Opus 5.5 as everywhere else. A wrong version would not show in a CV, so the record gives for every run of this column the model read from the transcripts of the runner, the writer and the readers.

## Lines, fixed before any CV

From the round's plan, on the mean over the posts, each column against its control:

| Result | Decision |
|---|---|
| At least 0.49 of a place ahead in the screener's seat, no more than 0.3 behind in the manager's, every room finished with no hand in it, and the form within range | It writes h2's CVs, and its CVs here are h2's control |
| More than 0.3 behind in either seat | It does not write |
| Anything between | No gain shown at this size. Opus 5.5 goes on writing, and the figures, dollars included, go to the row in `HYPOTHESES.md` for the owner |

If two columns pass, the one further ahead in the screener's seat writes h2.

**The form within range** is read on the final CVs, against the 92 comparison CVs other people wrote. The column's mean of "I", "my", "me", "myself" and "mine" is no more than 1.07 per 100 words, their 90th percentile, and no more than one CV speaks of the candidate as "he". The second half is this test's addition to the plan. In round 4's study Opus 4.8 wrote "he built" in all five of its first drafts that were low in "I", and judges hardly hear such a fault in rank.

**Claims.** A CV can rank better by claiming more than is true, and the judges cannot see it. Before a column that passes writes anything further, its final CVs and its control's are read against the candidate file by fresh readers who are not told which is which. A column with more unsupported claims than its control does not pass.

**A step not done is not a result.** `check.py` in the outside folder reads each room's own records: whether the writer got each step's words as written, in one session; which files it wrote in each step; whether the four versions differ from one another; the model its records name; and what it opened outside its room. A room that fails is run again once.

## What could produce the result without the hypothesis

- **The route, for Codex.** The control's writer starts with the repository's notes for AI sessions and the index of the directing session's memory in its context, some of it on how CVs are judged. An agent asked on 22 December what it had been started with listed them. A Codex writer holds none of it, and has Codex's own standing instructions in their place. So these two columns measure a model together with the program that runs it. Opus 4.8 is reached as the control is, and only its model and one line naming it differ.
- **Effort.** "Medium" is each company's own word, and nothing says the two are alike.
- **The readers' own taste.** Every judge, sentence reader and ranking judge is Opus 5.5, the control's own model. Round 4 looked for a judge's favour to its own vendor's writing on two posts and found none it could show: 0.50 of a place on one and 0.12 the other way on the other. A Codex column that ranks behind may owe part of that to its readers.
- **One CV a post.** How far two CVs by one writer for one post differ is not known, so a single post's difference says nothing.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h3-writers/`. `tree/` is the branch's worktree. `blocks/` holds the paragraph on the writer that each column's runner is given, made from the round's shared one by `make.py`. `check.py` prints a room's record as above, with its dollars. `runs/` holds each run's launch text and, in `place`, the path of its room; a Codex writer's messages, events and replies are in a folder beside its room, `<room>-writer/`. The trials are the runs named `trial`, on a post that is not among the round's eight.
