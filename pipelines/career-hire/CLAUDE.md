# HIRE — notes for AI sessions

The pipeline for writing a candidacy (Hirer, Inventory, Reframe, Employer's eye). A run's working files live in the candidate's own repository.

- `methodology/` is for whoever runs HIRE: `hire.md` gives the jobs and the order of a run, `candidate-file.md` how the candidate's facts are taken and kept. No agent doing a job in a run is told to read it.
- `confinement/` holds, a folder a job, the prompt an agent doing that job is given and `handed.md`, the list of what else it is given: the writer, the judge that chooses, the judge that comments, the sentence readers. `shared/` holds a text more than one job is handed, linked into each such job's folder. The first turn of the judge that chooses asks for a last line that `bin/examine.py step` reads ("CHOICE: " and a letter), and its second for a heading (ONE SENTENCE), so the two change together.
- `specs/` gives the form of the files a run writes.
- `bin/examine.py` does what a run computes.
- `cases/faults/` holds the faults the rules came from, each with a way to run it again.

@INVARIANTS.md
