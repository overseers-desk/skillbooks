# SPAR — notes for AI sessions

The pipeline for outreach (Sweep, Profile, Approach, Reply): it finds contacts, profiles each one, drafts a message for each and waits for the reply. A campaign's working files live in the operator's own repository, in a folder SPAR's texts call an instance.

- `methodology/` is for whoever runs SPAR: `spar.md` gives the phases, the tiers of record (population, plan, engagement) and the order of work; `segments.md` says when contacts belong in one segment or two; `dispatch.md` gives the dispatcher's commands, its logs and what sending needs set up; `uplift.md` says how an instance is brought to the current spec generation. No agent doing a job in a run is told to read it.
- `confinement/` holds, a folder a job, what an agent doing that job is given: its prompts, its `procedure.md` where it has one, and `handed.md`, the list of what else it is given. The jobs are the sweeper, the profiler, the author and the challenger. `shared/` holds a text more than one job is handed, linked into each. The programs fill a prompt's `__NAME__` slots (`bin/lib/spar/prompts-1.0.tm`, `bin/lib/spar/harness-1.0.tm`), and a procedure's section numbers are cited by prompts, rules and modules, so they change together.
- `specs/` gives the form of what a campaign keeps: the working folder, the roster, the campaign file and the segment definition's schema. `specs/state-machine.md` gives the states of a contact and the transitions between them; `bin/lib/spar/state-1.0.tm` checks the transitions' own table against it when it loads.
- `knowledge/` describes each platform a contact may be read or reached on. The program takes that folder's file names as the platform vocabulary.
- `resources/validate/` holds the rules `bin/lib/spar/validate-1.0.tm` loads.
- `bin/` holds the programs a run uses, with their modules (`lib/`), transition classes (`transitions/`), vendored modules (`vendor/`), tests (`test/`) and notes (`docs/`). `spar-transition`, the dispatcher, reports which transitions are ready and dispatches them; `spar-progress` prints the progress table; `spar-validate-cli.tcl` validates an instance; `spar-overseer-health.tcl` probes the overseer before a LinkedIn send; `claude-tether` makes an agent's session die with the dispatcher.
- `app/` holds the Tk GUI, `spar-ui`, which runs transitions through the same objects as `spar-transition`.
- For how the code works: `docs/architecture.md` says how the tools fit together, `bin/docs/concurrency.md` covers the job pool and its workers, `bin/docs/FAILURE_MODES.md` records failures seen in real runs and how to trace one, and `app/ui-design.md` covers the app. `spar-transition --help` prints each transition with its wiring status.
- `scripts/` holds the migration of an instance from the layout before spec generation 2.0.

The tests run with `tclsh9.0 bin/test/run.tcl`, which also runs the app's.

Rules for changing SPAR:

@INVARIANTS.md
