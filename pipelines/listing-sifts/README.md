# SIFTS

SIFTS finds the published calls an applicant could answer (job postings, grant calls, calls for papers, tenders) and records every one it finds. Of those that meet the applicant's conditions, it reads all but the ones whose title and place make them unlikely to be wanted, researches their publishers, and judges what each is worth to the applicant and how well the applicant fits it. It then computes a shortlist and submits to it. Every judgement can be traced to a saved copy of the listing, and a change of the applicant's mind is answered by recomputing, not by reading again. The applicant chooses where to keep the campaign’s records.

## Requirements

| Needs | Kind | Used by | Level |
|---|---|---|---|
| `python3`, with PyYAML, and SQLite 3.42 or later in its `sqlite3` | program | the pipeline's programs, in every run | depends |
| `pandoc` | program | `bin/fetch.py`, opening listings | depends |
| `mlr` (Miller) | program | agents writing a table other than the registry | depends |
| `claude`, signed in | program | `bin/transition.py`, calling agents | depends |
| `systemd-run`, with `loginctl enable-linger` | program | `bin/transition.py --detach`, for a run that goes on without the session | recommends |
| `git`, 2.40 or later | program | the programs that write the campaign's record, where the working directory is kept in git | depends |
| `flock` | program | agents writing a table others may write at the same time | depends |
| /serialised-browsing | skill | `bin/fetch.py`, opening a listing in a browser or through a site's skill | recommends |
| a site's own skill, where one exists for a source | skill | `bin/fetch.py`, the search planner | recommends |

## Starting a run

Pass the folder containing `campaign.json5` to each command. `specs/working-folder.md` gives the layout. For a campaign already under way, start with

```
bin/transition.py <campaign-directory>
```

which prints how many listings are in each state, how much of the work is ready, what is running and how it goes, and what waits for a person. `methodology/states.html` shows what the states are.

**Use `bin/transition.py` for a state's work, however much of it waits.** It calls the other programs in their order and an agent on each batch, commits what came back, and ends by itself, saying why:

| To | Call `bin/transition.py <campaign-directory>` with |
|---|---|
| sweep every source, or some searches of one | `search`, or `search --source NAME --search 3,5-7` |
| open and read what was found, and score it | `opening reading scoring` |
| open pages only, and read them later | `opening` |
| have the submissions of the shortlist written | `shortlisted` |
| leave any of these to go on without you | the same, with `--detach`, and `--until 07:30` where it is to end by a time; `--auto` in place of the names works every state the campaign lets run |
| be told when it ends | `--wait` |
| let it end sooner; cut it off at once | `--until now`; `systemctl --user stop` and the unit shown beside it, or `kill` and its pid |
| know what became of the listings, what was answered in sending them, what each search brought, how the opening goes | `report`; `report --answers`; `report --searches`; `report --fetching` |

**Call a single program for one step it does not take:**

| To | Call |
|---|---|
| count the listings in each set, or list the members of one | `bin/sets.sql <campaign-directory> [<set>]` |
| see why each listing of a state is there, and when a shelved one comes back | `bin/states.sql <campaign-directory> <state>` |
| see what the cut-off on the assay loses | `bin/states.sql <campaign-directory> assay` |
| enter what an earlier run's searches returned, or say that it is not to be entered | `bin/enter.py <campaign-directory> take <searches file>`, or `leave "<why>" <searches file>...` |
| see whether listings read long ago are still open | `bin/fetch.py <campaign-directory> check --ids <file>` |
| judge a condition again after its wording changed | `bin/batches.py <campaign-directory> prepare condition-checker --again <condition>`, an agent on each batch, then `apply` |
| settle the listings that the registry holds in more than one row | `bin/enter.py <campaign-directory> repeats`, with `--dry-run` first to see them |
| settle the conditions a value decides, after one changed | `bin/conditions.py <campaign-directory>` |
| send a submission, and record what came of it | `bin/batches.py <campaign-directory> prepare submitter --device <id>`, then `bin/submission.py` |

Each program's `--help` gives the rest. No script is written for a campaign: what differs between campaigns is in its `campaign.json5`, and a step that seems to need one is a gap in these programs.

`methodology/sifts.md` is ordered by phase. Its sections "The jobs", "The programs" and "The registry, workflow states and sets" serve every request; the rest depends on what was asked:

| Asked to | Work | Sections |
|---|---|---|
| start a campaign | set up the directory with the applicant, then sweep | The campaign directory |
| find new listings (sweep) | each source's six steps | Sweep |
| rank what has been found | research the publishers of listings in `scoring`, score them, judge the fit of those whose stars let them through, print the shortlist | Investigate, Fit, Shortlist |
| find and rank | the two above side by side: a listing is researched and scored as soon as it is read | Sweep, Investigate, Fit, Shortlist |
| prepare or send submissions | hand over a listing from the shortlist, then submit | Target, Submit |
| apply a changed condition, weight or prompt | settle again, go back to fill, or judge one turn again, only what the change touches | Conditions and the rule of work, Fit |
