# Invariants — SIFTS

Rules for changing SIFTS. Whoever runs a campaign does not read this file. Where the methodology, a spec, a prompt or a program disagrees with one of these rules, the rule wins and the other is the bug.

- SIFTS serves every kind of listing alike: what is true of one kind (job postings, grant calls, calls for papers) is in that kind's own files under `knowledge/` and `specs/`, and the methodology, the general specs, the prompts and the programs use no one kind's terms.
- A listing's progress is recorded at the grain of its states, each named for what is to be done with it next. Work lost between two states, to a crash or a batch that did not come back, restarts from the earlier state. Research on a publisher is a step of scoring its listings, not a state of theirs.
- `bin/states.sql`, where the states of a listing are written as SQL, is protected: no change deletes it, or moves a state's predicate into a program, unless the owner has first changed this line. SQL is chosen so that every state is declared by a predicate; in a program a state's boundary can stay hidden until it is found too late, so convenience is no reason to move one.
- A program that does a state's work takes its listings by their state, and passes over none for a reason `bin/states.sql` does not hold.
- What follows from recorded values by a rule of the campaign's configuration (stars, fit, a converted amount, the shortlist) is computed when someone looks, so no change stores it; `removed_by` is the one such mark kept, because it is what stops work on a row.
- Every write to the registry goes through `lib/registry.py`, which `bin/registry.py` calls and which holds the registry's lock (a flock on the directory containing the registry, held as well by the program that pulls) and changes cells by column name; nothing the pipeline ships rewrites the file's lines itself.
- A step a run repeats over many listings (searching a source, opening a listing, preparing a batch for agents and writing back what they return) is done by a program in `bin/` that takes what differs between runs as arguments or as data, so that no run writes its own script for it.
