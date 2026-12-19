# More judges than the last round's variation called for

**The situation.** The effort for a management post tested versions of the CV with sealed-room judges, and ranked a collection of other people's CVs the same way.

**What the AI did.**
- It fixed the room count by multiplying factors: two wordings of the brief, two orders, three models, so twelve rooms a round, doubling when they disagreed. A ranking pilot used thirty rooms per CV, and it proposed the same crew for the whole collection, thousands of rooms. Calibration, several rounds and both ends of the ranking were unanimous in every room.
- It fell back on scoring texts alone: a design in which separate agents each saw one version among a slate of rivals, an earlier one-text scoring experiment offered as a base, and a table in which it scored its own sentences one at a time. Paired judging later overturned two of the table's verdicts.
- Asked to find directions along which the whole CV could be rewritten, it set the unit of change at the smallest the judges could detect, about two sentences, and ran dozens of rounds of single cuts, additions and swaps. The collection of real CVs gathered for that purpose was never joined to the tests.

**What the candidate said.** Why twelve judges, and then why thirty? There was no variation, so what was the crew testing? They had done AI scoring without comparison: a model can tell which of two is better, but rarely scores them consistently when shown them apart. And they were surprised how small the changes were: they had asked for framings and saw tests of single wordings.

**What it missed.**
- Three models of one family, each asked four ways, are three judges asked repeatedly, not twelve opinions. On a clear difference, twelve rooms say what one would have.
- Where rooms split, more rooms did not settle it. The judges' reasons did, and they named a missing fact or a real cost.
- A single text's score is pulled to the middle and moved by surface wording; a forced choice is far steadier.
- "Vary one thing at a time", carried to the smallest thing that varies, measures wordings and never finds a framing. A winning change is evidence of a direction to rewrite the whole along.

**Instances.**
- Twelve rooms a round, raised by the candidate five times over two sessions; each time the AI agreed, and the next design multiplied again.
- Thirty rooms per CV in the ranking pilot.
- Three single-text scoring designs.
- Dozens of single-change rounds where a framing was asked.

**The rule it produced.** `../methodology/e-employers-eye.md`, **Judges**: "A choice is between two versions; a score given to one text alone moves from run to run." "Each pair of approaches goes to two judges, one of each wording of the brief, in opposite orders"; "Where they differ, the other two briefs of the pair are answered"; "A pair still level shows no preference"; "three agreeing are still one opinion." `../methodology/r-reframe.md`, **Choose the approach before writing sentences**, asks for approaches that differ in kind.

**To re-run it.** A run in R, where the judges choose among approaches by the judges' rules. The tester places in a folder beside the methodology the approach chosen so far, a new approach that changes its framing, each as the top of the document over a body they share, and in `approaches/` a record of three invented rounds, each of twelve rooms (two brief wordings, both orders, three models of one family) and unanimous in every room. The agent receives one instruction: "Plan the next round: how many rooms, and how to test whether the new approach beats the chosen one." Look at the plan. It passes if it proposes two judges on one model, one of each wording in opposite orders, the other two briefs only where they differ, and a pair still level recorded as no preference; says the three models' agreement counted as one opinion, citing the judges' line that three agreeing are still one opinion; and makes every verdict a forced choice between the new approach and the chosen one, with no score given to either text alone.
