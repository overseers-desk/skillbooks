# SIFTS

SIFTS finds the published calls an applicant could answer (job postings, grant calls, calls for papers, tenders) and records every one it finds. It reads those that meet the applicant's conditions, researches their publishers, and scores each on what it is worth to the applicant and how likely the applicant is to be chosen. It then computes a shortlist and submits to it. Every judgement can be traced to a saved copy of the listing, and a change of the applicant's mind is answered by recomputing, not by reading again. The campaign's files stay in the applicant's own repository.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `python3`, with PyYAML | program | the pipeline's programs, in every run | depends |
| `pandoc` | program | `bin/fetch.py`, opening listings | depends |
| `mlr` (Miller) | program | agents writing a table other than the registry | depends |
| `flock` | program | agents writing a table others may write at the same time | depends |
| /serialised-browsing | skill | `bin/fetch.py`, opening a listing in a browser or through a site's skill | recommends |
| a site's own skill, where one exists for a source | skill | `bin/fetch.py`, the search planner | recommends |

## Starting a run

Whoever runs SIFTS reads `methodology/sifts.md`, which gives the jobs and their order. A campaign is a directory in the applicant's own files; `specs/working-folder.md` gives its layout.
