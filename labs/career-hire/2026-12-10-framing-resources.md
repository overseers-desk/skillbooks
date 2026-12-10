# A test outside the rounds: does a file of framings improve the CV's rank?

Run on 10 December 2026. It is not a round: it found no gain and changed nothing in the method. Its material is in the outside folder, `/var/local/aesop/career-hire/framing-resources-2026-12-10/`: `LINES.md` holds what counted, fixed before any judge ran; `WORKLOG.md` the run with a reading note at every return; `s0/` and `s1/` the two steps; `KEY.md` in the outside folder's root maps the posts named here by role to the real posts.

Words this record uses in one sense:

- **A framing** is what a CV opens on and what it argues, such as "three times he took a new technology into real use". **The file** is `resources.yaml` in the test's folder: ten framings, each with the posts it suits, the doubt it answers and raises, and the facts it rests on.
- **An opening** is what stands between the name and the first post held. **A page** is an opening over the shared body a writer set out with it.
- **The screener's seat** and **the manager's seat** are the two seats of `HYPOTHESES.md`: a sealed judge shown the top 17 lines of each of ten CVs, or the ten whole.
- **A room** is a writer's folder, made by `round-4/room.sh` in the outside folder.

## The question

The method has a writer set out three approaches of its own and its judges choose one. The owner asked whether a writer would do better with a list of possible framings beside the candidate file, as material to draw on and not as a rule, and feared such a list might narrow what a writer invents.

**The change tested.** A writer has the file beside the candidate file, and its request has one sentence saying the file is material to draw on. Nothing else differs.

**The hypothesis.** With the file, the page the method produces ranks better among nine other candidates' CVs than the page it produces without it.

**The chain fixed beforehand.** The file can raise the rank only if four things hold, and each was tested in the order of its cost: the opening of a page moves its rank at all; a writer uses the file; an opening started from the file ranks better than the writer's own; and the method's judges choose it.

## Step 1: does the opening move the rank?

No writer ran. Four posts with piles already had, in the candidate's folder, openings over one body with a recorded choice. For each, the opening the method's judges chose and one they rejected were built into pages and ranked on the post's four piles before ten judges, in both seats.

| Seat | Rejected opening less the chosen one, mean over four posts (standard error) | Chosen better in |
|---|---|---|
| Manager's | −0.03 (0.10) | 2 of 4, one level |
| Screener's | +0.59 (0.15) | 4 of 4 |

The opening moves the screener's rank and not, at this size, the manager's. Where it moves the rank, the method's judges had chosen the better opening. The second step was ranked in the screener's seat alone.

## Step 2: writers with and without the file

**Posts.** Eight with piles, by role: co-founder and CTO of an AI lab; chief information and AI officer of a lender; vice-president of agentic AI at a travel-technology company; vice-president of forward-deployed AI engineering at an asset manager; head of AI experimentation at a bank; AI and data vice-president at a consulting firm; a hands-on senior engineer at a bank's AI hub; head of product for AI and agents at an exchange. By `round-4/posts-by-kind.tsv` six are leadership posts, the engineer's is technical and the consulting firm's has no kind.

**Rooms.** One writer an arm a post, sixteen in all, Opus at medium effort, started as subagents. A room held the candidate file, the reference folder, the page style, the postings and the method at `5b00eec9` (the first post's two rooms at its parent, `2d428cb2`), and nothing else: no earlier application, no other application, no sent CV. `round-4/room.sh` makes such a room with `NEW=1`. Each writer stopped once its judges had chosen among its three openings. A script read every writer's tool calls; none opened a path outside its room.

**Ranking.** All 48 openings as pages, ten judges a page, 480 judges, none void.

| Post | Best page of the room, with the file less without | Page the room's judges chose, with the file less without |
|---|---|---|
| Co-founder and CTO, AI lab | +0.31 | −0.62 |
| Chief information and AI officer | +0.12 | −0.12 |
| VP agentic AI | 0.00 | −0.56 |
| VP forward-deployed AI | −0.12 | −0.12 |
| Head of AI experimentation, bank | +0.38 | +0.38 |
| AI and data VP, consulting | −0.56 | +1.00 |
| Senior engineer, bank AI hub | −1.44 | −2.12 |
| Head of product, AI and agents | −0.06 | +0.19 |
| **Mean (standard error)** | **−0.17 (0.21)** | **−0.25 (0.33)** |

A negative figure means the arm with the file ranks better. Neither mean stands two standard errors clear of zero. A gain of about two thirds of a place in the chosen page would have been shown.

## What the test says

No gain is shown, and the file is not adopted. Four observations make it likelier that the small negative means come from the difference between two writers than from the file.

- **Writers without the file write most of what the file lists.** One reader a post, not told the arm, was asked which listed framing each of the six openings was nearest to, and could answer none. It matched 17 of the 24 openings written without the file to a listed framing, and 20 of the 24 written with it.
- **Openings started from the file ranked no better than the writer's own.** Every writer with the file recorded which openings drew on it: all three in five rooms, a mix in three. In those three the writer's own openings ranked better by 0.53, 0.00 and 2.75 places.
- **The largest figure is an opening its writer recorded as its own.** For the senior engineer's post the two openings started from the file rank fifth and sixth of the six. Without that post the right-hand mean is +0.02.
- **Two writers of one kind of opening differ by one to two places.** For the two posts where the candidate's pages rank mid-pile, the reader put the two rooms' chosen openings in one group, and the chosen page with the file was 1.00 worse in one and 2.12 better in the other.

## Limits

- Senior posts with piles only; the piles hold CVs at director level and above.
- Three posts could show little: in two every page ranks first or second, and in one five pages of six got the same ten places.
- One writer an arm a post, the screener's seat alone, and a page that is an opening over a draft body.
- The sentence about the file stood in the writer's request. Adopted, it would stand in the method.

## A run of the same day that is void

A first run of step 2 used round 4's room as it stood, with the earlier application in place. All sixteen writers read the earlier brief and ten the record of which opening had won, and both arms set out much the same openings. Rounds 1 to 4 measured the rank of a finished page, for which an earlier application common to both arms cancels out; this test measured which openings a writer sets out, for which it does not. A room is checked against the thing measured before it is reused. That run cost about 73 dollars and is kept in the test's folder as `runs/` and `sort/`.

## Seen on the way

- In step 1 the form of an opening moved the screener's rank more than its content did, a few labelled lines against one paragraph. Every opening step 2's writers wrote is one paragraph, so the test did not vary the form.
- The room's own judges chose its best-ranked page in 10 rooms of 16.
- The method asks a writer for further wordings of the judges' brief when a round follows the reading order, and `tools/examine.py judges` holds two; eight writers wrote more by hand.

## Cost, in dollars at API prices

Step 1, judges in both seats on the eight pages reported here and on four further pages: 31.94. Step 2: 480 screener judges, 37.53; sixteen writers with their own judges and eight sorting readers, about 81, estimated from token counts and not measured.
