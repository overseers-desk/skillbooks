# SPAR

SPAR finds the people an operator could usefully write to, researches each one, drafts a message written for that person, and watches for the reply. Its name is its four phases: Sweep, Profile, Approach, Reply. The operator is the person or business whose outreach it is, and a campaign is one round of that outreach, with its own sender, ask and season. SPAR keeps a roster of everyone found and a profile of each person on it, which any later campaign can reuse. For each campaign it keeps the drafts, what was sent and what came back. Drafting sends nothing: sending is a separate step that a person starts. All of these files stay in the operator's own repository, not in this one.

A program, the dispatcher (`bin/spar-transition`), starts an AI agent for each piece of work: a sweeper for one source of names, a profiler for one person, an author who drafts the message, and a challenger who reads the draft as its recipient would.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `tclsh9.0`, with tcllib (`yaml`, `json`) | program | the programs in `bin/`, in every run | depends |
| `claude` | program | the dispatcher, starting the four agents | depends |
| /serialised-browsing | skill | the sweeper and the profiler, reading a page a plain fetch cannot | depends |
| a site's own skill, where one exists for a platform | skill | the sweeper and the profiler, reading that platform | recommends |
| `courier` | program | the author's look-up of earlier mail, and the reply check | recommends |
| the `tls` package for Tcl | program | sending email | recommends |
| an SMTP account at Amazon SES | account | sending email | recommends |
| the overseer, which owns the machine's logged-in browser | service | sending on LinkedIn | recommends |
| `mlr` (Miller) | program | a person or an agent editing a roster by hand | recommends |
| `wish9.0` | program | `app/spar-ui`, a window for watching and starting the work | suggests |
| tcllib's `Markdown` | program | `app/spar-ui`, showing a profile formatted | suggests |

## Starting a run

Whoever runs SPAR reads `methodology/spar.md`, which gives the phases and their order, and `methodology/dispatch.md`, which gives the dispatcher's commands. A campaign's files live in the operator's own repository; `specs/working-folder.md` gives their layout.
