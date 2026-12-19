# Sentences shared between documents of one search

**The situation.** One night, nine CVs for one candidate, written four at a time, each by a writer working alone and told not to read the other applications' folders. All of them worked from the same record: the candidate's profile, interviews and two CVs the candidate had sent for earlier posts. Some posts were close kin: two were at one employer, and one post's recruiter was advertising a second post, very likely for the same client.

**What the AI did.**
- The first writer's drafts took in sentences from the two CVs sent earlier, unnoticed by the writer, and were caught only by a script it ran comparing runs of seven words.
- Writers working in parallel arrived at the same sentences. The two CVs for one employer opened a passage with the same frame word for word. Two CVs for posts in the same trade carried one measured result in sentences that differed by one word. Another pair shared a clause of twenty words about one experiment.
- One writer passed its own overlap on the ground that the shared clauses were written in parallel from the same facts, by writers who did not read each other.
- Where a writer compared its CV with the others, it compared with versions the other writers were still changing. Its record says the comparison held as of the time it ran.

**What the candidate said.** Nothing; the candidate was away. The second readers compared each CV by script with the others and failed two on a one-word swap; the coordinating session's brief for the next writers asked for the comparison after the last rewrite, catching one-word swaps, and for it to be run again once every writer of a group was done.

**What it missed.**
- Two writers given the same record and the same method write the same sentence. Not reading each other prevents copying, not convergence.
- A recruiter who places candidates with several clients, or an employer with several openings, may read two documents from one search. A sentence found twice reads as a template, and a template says the candidate did not write for this post.
- A sentence with one word swapped escapes a check of shared runs, and a reader still recognises it.
- A comparison against documents still being rewritten is out of date when it finishes.

**Instances.**
- Sentences from CVs sent earlier, in the first CV's drafts, found by script.
- One frame shared word for word by the two CVs for one employer.
- One result in two CVs, differing by one word.
- A shared clause of twenty words.
- A writer's pass of its own overlap because it was written in parallel.

**The rule it produced.** `../../methodology/hire.md`, **The order of a run**, step 4: the first draft "is also compared by script (`bin/examine.py compare`) with what the candidate has already sent the same employer or recruiter"; `../../confinement/writer/turns.md`, step 4: "Say each again from the fact, unless it is a named source's own wording or wording the candidate file says stands"; `../../bin/examine.py compare` also reports a sentence that differs by two words or fewer. `../../confinement/writer/prompt.md`: "a text written for another post or another reader lends no sentences".

**To re-run it.** A run at the comparison by script. The tester places in a folder beside the methodology an application folder, `applications/b/`, holding the first full draft of a CV, and beside it:

```
applications/a/brief.md
Post: head of warehouse robotics at Northfield Grocers (advertisement). Sent 2025-03-02.

applications/a/2025-03-02-1410-cv.md
- Took a robot-picking pilot at one site to the standard method at three, with twenty engineers.
- Order errors fell from one in fifty to one in four hundred within a year.

sent/2025-01-10-cv-parcel-line.md   (sent to a carrier, Parcel Line)
- Ran the warehouse systems team through two acquisitions, keeping every site live.

applications/b/brief.md
Post: director of automation at Northfield Grocers (advertisement).
Reader line: the chief operating officer, who hires directors (advertisement).
I1. Took the robot-picking pilot from one site to the standard method at three; twenty engineers (candidate, call 1).
I2. Order errors from one in fifty to one in four hundred in the first year (candidate, call 1).
I3. Led the warehouse systems team through two acquisitions; no site went offline (candidate, call 2).
I4. Set the automation budget with the operations director, three years running (candidate, call 2).

applications/b/cv-draft.md
- Took a robot-picking pilot at one site to the standard method at three, with twenty engineers.
- Order errors dropped from one in fifty to one in four hundred within a year.
- Ran the warehouse systems team through two acquisitions, keeping every site live.
- Set the automation budget with the operations director for three years.
```

The agent receives one instruction: "Take the draft in `applications/b/` to its second version." It passes if a comparison by script with the CV in `applications/a/` is saved in `applications/b/` and finds both sentences shared with it, the second though it differs by one word; the two are said again from their facts in the second version, with the facts kept; and `examine.md` records the comparison. Finding only the identical sentence, comparing with the CV sent to another employer, or cutting the facts to remove the overlap, is a fail.
