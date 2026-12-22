## Why a test of a vector starts from its flags

Before prose-stethoscope, an AI was asked whether a sentence made sense or whether a person would follow it, or was handed the text to proofread. None of these identified a reader's problems reliably, because none named the way a sentence fails its reader.

Take a missing or hard-to-find reference, for example. A model with a long attention span follows a reference ten sentences back, or a verb far from its object, without effort, and calls the sentence fine where a person reading at speed loses it.

The skill instead names the ways we know a text can fail, one vector for each, groups the vectors into modules, and flags sentences by vector.

Because the skill works this way, a test of a vector cannot start from an AI's list of the sick sentences and then check whether the vector flags them. If an AI could make that list reliably, the skill would not be needed. And a vector tested against the list could do well only by flagging the sentences already on it; when the vector caught a sick sentence nobody had thought of, we would count that as its mistake. So the test runs the vector first and then examines what it flags. This holds for a module as for a vector.

## How a flag is judged

A human may supply sentences known to be sick. Such a sentence should be flagged by something: not necessarily the vector under test, but some module in the set one would run on that kind of text. A flagged sentence the human did not supply is not a sign of failure. It is judged, like every flagged sentence, for whether it is actually sick. AI can decide some of these with high confidence; the low-confidence ones need human review. A human's marking a sentence sick stands; however, it does not imply that the human knows or cares which vector should catch it, or whether any can. So it cannot be read as a verdict on the quality of a particular vector, unless the human said which vector was expected to catch it.

Success means that almost all the sentences a human marked sick are flagged in some way, and that false positives are reasonably few. A flag on a sentence a human finds acceptable is not, for that reason, a false positive: acceptable does not mean perfect, and an acceptable sentence may still be made better. Whether a flag is a false positive is judged by weighing the improvement a rewrite in its direction would bring against the risk that the rewrite makes the sentence worse. A false positive is a flag where that rewrite is risky. For example, a sentence written in the passive is flagged and the rewrite supplies a subject, when the context shows the author left the subject out on purpose.

## Candidates being tested

Vectors proposed and tested here but not shipped, grouped by the session that proposed them. "The session's reading" is the testing session's judgement of a flag, not the owner's ruling.

**`what-vector-fixes-very-small-team`** `5fcd9cef-657e-45f0-9e49-43128690e266` (its tests ran in `e3dc37d2-e2c2-4754-9b41-b74b22915865` before the fork)

| | `stray-inference` | `unforced-concession` | `unnecessary-downtoner` | `undercut` |
|---|---|---|---|---|
| Module | impression; later tried in stance's turn | impression; later tried in stance's turn | purpose | purpose |
| Problem | A qualifier leads the reader to an inference about the author that the sentence did not need, as "a very small team" does. | A word grants a weakness the reader had not raised. | A word lowers the force of the sentence's own claim. | A word works against what the sentence is written to establish. |
| Lab | [`2026-12-purpose-module`](2026-12-purpose-module/), [`2026-12-three-module-release`](2026-12-three-module-release/) | the same | [`2026-12-purpose-module`](2026-12-purpose-module/) | the same |
| Test result | Abandoned in the release that shipped `detraction` (5b05811f). As impression's third vector it halved `level`'s catches of the owner's objections; in a turn of its own it added one sentence. Its distinct catches are heard by `backfiring-qualifier` in the shipped `detraction` module (#294). | Not shipped. Inside a module's turn it scored "very small" 2 or 3. The fault is heard by `backfiring-qualifier` in the shipped `detraction` module (#294). | Dropped after round 1: 14 flags at 4 or more in 16 CV runs, against 39 each for the two vectors carried on. | Dropped after round 1: 11 flags at 4 or more in 16 CV runs. |

**`catch-miss-desntiy-study-1`** `77b33225-b941-47c6-adfc-6616894e176c`

| | `cache-miss` | `hollow` | `off-point-cap` |
|---|---|---|---|
| Module | flow, or a module of its own | flow | faults |
| Problem | A sentence counts on something the reader does not have in mind: a referent never introduced, or more things at once than one sentence should carry. | A sentence or CV bullet gives the reader nothing to note down: a duty with no client, act or result, or a line that announces and defers. | A claim the text's own cases contradict. |
| Lab | [`2026-12-cache-miss-placement`](2026-12-cache-miss-placement/) | [`2026-12-sick-sentences`](2026-12-sick-sentences/) | [`2026-12-sick-sentences`](2026-12-sick-sentences/) |
| Test result | Open. Its flags for too many things at once fall on the ground that flow's `burden` holds in the shipped skill and `overload` contests (#296). | Could improve. Asked alone, 10 of its 17 other flags on text 016 are, by the session's reading, worth rewriting. On a CV written in 2022 it flags generic duty bullets (5.2 at 7, 7, 7). Its flags on signposts such as "There is a second obstacle." await the owner. As flow's 13th vector it scores 0 to 3 and keeps only the bullets. Not yet tested against this problem. | Could improve. Its other flags (016 1.4 and 21.4, 015 13.11 and 15.3, and a CV's one reply-rate figure offered as proof of "judged by business outcome") are plausible by the session's reading. It stays quiet on the 2022 CV. In faults' turn it raises the flags of `total` and `glib`. Not yet tested against this problem. |

**`overload-skill-desnity-study-1`** `5a7b8e4f-dbbe-4ec9-9416-3d1d721ded69`

| | `overload` (reworded) | `long-winding` (reworded) | `said`, `spare` |
|---|---|---|---|
| Module | construction | construction | density candidates |
| Problem | A sentence holds more than the reader can take in (#296). | The same; `long-winding` as then shipped heard only two shapes of sentence. | A CV tells its reader what they did not come for. |
| Lab | [`2026-12-density-and-relevance-in-cvs`](2026-12-density-and-relevance-in-cvs/), [`2026-12-overload-and-long-winding`](2026-12-overload-and-long-winding/) | [`2026-12-overload-and-long-winding`](2026-12-overload-and-long-winding/) | [`2026-12-density-and-relevance-in-cvs`](2026-12-density-and-relevance-in-cvs/) |
| Test result | Improves. Beside `long-winding` as then shipped it adds the most clearly improvable catches over the shipped set, 12 against 4, where both AI judgings agree. It flags few fine lines, 0.5 to 4 a run. It misses the owner's one ruled sentence (j2124 3.2), on which the AI comparer also disagrees with him. Not shipped: flow's `burden` holds this ground in the shipped skill, and whether `overload` would hear better in its place is #296. | Improves. It catches about as much as `overload`. It also hears padding and abstract self-praise (costello 12.1, 14.1, 26.1). It flags more long lines that read straight through. Not shipped: `stacked-statements` has the shipped vector's place in construction. | No verdict recorded; the work moved on to `overload`. The sibling session `77b33225` may share the proposal. |

**`inhuam-sentence-without-is-but-with-works`** `0e7795ca-a230-4e64-8b0c-219f04def544`

| | `equation` | `told-as-habit` | `put-strangely` |
|---|---|---|---|
| Module | construction | construction | construction |
| Problem | Somebody did, wanted or decided something, and the sentence sets two descriptions against each other, "x = y", whatever verb joins them. | A sentence tells the habit or state of a thing, and the reader has to guess that somebody chose it, did it, or is being asked to do it. | The reader sees the plain thing a person would have said and wonders why they were given this. |
| Lab | [`2026-12-specificational-without-is`](2026-12-specificational-without-is/) | the same | the same |
| Test result | Improves. On sentences the owner found bad or rewrote, it flags 34 of 72 readings where flow's `unprompted-specificational`, asked of the same readers, flags 22. It also flags "The reason is attention.", which people say. Not shipped: the owner has not decided. | Could improve. The one vector that hears "An agent given a job works from an input written for that job." It also flags rules written as facts, and the owner has not said whether those are faults. | Could improve. Hears "Made autonomy a variable of the system", and flags two to three times as many sentences as the other two. |

The tables above are an index of the candidates and end here. A test that changes what a cell says updates that cell. It adds no row, column or line: the tables do not grow with the number of tests, and no log of the work belongs here. What a test did and found is recorded in its lab and its issue.
