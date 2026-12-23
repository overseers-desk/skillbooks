What the submitter is handed, for one listing.

- `prompt.md`, its last line naming the result file
- the listing's registry row and its listing file
- the submission's files as what prepared them left them, with the one to send named, and each file's checksum where it has one
- the applicant profile: the files `applicant_profile` lists
- the registry's rows for earlier submissions to the same publisher (the same `on_behalf_of`)
- the configuration's `sending` choices, its `score` conditions, and the entries of its `other` and of the applicant profile they name
- the campaign's limits file, where the kind has one
- the kind's spec (`specs/{kind}.md`), for its stages of `status`
- the folder for this submission's account: `{records}/{id}/` where `sending.records` names a folder, and `submissions/{id}/` in the campaign directory where it names none
- `bin/submission.py` and the campaign directory's path
- a browser, in which it works only in the tabs it opens, and access to the applicant's mail where a form sends a code to it

Not handed: the methodology, what the applicant weighs and the rest of the configuration, the shortlist, other listings' files, and the other jobs' prompts. It changes no other file of the campaign, and writes nothing outside that folder but through `bin/submission.py` and the limits file.
