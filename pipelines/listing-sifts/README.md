# SIFTS

SIFTS finds the published calls an applicant could answer (job postings, grant calls, calls for papers, tenders) and records every one it finds. It reads those that meet the applicant's conditions, researches their publishers, and judges what each is worth to the applicant and how well the applicant fits it. It then computes a shortlist and submits to it. Every judgement can be traced to a saved copy of the listing, and a change of the applicant's mind is answered by recomputing, not by reading again. The campaign's files stay in the applicant's own repository.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `python3`, with PyYAML | program | the pipeline's programs, in every run | depends |
| `pandoc` | program | `bin/fetch.py`, opening listings | depends |
| `mlr` (Miller) | program | agents writing a table other than the registry | depends |
| `git`, 2.40 or later | program | `bin/transition.py` and `bin/submission.py`, where the campaign directory is kept in git | depends |
| `flock` | program | agents writing a table others may write at the same time | depends |
| /serialised-browsing | skill | `bin/fetch.py`, opening a listing in a browser or through a site's skill | recommends |
| a site's own skill, where one exists for a source | skill | `bin/fetch.py`, the search planner | recommends |

## Starting a run

A campaign is a directory in the applicant's own files; `specs/working-folder.md` gives its layout. For a campaign already under way, `bin/transition.py <campaign-directory>` prints how many listings are in each state and how much of the work is ready, and does that work when a state is named, and `methodology/states.html` shows what the states are.

`methodology/sifts.md` is ordered by phase. Its sections "The jobs", "The programs" and "The registry and the states of a row" serve every request; the rest depends on what was asked:

| Asked to | Work | Sections |
|---|---|---|
| start a campaign | set up the directory with the applicant, then sweep | The campaign directory |
| find new listings (sweep) | each source's six steps | Sweep |
| rank what has been found | research the publishers of the scorable listings, score them, judge the fit of those whose stars let them through, print the shortlist | Investigate, Fit, Shortlist |
| find and rank | the two above side by side: a listing is researched and scored as soon as it is read | Sweep, Investigate, Fit, Shortlist |
| prepare or send submissions | hand over a listing from the shortlist, then submit | Target, Submit |
| apply a changed condition, weight or prompt | settle again, go back to fill, or judge one turn again, only what the change touches | Conditions and the rule of work, Fit |
