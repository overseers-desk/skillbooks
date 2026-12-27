# Pipelines

A pipeline is a way of getting one kind of work done by AI agents and the people who direct them, where the work is too long for one sitting and passes through stages. Each stage produces a named thing and hands it to the next: a list becomes a set of researched files, which becomes drafts, which become what is sent. The pipeline says what is done first, what second, and what to do when something happens on the way. Each folder here is one pipeline.

## How a pipeline differs from a skill

A skill is something an agent picks up to do one task and puts down again. A pipeline is for a different kind of problem.

- **A pipeline runs over a long time.** A run may last days or months and is taken up by many sessions, each of which finds the work where the last one left it.
- **A pipeline has a working folder for each consumer.** The state of a run is the files in that folder, which lives in the consumer's own repository and not here. Some pipelines give the folder its name and its layout. A skill has no such requirement, except a skill a pipeline exposes, which works in that pipeline's folder.
- **A pipeline is not required to run by itself from end to end.** A person may decide when a stage is finished, do a stage by hand, or drive only part of it. Whoever runs a pipeline may use different skills for different parts.
- **Pipelines and skills are many to many.** A pipeline may expose several skills, each using some of its components, and it may call skills that belong to nobody's pipeline. Most skills use no pipeline at all.

## Layout

The top level of a pipeline's folder is closed: it holds the files and the folders below, and nothing else. A pipeline with nothing to put in a folder does not have that folder. What git ignores, such as a session's local settings, is outside this rule.

```
<pipeline>/
├── README.md
├── AGENTS.md
├── INVARIANTS.md
├── methodology/
├── confinement/
├── specs/
├── knowledge/
├── resources/
├── bin/
├── app/
├── docs/
├── scripts/
└── cases/
```

- **`README.md`** tells someone deciding whether to use the pipeline what it does for them, what has to be installed, and where a run starts. What has to be installed is a table headed Requirements, and the pipeline says it nowhere else:

  | Needs | Kind | Used by | Level |
  |---|---|---|---|
  | `<a command>` | program | `<the job or step that calls it>` | depends |
  | /serialised-browsing | skill | `<the job that reads web pages>` | recommends |

  A row names the thing as its user installs it, a program by its command and a skill by its name, with no path, and with a version only where a real minimum exists. The level is one of the three Debian gives a package's dependencies: depends, where no run goes without it; recommends, where the methodology says what is done in its absence; suggests, for an optional addition. A kind is a program, a skill, or an account or a service where the pipeline needs one.
- **`AGENTS.md`** tells a session working on the pipeline what each part is, and imports `INVARIANTS.md`.
- **`INVARIANTS.md`** holds the rules for changing the pipeline. Someone running the pipeline does not read it.
- **`methodology/`** is the methodology's text: the order of work, what each stage receives and hands on, and what to do when something happens. Its files sit directly in it, with no folders inside. A methodology that divides cleanly by stage has a file for each stage beside a file for what holds across stages; one that does not is a single file.
- **`confinement/`** has one folder for each type of job an agent is given in a run. The folder holds that job's prompt and the list of whatever else is handed with it, and an agent doing the job is given those and nothing else from the pipeline. Every prompt the pipeline puts to an agent lives here, whoever or whatever hands it over. A text handed to more than one job is kept in `shared/` beside the job folders and linked into each of them.
- **`specs/`** defines the form of what the pipeline writes: the files one stage hands the next, and the layout of the working folder. A statement of the form in prose is enough; where a program checks a form, the spec may be a file that program reads. Why a file is kept, and when it is written, is said in the methodology.
- **`knowledge/`** describes, for whoever runs the pipeline, the subject it works on, as it is whether or not the pipeline exists: how a kind of document is read, how a platform behaves, what an instrument can and cannot see. It describes and does not instruct. It changes when the world does.
- **`resources/`** holds files that are loaded where the others are read: what a program, or a tool outside the pipeline, needs supplied to it as data. A mapping table for a converter is one example, and the rules a checking program loads are another. A folder inside it is named for what loads its files.
- **`bin/`** holds the programs used in every run. A program larger than one file keeps its modules, the modules it vendors and its tests with it, in folders inside `bin/`.
- **`app/`** holds an app, such as a web app, an Android app, a PWA or a desktop app, with what packs the pipeline for release. It can load the programs in `bin/` or any dependencies, and if the app is packaged, those dependencies are packaged with it. It adds no way of doing a run's work that `bin/` lacks. However, the code in `bin/` can work without the app, and nothing in `bin/` depends on anything in `app/`: that would be a reverse dependency. What it needs beyond one file it keeps with it, as `bin/` does. In most pipelines it is absent.
- **`docs/`** can hold, for example, notes on how the code works. What has to be read in every run of the pipeline does not go here, and likely belongs in `methodology/`.
- **`scripts/`** holds the programs that are no standard part of a run: those used on occasion, such as moving a working folder to a newer version of the pipeline or importing data into one. Going through the pipeline does not call them, though one of them may start a run of the pipeline. In most pipelines it is absent.
- **`cases/`** holds what a changed text is run against again, in up to three folders. `faults/` records the faults the methodology's rules came from, each with a way to run it again. `escapes/` holds cases unlike the ones the text was written from; its wording is read against each, so that an accident of its source is not taken for a rule. `holdouts/` holds real cases kept out of the writing, with their outcome known, to check that the text carries to them.

What one consumer decides, and everything a run produces, is in that consumer's working folder. Nothing here names a consumer.
