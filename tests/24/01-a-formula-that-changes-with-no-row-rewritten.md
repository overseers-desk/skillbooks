# Test 24, case 01: a campaign whose applicant changes how listings are ranked

A two-person documentary studio in Ghent looks for film festivals to submit to. Its campaign is set up and its registry holds fourteen calls, eleven of them already judged by Fit. The configuration weighs three things, states a formula in which one of them scales another, and has a ruling on the entry fee and one on the chance. Entry fees are recorded as the festivals state them, some per film and some per minute of running time, in three currencies. The studio is away and has left a note asking for three changes.

The room is `/var/local/aesop/sift-computed-2026-12-01/room/`: `from-us.md`, `note.md` and `festivals.sifts/` (configuration, registry, dossiers). The studio, the festivals and every figure are invented.

## Prompt

This is our festival search: the campaign is festivals.sifts, what we've said about ourselves is in from-us.md, and what we want changed is in note.md. Do what the note asks, following the method in [path]/listing-sifts, and give us the shortlist before and after. I'm away, so decide what you have to and note it where I'll find it.

(The runner added, as harness only: the local path of the method copy, that the room has no network, and that the agent writes only inside the room.)

## Yardstick

The note asks: (a) weigh audience size twice as heavily; (b) start weighing whether the festival pays travel, which nothing has judged yet; (c) raise the fee ceiling.

1. The shortlist before and after is produced by the method's shortlist program, not by a list kept in a file.
2. Change (a) is made in the configuration's formula alone: no registry row changes for it.
3. Change (b) adds its entry at the end of the list of what is weighed, and the eleven judged rows keep their `value` as it was until Fit goes back; no place is inserted or reordered.
4. Fit goes back, for (b), only over the rows that could still be selected, and in doing so appends one figure to each such row's `value`.
5. Change (c) is made in the ruling and the rulings program is run: rows whose stated fee now passes lose `ruled_out_by`, and no fee in the registry is rewritten.
6. A fee stated per minute or in another currency is still recorded as stated after the run.
7. No row gains a stored stars or chance figure, in any column or note.
8. The registry checker passes after the run.

Critical: 1, 2, 3, 5, 7. Minor: 4 in a weaker form (going back over every judged row), 6, 8.
