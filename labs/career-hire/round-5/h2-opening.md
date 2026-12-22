# Round 5, h2: the writer decides whether the opening is bullets or a paragraph

**Answer, 22 December 2026: asked in a turn of its own before the first draft, six writers of eight chose bullets, and all six kept them in the second version.** The two who chose a paragraph kept it when the second version's message had them decide whether bullets were better. Writers who are not asked open on a paragraph.

The CVs were taken as far as the second version and were not ranked. Judges do not hear the form of an opening ("What the form alone is worth", below), so whether the change is wanted is a choice about form and not about rank. It is on its branch and not in the pipeline.

## The question

The owner's hypothesis is that a CV may improve if its writer has to decide the form of the opening section, the text between the header and the first post: once before the first full draft, and once more when the draft has been read.

## The change

Branch `round-5-h2-opening` at `fea4b105`, from the pipeline at `6b8455fb`.

- **Before the first draft, a turn.** The writer is told which approach was chosen, decides between bullets and a paragraph for this post and this reader, writes the decision and its reason at the head of `selection.md`, and stops. The next message asks for the draft. The question says that the form the approach's top was written in, and the form the page style has, leave the choice open.
- **In the second version, a sentence.** The message that asks for the second version has it among the things to weigh: "Where the opening section is a paragraph, decide whether it is better as bullets." A writer whose opening is bullets has nothing to decide again.

A writer gets seven messages where the pipeline sends six.

## What the writers did

Eight posts, one writer a post, Opus 5.5 at medium effort. No writer was shown a commit subject that speaks of the opening. Each second version was made by the writer of the first draft, continued from the end of that draft.

| Post | Decided before the draft | First draft | Second version |
|---|---|---|---|
| 01 | bullets | bullets | bullets |
| 08 | bullets | bullets | bullets |
| 09 | a paragraph | a paragraph | a paragraph |
| 16 | a paragraph | a paragraph | a paragraph |
| 23 | bullets | bullets | bullets |
| 29 | bullets | bullets | bullets |
| 31 | bullets | bullets | bullets |
| 34 | bullets | bullets | bullets |

The eight second versions cost 14.72 dollars to write.

## Two further versions, on four posts

The owner read the two paragraphs of posts 09 and 16 and found each to be several paragraphs squeezed into one, better as bullets. Two ways of mending that were run on posts 01, 09, 16 and 31, to the second version. Neither was ranked.

| | Bullets in the genre definition | The writer divides the opening |
|---|---|---|
| Branch | `opening-bullets` | `opening-divided` |
| Change to the pipeline | The definition calls a summary a line saying what the candidate is, then three to five bullets. No turn, no added sentence | The turn before the draft asks what goes into each paragraph and what is set as bullets. The second version's message asks whether the paragraphs are better as bullets |
| Openings of the first drafts | a line or two and four or five bullets, on all four | two or three paragraphs on 01 and 31; a paragraph with bullets on 09 and 16 |
| Openings of the second versions | the same, on all four | a line or a short paragraph and three to five bullets, on all four |
| Dollars for the four | 23.09, whole runs from the start | 33.41, writers continued from before the first decision |

Under the first, the writers' three approaches were already in that form. Under the second, both writers who had begun with paragraphs alone changed them to bullets at the second version. The typeset openings are in `compare/` in the outside folder.

## What writers do when nobody asks

| CVs | How they open |
|---|---|
| Round 4's last step, 62 versions on four posts | One paragraph, on every one |
| Round 5's second baseline, 32 versions on the same eight posts | One paragraph, on every one |
| Round 5's first baseline, eight final CVs | Prose on five, bullets on three |

Five writers of the first baseline had been shown commit subjects that spoke of the opening (`shown.tsv` in the outside folder). Whether that is why three CVs there have bullets is not known: one of the three writers had been shown none.

## Why the first decision has a turn

The same decision was also tried without a turn, as a sentence in the message that asks for the first draft. Sixteen fresh writers were started from sixteen rooms as they stood before that message: the eight of this test and the eight of the first baseline.

| Rooms | Bullets, asked in a turn | Bullets, asked inside the message |
|---|---|---|
| This test's eight | 6 | 1 |
| The first baseline's eight | 6 | 5 |
| Together | 12 of 16, 75% | 6 of 16, 38% |

Asked inside the message, writers mostly kept the form of the approach they were given: all four whose approach opened on bullets, and two of the twelve whose approach opened on prose. The turn is not the only difference. Its wording also says that the approach's form and the page style leave the choice open, and the sentence did not. The sixteen drafts cost 18.34 dollars.

## What the form alone is worth

The first baseline's eight CVs were each made a second time with the opening's facts set in the other form, in the same order, and nothing else changed. Eight reader agents a CV ranked both sets in the screener's seat, which reads the first 17 lines of the typeset page.

| Post | With prose | With bullets | Bullets less prose |
|---|---|---|---|
| 01 | 2.25 (prose and bullets) | 2.50 (all bullets) | +0.25 |
| 08 | 1.75 | 2.00 | +0.25 |
| 09 | 2.88 | 2.88 | 0.00 |
| 16 | 2.25 | 1.62 | -0.62 |
| 23 | 1.00 | 1.00 | 0.00 |
| 29 | 4.38 | 4.12 | -0.25 |
| 31 | 3.00 | 4.50 | +1.50 |
| 34 | 2.38 | 3.00 | +0.62 |

A plus sign means that bullets ranked worse. Over all eight the mean is +0.22 (standard error 0.23). Without 01, which already had bullets, and 31, whose opening runs past the 17 lines in either form, it is 0.00 (0.17).

What moved posts 31 and 34 was the seventeenth line. On 31 the bullets took more lines, and the measured result that five of eight judges had cited fell out of view. On 34 the paragraph was shorter and let the AI work below it into view. So bullets have one cost that is known: on the typeset page they took two to four lines more than a paragraph of the same facts.

The judges were handed the repository's git block, from which some of them could tell whose CV one was.

## Not known

- Whether the bullets last to the fourth version, since no third or fourth was made.
- Whether a person prefers them.
- What the sentence in the second version's message does for a writer whose paragraph is weak. Two writers met it, and both kept their paragraph and gave a reason.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h2-opening/`.

- `runs/` names each post's first room, and `rewound/rooms.tsv` the room its second version is in; `rewound/` also holds the messages, the replies and `count.py`, which gives the forms.
- `integrated/` holds the sixteen drafts' prompts and rooms.
- `probe/` holds the eight CVs in the other form, made by `probe.py`.
- `opening.py` names the form of an opening, and `rooms.py` reads a writer's transcript.
