# Round 5, h2: how the pipeline gets an opening in bullets

**Answer, 22 December 2026: by saying so in the genre definition.** Three versions competed. The owner read the openings and chose this one, and it is in the pipeline at `6b77bbe2`.

| Version | Change | Result |
|---|---|---|
| 1, same turn | The message that asks for the first draft also has the writer decide between bullets and a paragraph | Did not work: 6 first drafts of 16 opened on bullets |
| 2, new turn | The writer decides in a turn of its own before the first draft, and weighs its paragraphs against bullets once more in making the second version | Works: 6 writers of 8 chose bullets and kept them; asked how the opening is divided, 4 of 4 ended on bullets |
| **3, genre definition** | The definition calls a summary a line saying what the candidate is, then three to five bullets | **Works better: bullets in every approach, first draft and second version, on 4 posts of 4, with no turn added** |

## The problem

The opening is the text between the header and the first post. Writers put it in one paragraph: every one of 62 versions in round 4's last step, and every one of 32 in round 5's second baseline (`not-asked/` in the outside folder). The owner read two such paragraphs, and found each to be several paragraphs squeezed into one, better as bullets.

In round 5's first baseline three final CVs of eight had bullets. Five of its eight writers had been shown commit subjects that spoke of the opening (`shown.tsv`), one of the three not among them. Why those three have bullets is not known.

## Version 1: in the same turn

Branch `round-5-h2-same-turn`. Sixteen fresh writers each wrote a first draft, from sixteen rooms as they stood before it.

| Rooms | Bullets, asked in the draft's message | Bullets, the same rooms asked in a turn |
|---|---|---|
| Version 2's eight | 1 | 6 |
| The first baseline's eight | 5 | 6 |
| Together | 6 of 16, 38% | 12 of 16, 75% |

Writers mostly kept the form of the approach they were given: all four whose approach opened on bullets, and two of the twelve whose approach opened on prose. It was not taken to a second version. 18.34 dollars.

## Version 2: in a new turn

Two wordings were run. In both, the turn's message says that the approach's form and the page style leave the choice open, which version 1's sentence does not.

**Bullets or a paragraph** (branch `round-5-h2-new-turn`), eight posts. The writers of 01, 08, 23, 29, 31 and 34 chose bullets, and kept them in the second version. Those of 09 and 16 chose a paragraph and kept it when asked whether it was better as bullets. The second versions cost 14.72 dollars.

**How the opening is divided** (branch `round-5-h2-new-turn-divided`), posts 01, 09, 16 and 31. The turn asks what goes into each paragraph and what is set as bullets. Two first drafts opened on two or three paragraphs and two on a paragraph with bullets. All four second versions open on a line or a short paragraph and three to five bullets. Three of the four put a bold label on each bullet, and several bullets hold two or three sentences. 33.41 dollars.

## Version 3: in the genre definition

Posts 01, 09, 16 and 31, whole runs from the brief to the second version. One sentence of the definition changes and nothing else. The writer holds the definition from the start, so its three approaches are already in this form, and the judges choose between openings of the kind the CV will have. First drafts and second versions open on a line or two and four or five bullets, one act to a bullet. 23.09 dollars.

On the same four posts, first drafts with bullets were 2 of 4 under version 2's first wording, 2 of 4 under its second, and 4 of 4 here.

## Why rank did not choose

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

## Limits

- The choice is the owner's, by reading. No line for choosing was fixed before the runs, and the numbers of posts differ: sixteen drafts, eight posts and four, and four posts.
- No CV of the three versions was ranked or taken past its second version.
- The genre definition otherwise describes what CVs commonly do. This sentence states a choice.
- One opening of version 3 carried a stray `{#lead-en}` mark in its text.

## Where things are

Outside folder: `/var/local/aesop/career-hire/round-5/h2-opening/`.

- `1-same-turn/`, `2-new-turn/`, `3-genre-definition/`: the messages, replies and costs of each version. Each `rooms.tsv` names the rooms that hold the CVs. `methods/` has the pipeline each ran on.
- `2-new-turn-beside-3-genre-definition/`: the eight openings the owner chose from, typeset.
- `form-alone/`: the baseline's CVs with only the opening's form changed.
- `forms.py` prints the form of every opening; `opening.py` and `rooms.py` read a CV and a writer's transcript.
