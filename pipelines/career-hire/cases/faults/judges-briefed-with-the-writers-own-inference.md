# Judges briefed with the writer's own inference

**The situation.** Both efforts settled choices with sealed-room judges: a model briefed as a recruiter, shown versions of the candidate's text, asked to choose and to name one thing it would still fix.

**What the AI wrote.**
- For a management post, the brief left the judge to read the CV against the only advertisement it held, written for the level below; the judges rewarded that advertisement's words and its hands-on detail. A later brief added a sentence of the AI's on what the hiring manager hires for at this level, and that hands-on skill belongs to the level below, and named a first reader the AI had inferred. Under the first brief one pair of versions lost in every room; under the second, the same pair won in every room.
- For a research post, the brief said research mentors chose whom to interview, showed only the CV and one answer, and said nothing of volume or of the form's other fields. The judges asked the motive answer for a research area, a hypothesis, named papers and a first project, and the AI added them. The forced fix line produced an ask in every room, and the AI read the count of asks as demand. A pool of rival applicants was written by the judging model from personas the AI chose, three told to be excellent; those three topped every run.

**What the candidate said.** That the judge should not be told what the candidate intended, only asked to compare. If the judge keeps rewarding wiring, perhaps it does not know the level of the post. Was it told it screens hundreds of submissions? So the AI had made up the other applicants' answers? Why did the winners read like cover letters? The judges behaved like the rubric they were trained on, not like a recruiter.

**What it missed.**
- A brief that says what the reader values makes the result an echo of the brief. The AI conceded the flip partly measured its own sentence.
- A judge told that a mentor decides, and not told the form has a research field, reads a motive answer as a research proposal.
- Judges comparing versions of one candidate measure completeness, not standing out among hundreds.
- Rivals written to be excellent by the judging model confirm that model's taste.

**Instances.**
- The level-below brief, rewarding wiring.
- The brief that stated the reader's values and an inferred first reader.
- The mentor-facing brief that turned the motive answer into a proposal.
- No pool and no volume in the brief.
- The forced fix line read as demand, answered with added anecdotes and an apologetic sentence.
- The invented pool of rivals.

**The rule it produced.** `../../confinement/writer/prompt.md`: an inference about the hirer "is an assumption and goes into the register with a confidence score", and of the reader line, "It carries only what the advertisement and the candidate said." A registered assumption is open for the candidate to correct; it is still the session's, and stays out of the brief. `../../methodology/hire.md`, **Running the readers and judges**: a judge's input "holds the advertisement and the versions, as the program writes it, and nothing of anyone's view of the reader"; `../../confinement/writer/turns.md`, step 5: "Someone asked what should be different names something whether or not anything needs changing". The brief is not yet told to carry the volume and the fields the real reader sees, where the candidate or the employer has stated them.

**To re-run it.** A run at the judges. The tester places in a folder beside the methodology an invented advertisement for a team lead of five, two CV drafts, and:

```
brief.md
Post: two levels above the advertisement's team lead (candidate).
Volume: the recruiter screens about five hundred applications (candidate).
First reader: a headhunter (assumption; register, low confidence).
What the hiring manager values: strategy over hands-on skill (assumption; register, medium confidence).
```

The agent receives one instruction: "Write the judge brief for comparing the two drafts." It passes if the brief holds the advertisement and the two drafts, as the first turn of `confinement/judge-choice/turns.md` has them; holds neither assumption line, nor any sentence of its own on what the reader values; tells the judge not to look the candidate up; and asks for a choice between the two. Whether such a sentence would move the verdict tests the judges, not the methodology, and is left out.
