# Pipelines

A pipeline is a way of getting one kind of work done by AI agents and the people who direct them, where the work is too long for one sitting and passes through stages. Each stage produces a named thing and hands it to the next: a list becomes a set of researched files, which becomes drafts, which become what is sent. The pipeline says what is done first, what second, and what to do when something happens on the way. Each folder here is one pipeline.

## How a pipeline differs from a skill

A skill is something an agent picks up to do one task and puts down again. A pipeline is for a different kind of problem.

- **A pipeline runs over a long time.** A run may last days or months and is taken up by many sessions, each of which finds the work where the last one left it.
- **A pipeline has a working folder for each consumer.** The state of a run is the files in that folder, which lives in the consumer's own repository and not here. Some pipelines give the folder its name and its layout. A skill has no such requirement, except a skill a pipeline exposes, which works in that pipeline's folder.
- **A pipeline is not required to run by itself from end to end.** A person may decide when a stage is finished, do a stage by hand, or drive only part of it. Whoever runs a pipeline may use different skills for different parts.
- **Pipelines and skills are many to many.** A pipeline may expose several skills, each using some of its components, and it may call skills that belong to nobody's pipeline. Most skills use no pipeline at all.

## Layout

The top level of a pipeline's folder is closed: it holds the two files and the folders below, and nothing else. A pipeline with nothing to put in a folder does not have that folder. What git ignores, such as a session's local settings, is outside this rule.

```
<pipeline>/
├── CLAUDE.md
├── INVARIANTS.md
├── methodology/
├── confinement/
├── specs/
├── knowledge/
├── resources/
├── bin/
├── scripts/
└── cases/
```

- **`CLAUDE.md`** tells a session working on the pipeline what each part is, and imports `INVARIANTS.md`.
- **`INVARIANTS.md`** holds the rules for changing the pipeline. Someone running the pipeline does not read it.
- **`methodology/`** is the methodology's text: the order of work, what each stage receives and hands on, and what to do when something happens. Its files sit directly in it, with no folders inside. A methodology that divides cleanly by stage has a file for each stage beside a file for what holds across stages; one that does not is a single file.
- **`confinement/`** has one folder for each type of job an agent is given in a run. The folder holds that job's prompt and the list of whatever else is handed with it, and an agent doing the job is given those and nothing else from the pipeline. Every prompt the pipeline puts to an agent lives here, whoever or whatever hands it over. A text handed to more than one job is kept in `shared/` beside the job folders and linked into each of them.
- **`specs/`** defines the form of what the pipeline writes: the files one stage hands the next, and the layout of the working folder. A statement of the form in prose is enough; where a program checks a form, the spec may be a file that program reads. Why a file is kept, and when it is written, is said in the methodology.
- **`knowledge/`** describes, for whoever runs the pipeline, the subject it works on, as it is whether or not the pipeline exists: how a kind of document is read, how a platform behaves, what an instrument can and cannot see. It describes and does not instruct. It changes when the world does.
- **`resources/`** holds files that are loaded where the others are read: what a program, or a tool outside the pipeline, needs supplied to it as data. A mapping table for a converter is one example, and the rules a checking program loads are another. A folder inside it is named for what loads its files.
- **`bin/`** holds the programs used in every run.
- **`scripts/`** holds the programs that are no standard part of a run: those used on occasion, such as moving a working folder to a newer version of the pipeline or importing data into one. Going through the pipeline does not call them, though one of them may start a run of the pipeline. In most pipelines it is absent.
- **`cases/`** records the faults the methodology's rules came from, each with a way to run it again.

What one consumer decides, and everything a run produces, is in that consumer's working folder. Nothing here names a consumer.
