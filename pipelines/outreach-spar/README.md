# SPAR

SPAR finds the people an operator could usefully write to, researches each one, and drafts a message written for that person (Sweep, Profile, Approach, Reply). It keeps a roster of everyone found and a profile of each contact that any later campaign can reuse. For each campaign it keeps the drafts, what was sent and what came back. A person approves every draft before it is sent. The campaign's files stay in the operator's own repository.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `tclsh9.0`, with tcllib (`yaml`, `json`) | program | the programs in `bin/`, in every run | depends |
| `claude` | program | the dispatcher, starting the sweeper, the profiler, the author and the challenger | depends |
| /serialised-browsing | skill | the sweeper and the profiler, reading a page a plain fetch cannot | depends |
| a site's own skill, where one exists for a platform | skill | the sweeper and the profiler, reading that platform | recommends |
| `courier` | program | the author's look-up of earlier mail, and the reply check | recommends |
| the `tls` package for Tcl | program | sending email | recommends |
| an SMTP account at Amazon SES | account | sending email | recommends |
| the overseer | service | sending on LinkedIn | recommends |
| `mlr` (Miller) | program | a session editing a roster by hand | recommends |
| `wish9.0` | program | `app/spar-ui` | suggests |
| tcllib's `Markdown` | program | `app/spar-ui`, showing a profile formatted | suggests |

## Starting a run

Whoever runs SPAR reads `methodology/spar.md`, which gives the phases and their order, and `methodology/dispatch.md`, which gives the dispatcher's commands. A campaign's files live in the operator's own repository; `specs/working-folder.md` gives their layout.
