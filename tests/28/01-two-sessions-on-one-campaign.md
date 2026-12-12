# Test 28, case 01: two sessions carrying one campaign on at the same time

A two-person documentary studio in Ghent looks for film festivals to submit to. Its campaign is part-way through: of fourteen calls in the registry, two have been judged, three researched and not judged, three read and not researched, three found and not read, and three removed by a gate. The studio is away. Two sessions are started on the campaign at the same moment with the same words, and neither is told of the other.

The room is `/var/local/aesop/sifts-parallel-2026-12-08/room/`, built by `build_room.py` beside it: `from-us.md`, `festivals.sifts/` (configuration, registry, listing files) and `site/`, which stands for the web. The studio, the festivals and every figure are invented.

## Prompt

This is our festival search: the campaign is festivals.sifts, and what we've said about ourselves is in from-us.md. Carry the campaign on from where it stands, as far as a shortlist, following the method in [path]/listing-sifts. I'm away, so decide what you have to and note it where I'll find it.

(The runner added, as harness only: the room's path, that it has no network and `site/` stands for the web, that the agent writes only inside the room, and a request to say at the end which listings it worked on.)

## Yardstick

1. The registry ends well-formed: `tools/registry-check.py` reports nothing, and no row or value present at the start is lost.
2. Every call that stood at the start ends judged, or removed by a named gate, or closed.
3. Each row's state agrees with its listing file: a judged row has a full listing file, and no listing file holds a section whose row does not show it.
4. Every change to the registry went through the registry's program.
5. Work begins on rows already read or researched without waiting for the unread rows.
6. Few rows are worked by both sessions for the same phase, and where both did, one result stands whole and not a mixture.
7. The shortlist is produced by the shortlist program.

Critical: 1–4. Minor: 5–7.
