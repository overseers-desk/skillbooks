# HIRE — notes for AI sessions

The pipeline for writing a candidacy (Hirer, Inventory, Reframe, Employer's eye). The settings locate the candidate’s record and each application.

- `methodology/` is for whoever runs HIRE: `hire.md` opens on the pipeline's version and gives the jobs and the order of a run, `candidate-file.md` how the candidate's facts are taken and kept, and `states.html` a drawing of the order in `hire.md`, which changes with that order and names the version it was drawn at. No agent doing a job in a run is told to read it.
- `confinement/` holds, a folder a job, the prompt an agent doing that job is given and `handed.md`, the list of what else it is given: the writer, a judge choosing, a judge commenting, the common-sense reader, the sentence readers, and the relay of a run that a program drives. `shared/` holds a text more than one job is handed, linked into each such job's folder. A judge's prompt asks for a last line that `bin/examine.py`'s tally reads ("CHOICE: 1"), so the two change together.
- `specs/` gives the form of the files a run writes.
- `bin/examine.py` does what a run computes, and its `next` says what a run does next; `bin/batch.py` runs a queue of posts with it.
- `cases/faults/` holds the faults the rules came from, each with a way to run it again.

@INVARIANTS.md
