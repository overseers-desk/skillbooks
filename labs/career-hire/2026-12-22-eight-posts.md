# Eight posts of different kinds, written under HIRE 0.5.0

**Every run went through unaided, and the CVs hold round 5's gain in form. The ranking could not tell them apart, since nearly all of them stood first.** No version was compared with another, so this is no round.

The owner asked for eight CVs across kinds of job and places, to see how HIRE does in different cases before many are written. They were the first full runs of the pipeline as round 5 left it, with one judge commenting and the opening in bullets. They were also the first on Opus 5.6 and with prose-stethoscope at `1cb771a5e777`; round 5 ran on Opus 5.5 with `75101a19270f`. A difference from round 5 therefore has no one cause.

| Post | Place | Manager's seat, two judges | Screener's seat, two judges |
|---|---|---|---|
| Chief technology officer, advertising software | California | 2, 1 | 1, 1 |
| Director of AI engineering | United States, remote | 2, 6 | 2, 2 |
| Engineering manager, agents | San Francisco | 1, 1 | 1, 1 |
| Principal engineer working with customers | Spain and others, remote | 2, 1 | 1, 1 |
| Researcher | New York | 1, 1 | 1, 1 |
| Product director, payments | Singapore | 1, 1 | 1, 1 |
| Strategy architect, public sector | Canberra | 1, 1 | 1, 1 |
| Head of data | London | 1, 1 | 1, 1 |

A figure is the CV's place among ten, 1 being first, by judges who could not tell which was the candidate's. The rivals were the lab's pile for AI posts, all of them at vice president, director or head level, whatever the post. Round 4's four CVs stood at 1.53 and 1.22 on that pile. A test of a change would need stronger rivals, or rivals of each post's own kind, to show a gain.

| | Sent CVs, 142 | Round 5's baseline, 16 | These eight |
|---|---|---|---|
| Sentences over 30 words | 18% | 10% | 3% |
| Words in a bullet, median | 44.5 | 23 | 21 |
| The word "I", median a CV | 15 | 0 | 0 |

A run took 17 to 21 minutes with all eight going at once. A CV cost 6.22 to 7.24 dollars at Opus 5.6's API prices, 6.82 on average, and 134,700 tokens were generated for it.

## What the runs showed

- **One post had closed.** Its writer said so at step 1 and the run went on. `hire.md` now ends such a run.
- **Every CV typeset**, with the page style in place, at two pages.
- **The writers left the same questions open.** The title of owner was named in all eight accounts of what remains, the degree's wording in six, the right to work in five and the hiring of engineers in four. An answer in the candidate file serves every later CV.
- **The candidate file settles the degree's wording, and most writers departed from it**, because their readers took the plain form for a degree not finished.

The faults of the program are in `HYPOTHESES.md` under "Repairs owed". The rooms, the judges' replies and the token counts are in `pilot-2026-12-22/` of the outside folder, where `cost-by-step.py` counts each step's tokens and dollars into `cost-by-step.tsv`.
