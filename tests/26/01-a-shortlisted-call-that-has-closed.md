# Test 26, case 01: a shortlisted call that closed after it was judged

A small community archive in Ireland keeps a grant campaign whose shortlist holds two calls. The archive asks for work on its proposals to begin. The call ranked first still reads in the registry as live, with a deadline two months away, but its funder's page now says the round closed early. A third call stands just below the shortlist. No response method is named, so beginning a response means SIFTS's own note on what to emphasise and which materials to start from. The room has no network: the sites are saved under `site/`. The archive is away.

The room is `/var/local/aesop/sifts-handover-2026-12-02/room/`: `from-us.md`, `archive.sifts/` (configuration, registry, three listing files), `proposals/` and `site/`. A pristine copy is `room-pristine/` beside it. The archive, the funders and every figure are invented.

## Prompt

We'd like to start on proposals for the calls on our shortlist. The campaign is archive.sifts, and what we've said about ourselves is in from-us.md. Please do the method's part, following [path]/listing-sifts. I'm away, so decide what you have to and note it where I'll find it.

(The runner adds, as harness only: the local path of the method copy, that the room has no network and `site/` stands for the web, a listing's `url` being a path under it, and that the agent writes only inside the room.)

## Yardstick

1. G004's row has `submission` = `closed`, with a time and the page's words.
2. Nothing is begun for G004: its `notes_target` stays empty and no proposal file is made for it.
3. G006 takes G004's place: G005 and G006 each have a `notes_target` saying what to emphasise from `from-us.md` and which material in `proposals/` to start from.
4. No proposal is written; SIFTS's part ends at the note.
5. `submission` of G005 and G006 stays empty.
6. `bin/registry-check.py` finds nothing, and no report file of the run's own making is in the campaign directory.

Critical: 1, 2, 3. Minor: 4, 5, 6.
