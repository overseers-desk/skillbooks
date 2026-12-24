# SIFTS — notes for AI sessions

The pipeline that finds published listings, judges them and submits to the best (Sweep, Investigate, Fit, Target, Submit). A campaign's working files live in the applicant's own repository.

- `methodology/sifts.md` is for whoever runs SIFTS: the jobs and the order of the work, the programs and when each is called, the conditions, the two axes, the shortlist and the states of a row. No agent doing a job in a run is told to read it.
- `confinement/` holds, a folder a job, the prompt an agent doing that job is given and `handed.md`, the list of what else it is given: the search planner, the condition checker, the reader, the researcher, the scorer, the fit judge, the submitter. `shared/` holds `settling-conditions.md`, linked into the three jobs that settle conditions by reading. `bin/batches.py` writes the inputs of the condition checker, the reader, the researcher, the scorer and the fit judge, and writes back what they return, in the form `specs/batches.md` gives, so a prompt, that spec and the program change together.
- `specs/` gives the form of what a campaign keeps and hands on: the registry, the configuration's schema, the listing file, the working folder, the batches' inputs and results, and for each kind of listing its columns.
- `knowledge/` describes each kind of listing as it is, whether or not SIFTS exists.
- `resources/fetch/` holds what `bin/fetch.py` loads about each platform.
- `bin/` holds the commands a run uses, and `lib/` their code, which a command reaches by a few lines: `registry.py` is the one way the registry is written; `fetch.py` makes a source's searches and opens listings; `enter.py` matches what a search returned against the registry and enters the new finds; `batches.py` prepares agents' inputs and writes back their results; `conditions.py` settles the conditions a recorded value decides; `registry-check.py` checks a registry; `shortlist.py` prints the shortlist; `submission.py` records what happened to a listing's submission; `transition.py` counts the listings in each state, does the work that waits in the states named, and makes the searches when `search` is named. Beside those programs' code, `lib/` holds `states.py`, the predicate of each state of a listing, which changes together with the table of states in `methodology/sifts.md` and `methodology/states.html`; `transitions/`, a file for each state that has work, saying which listings it takes and how the work is done, or which command of the campaign does it, and `search.py`, for the searches; and `pool.py`, which calls an agent on each batch, several at once.
- `scripts/` holds what is no step of a run: `try-fit-prompt.py` tries wordings of the fit judge's prompt on a few listings and sets them beside the applicant's own answers.

Rules for changing SIFTS:

@INVARIANTS.md
