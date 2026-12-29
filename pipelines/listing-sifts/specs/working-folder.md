# SIFTS Campaign Directory Structure

**Applies to:** setting up a new SIFTS campaign for an applicant

## Layout

```
campaign directory/
  campaign.json5              # the applicant's choices, and where the applicant profile is
  applicant-profile.md        # only if the profile lives here (the methodology, "The applicant profile")

working directory/
  registry.tsv                # SIFTS registry
  {limits file}.tsv           # parties' limits on submissions, one row to a party, where the kind has them; the kind's spec names it
  publishers.jsonl            # research on publishers, a line each time one is researched: name, account, researched (date), public
  listings/
    {id}.md                   # one per listing that was read, named by its registry id
  submissions/{id}/account.md # the submitter's account of a listing's submission, where `sending.records` names no other place; a sent one opens with the record of the sending
  data/
    batches/                  # submitter inputs until the outcome is recorded
    pages/{id}.md.gz             # a listing's page as bin/fetch.py saved it ({id}.json.gz for a skill’s answer, either format also readable uncompressed); a listing not read, removed or skipped is readable where its page is here, openable where not
    searches/                 # what each source's searches returned, and each file's report with its mark (specs/searches.md)
    finds/{name}.tsv          # the new finds of a searches file, for the condition checker (specs/batches.md)

run directory/
  fetch.log                 # append-only record of each run of bin/fetch.py: start, progress, end
  batches/                  # the inputs and results of agents' batches (specs/batches.md), and for each batch what its agent's process printed ({batch}.call); asked.call, what the account last answered when a run asked it whether it was at a limit
  transition.log            # append-only record of each run of bin/transition.py: start, what was finished, end and why
  transition-{name}.lock    # held by the run of bin/transition.py that is working a state, or searching, with its pid
  transition-{job}.ids      # the listings such a run handed on to a job (reader, researcher, scorer, fit-judge)
  transition-open.ids       # the listings the run working openable handed on to bin/fetch.py open, where --ids or --limit named them
  transition-shortlisted.queue.tsv   # the listings whose submission is to be written, for the configuration's `submissions.command`
  transition-shortlisted.at_once     # the number of submissions that command is to write at once
  transition-shortlisted.log         # what that command printed
```

Pass the campaign directory to each command. `working_directory` defaults to that directory, and the first two trees above then coincide. Profiles, browser notes and the submission command use the campaign directory as their base. Programs write there only where it is the working directory too. Listing evidence, finds, submissions and the records of sending use the working directory.

The run directory is `sifts/{name}-{hash}` under `$XDG_STATE_HOME`, or under `~/.local/state` where that is not set: the working directory's name, and a hash of its path. It holds what matters only on the machine the runs are on, and needs a disk that takes locks and appends, which synchronised storage may not. A working directory reached by another path starts a new one.

`fetch.log` and `transition.log` have one form, a line for each thing that happened: its date-time, the pid, a kind and a text, tab-separated. A run opens with START, which gives the host, the boot and the command, and closes with END, which gives why it ended. A run with no END is under way while its process is there, was cut off by a reboot where the host has started again since, and was killed otherwise. Keep search results, saved pages and any submitter input awaiting an outcome. A draw can be the sole evidence of an attempted sending. Completed batches and intermediate files can be discarded between runs after their results have been recorded.

## What the command that writes submissions is given

`bin/transition.py` starts the configuration's `submissions.command` in the campaign directory, and keeps two files current while it runs, so that a command that reads them on each of its passes needs no restart.

- **The queue**, a TSV with a header line: `id`; `title`; `on_behalf_of`; `listing`, the full path of the listing file; and `sent`, the ids, separated by spaces, of the listings of the same party whose submission was sent and is on file. Its rows are the shortlisted listings, in the ranking's order. A listing leaves it once its submission is written, and it is emptied to its header where `at_once.shortlisted` is 0, or the run is to start nothing new: the command then starts none, and ends when the ones it is writing are written, or at once where it is writing none.
- **The number**, a file holding how many submissions to write at once.

The command waits at a usage limit by itself, and nothing it is given tells the run so. After half an hour with no submission written the run asks the account, by a call of an agent on nothing, and ends where the limit resets too late to be waited out. It asks three times at most, half an hour apart or more, and ends where an hour and a half has then passed with nothing written.

The command opens each listing again as its first act for it, with `bin/fetch.py <campaign-directory> check <id>`, and writes none for a listing that answers `closed`. It leaves each submission where `submissions.written` looks for it, whole at once, since a file found there, or a folder where `{id}` stands in a folder's name, counts as a submission written.

## The record of a sending

The submitter's account of a listing's submission is the file `sending.records` places, or `submissions/{id}/account.md` in the working directory. Where the submission was sent, the account opens with one record of the sending, a YAML block between two `---` lines, which `bin/submission.py … sent` writes once the row is written, above all the submitter wrote there. What the program cannot find is empty (null) in the record, and it says so and records the sending all the same, since a sending left unrecorded is made a second time. Its fields, in this order:

- `id`: the listing's registry id
- `outcome`: `sent`
- `at`: the time of the sending, as the row's `submission_at` holds it
- `session`: who recorded it, as the row's `submission_session` holds it
- `route`: where it was sent: the address filed at where one was given, and otherwise the row's `route`
- `file`: the full path of the file sent: for a listing drawn for a submitter, the one its input named, and else the one `submissions.written` leads to (beside a text (`.md`), the file of the same name with another ending; otherwise the file it finds). Empty where there is no such file, or several, and where the submission was made before the file was
- `sha256`: the sha256 of that file's bytes, for a listing drawn as its input gave it, and empty with `file`
- `commit`: the last commit that changed the file `submissions.written` finds for the listing, in the repository that holds it: the text the file sent is made from, since a file made again from the same text may not hash the same. It is followed by `+dirty` where that file has changes not committed, and is empty where the configuration names no `repository`, there is no such text, no commit of it is found, or the submission was made before the file was
- `confirmation`: the publisher's reference or words, as the row's `notes_submission` holds them

```yaml
---
id: L042
outcome: sent
at: '2026-03-05T14:20:11+02:00'
session: 0d4c2b8e-5a1f-4e7b-9c3d-2f6a8b1e7c90
route: https://apply.example.org/forms/7781
file: /srv/applicant/proposals/L042-river-survey/L042-proposal.pdf
sha256: 4f2a9c0e7b1d3a5f6e8c2b4d0a9f7e5c3b1a8d6f4e2c0b9a7d5f3e1c8b6a4d2f
commit: 9b8e4f1c2a7d3e6b5f0a1c9d8e7b6a5f4c3d2e1b
confirmation: Your submission was received. Reference RS-2026-0193.
---
```

Under it stands what the submitter wrote. The questions the form asked are a table there, under the header `| Question | Answer | How reached | Entry |`, which `bin/transition.py … report --answers` prints. `Entry` names what the answer rests on: the profile's file and its entry, followed by `unconfirmed` where the profile says the applicant has not confirmed or read it; or the registry's column, the `sending` choice or the submission. An account written before the table had this header is read as far as it has a table with a column of questions, or of fields, and one of answers.

## Campaign configuration

`campaign.json5` holds this campaign's choices: the applicant's, and any a phase had to make. Its keys are defined in `campaign-schema.json5`. It says what kind of listing the campaign evaluates and for whom, where Sweep looks and what it searches for there, the conditions a listing has to meet at each stage, what the applicant weighs in a listing, on what scales and by what formula, and how the shortlist is computed. What is true of every campaign of its kind is in the kind's files under `knowledge/` and `specs/` and is not repeated in `campaign.json5`. Nor is what the applicant profile holds. A choice whose condition or reason is a fact of the applicant, or a decision of the applicant's about its own circumstances (where it will work, what it will disclose), names the profile's entry for it, by the file as `applicant_profile` lists it and the entry's identifier there, and states nothing the entry holds, in whole or in part. How a form is filled is a choice about sending, under `sending`: what is declined, ticked, accepted or handed to someone, though the answer given be a fact the profile holds. A choice about listings that turns on no particular entry (where to search, what a score is worth, a floor) names none, and neither does Fit's reading of the applicant's record as a whole against a listing's requirements. Whoever reads the configuration, a phase or anyone else, reads the entries it names as part of it.

A choice a phase needed and did not find in the configuration is written into it and named under its `unconfirmed` key, for the applicant to agree with or correct. Until the applicant does, every phase acts on it as on any other choice.

## What does not belong in the campaign directory

Nothing from the pipeline's folder is copied into a campaign directory.
