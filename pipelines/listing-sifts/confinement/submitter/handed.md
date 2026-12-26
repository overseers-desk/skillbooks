What the submitter is handed, for one listing. `bin/batches.py prepare submitter` draws the listing and writes all of this into one file, whose path is all the submitter is given.

- `prompt.md`, its last line naming the listing's account as the result file
- the listing's id, with its title and party, and when and by which session it was drawn
- the full paths of `bin/submission.py` and of the campaign directory
- the file to attach, with its sha256; the text it is made from; and the names of what lies beside them, as what prepared the submission left it
- the account's path, as `sending.records` gives it, and whether an earlier attempt's account is there
- the browser: the device, and the text of the file `sending.browser_notes` names
- what the listing's address showed when it was opened again for this input: open, closed or not opened, with the page's text or the words that show it
- the configuration's `sending` choices, under a line that says for whom they are written; its `score` conditions, and the entries of its `other` and of the applicant profile they name
- the paths of the files `applicant_profile` lists
- the registry's rows of the same party (`on_behalf_of`) to whose submission something happened; how many submissions that party was sent, in its period where it has one, and its limit, with how many more it takes now
- the listing's registry row and its listing file, with what the scorer and the fit judge said of it
- a browser, in which it works only in the tabs it opens, and access to the applicant's mail, for a code a form sends to it and for the publisher's message after a submission

Not handed: the methodology, what the applicant weighs and the rest of the configuration, the shortlist, other listings' files, and the other jobs' prompts. It changes no other file of the campaign, and writes nothing outside the account's folder but through `bin/submission.py`.
