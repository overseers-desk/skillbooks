# SIFTS Campaign Directory Structure

**Applies to:** setting up a new SIFTS campaign for an applicant

## Layout

```
{name}.sifts/
  campaign.yaml               # the applicant's choices, and where the applicant profile is
  registry.tsv                # SIFTS registry
  {party}-limits.tsv          # publishers' limits on submissions, where the kind has them; the kind's spec names it
  publishers.jsonl            # research on publishers, a line each time one is researched: name, account, researched (date), public
  listings/
    {id}.md                   # one per listing that was read, named by its registry id
  applicant-profile.md        # only if the profile lives here (the methodology, "The applicant profile")
  submissions/{id}/           # the submitter's account of each attempt, where `sending.records` names no other folder; a sent one opens with the record of the sending
  data/                       # what programs and agents write in a run, ignored by version control
    pages/{id}.md             # a listing's page as bin/fetch.py saved it ({id}.json for a skill's answer)
    fetch.log                 # append-only record of each run of bin/fetch.py: start, progress, end
    fetch.lock                # held by the run of bin/fetch.py that opens pages or searches, with its pid
    batches/                  # the inputs and results of agents' batches (specs/batches.md), and for each batch what its agent's process printed ({batch}.call)
    transition-{name}.lock    # held by the run of bin/transition.py that is working a state, or searching, with its pid
    transition-{job}.ids      # the listings such a run handed on to a job (reader, researcher, scorer, fit-judge)
    transition-open.ids       # the listings such a run handed on to the opening of pages
    transition-shortlisted.queue.tsv   # the listings whose submission is to be written, for the configuration's `submissions.command`
    transition-shortlisted.at_once     # the number of submissions that command is to write at once
    transition-shortlisted.log         # what that command printed
```

A campaign is one applicant's evaluation of one kind of listing, kept in one such directory. The directory sits in the applicant's own files, at a place the applicant chooses, and SIFTS writes nothing outside it but the submitter's accounts, where the configuration's `sending.records` names another folder.

`data/` holds what a run works from and through and does not keep: what a search returned, the pages opened, agents' inputs and what they return. The record is the registry, the listing files, `publishers.jsonl` and the limits file, so `data/` can be emptied between runs at the cost of opening pages again. Anything else kept in the directory is the applicant's own.

## What the command that writes submissions is given

`bin/transition.py` starts the configuration's `submissions.command` in the campaign directory, and keeps two files current while it runs, so that a command that reads them on each of its passes needs no restart.

- **The queue**, a TSV with a header line: `id`; `title`; `on_behalf_of`; `listing`, the full path of the listing file; and `sent`, the ids, separated by spaces, of the listings of the same party whose submission was sent and is on file. Its rows are the shortlisted listings with no submission written, the held ones among them, in the shortlist's order. A listing leaves it once its submission is written, and it is emptied to its header where `at_once.shortlisted` is 0: the command then starts none, and ends when the ones it is writing are written.
- **The number**, a file holding how many submissions to write at once.

The command opens each listing again as its first act for it, with `bin/fetch.py <campaign-directory> check <id>`, and writes none for a listing that answers `closed`. It leaves each submission where `submissions.written` looks for it, whole at once, since a file found there counts as a submission written.

## The record of a sending

The submitter's account of an attempt is a file in the listing's folder, `{records}/{id}/` or `submissions/{id}/`. Where the attempt was sent, the account opens with one record of the sending, a YAML block between two `---` lines, which `bin/submission.py … sent` writes once the row is written; the form's questions and answers follow it. Its fields, in this order:

- `id`: the listing's registry id
- `outcome`: `sent`
- `at`: the time of the sending, as the row's `submission_at` holds it
- `session`: who recorded it, as the row's `submission_session` holds it
- `route`: where it was sent: the address filed at where one was given, and otherwise the row's `route`
- `file`: the full path of the file sent, as `--file` gave it
- `sha256`: the sha256 of that file's bytes
- `commit`: the last commit that changed the file `submissions.written` finds for the listing, in the repository that holds it: the text the file sent is made from, since a file made again from the same text may not hash the same. It is followed by `+dirty` where that file has changes not committed, and is empty (null) where `submissions.written` finds no file for the listing or no commit of it is found; the program says which, and records the sending all the same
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

## Naming convention

Campaign directories are named `{name}.sifts`, where `{name}` is the applicant's lowercase-hyphenated name for what is being evaluated. The `.sifts` suffix identifies it as a SIFTS campaign directory. Examples:

- `jobs.sifts`: job listings
- `grant-calls.sifts`: grant calls
- `conference-cfps.sifts`: calls for papers
- `tenders.sifts`: public tenders

## Campaign configuration

`campaign.yaml` holds this campaign's choices: the applicant's, and any a phase had to make. Its keys are defined in `campaign-schema.yaml`. It says what kind of listing the campaign evaluates and for whom, where Sweep looks and what it searches for there, the conditions a listing has to meet at each stage, what the applicant weighs in a listing, on what scales and by what formula, and how the shortlist is computed. What is true of every campaign of its kind is in the kind's files under `knowledge/` and `specs/` and is not repeated in `campaign.yaml`. Nor is what the applicant profile holds. A choice whose condition or reason is a fact of the applicant, or a decision of the applicant's about its own circumstances (where it will work, what it will disclose), names the profile's entry for it, by the file as `applicant_profile` lists it and the entry's identifier there, and states nothing the entry holds, in whole or in part. How a form is filled is a choice about sending, under `sending`: what is declined, ticked, accepted or handed to someone, though the answer given be a fact the profile holds. A choice about listings that turns on no particular entry (where to search, what a score is worth, a floor) names none, and neither does Fit's reading of the applicant's record as a whole against a listing's requirements. Whoever reads the configuration, a phase or anyone else, reads the entries it names as part of it.

A choice a phase needed and did not find in the configuration is written into it and named under its `unconfirmed` key, for the applicant to agree with or correct. Until the applicant does, every phase acts on it as on any other choice.

## What does not belong in the campaign directory

Nothing from the pipeline's folder is copied into a campaign directory.
