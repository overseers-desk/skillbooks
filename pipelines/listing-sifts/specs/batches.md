# Batches

`bin/batches.py` prepares the input of the condition checker, the reader, the researcher, the scorer and the fit judge, and writes back what they return. It prepares the submitter's input too, one listing at a time; the submitter records its own outcome. This file gives the form of the input and the result files, so that the jobs' prompts and the program agree. When the runner calls the program is in the methodology.

## Where batches are kept

A batch's input file is `batches/{job}-{stamp}-{n}.md` in the run directory (`working-folder.md`), where `{stamp}` is the date and time it was prepared and `{n}` its number among the batches prepared then, and its result file is the same name ending `.jsonl`, written by the agent. The submitter's is `data/batches/submitter-{id}-{stamp}-{n}.md` in the working directory, and its result file is the account of the listing's submission. Nothing else records a batch: a row's state is read from its registry row and its listing file alone, so a batch whose results never come back leaves its rows where they were, to be drawn again. The submitter's is the exception, since what its agent did cannot be taken back: a listing that has an input file was drawn, and is not drawn again while the file keeps its name and the listing is not recorded as sent. The file opens, after the prompt, with the listing's id and with when and by which session it was drawn. `bin/submission.py` adds `.settled` to its name once an outcome settles the draw (the methodology, Submit); after a `sent` it leaves the name, since the row says it. It reads the file sent, its sha256 and the account's path back from the same file.

## The finds file

`bin/enter.py match` writes the new finds to `data/finds/{name}.tsv` in the working directory, where `{name}` is the searches file's name (`specs/searches.md`). It has the searches file's header and one line for each find the registry did not hold, the line as the searches file gave it; `key` is the find's key in the batch, and the condition checker's result file names it. A find with no `url` is left out of the file and listed to the runner.

## Which rows a batch takes

`prepare <job>` draws the rows waiting for the job in random order from all that wait, so that two runs preparing at once seldom draw the same row, and fills one batch after another. With `--ids FILE` it draws only from the rows whose ids the file lists, which `bin/registry.py` can select by any of its columns.

| Job and argument | What it takes |
|---|---|
| `condition-checker --finds FILE` | the new finds `bin/enter.py match` left in FILE, each by the key that file gives it; these are not rows yet |
| `condition-checker --again ID[,ID…]` | every row removed by one of the named conditions, and every row neither removed nor closed: each with its listing description, or with its columns where it has no listing file |
| `reader` | rows in `reading` |
| `researcher` | unsent, unclosed scorable rows with no source background; of a publisher or an account new to `publishers.jsonl`, one row, the others waiting for its research |
| `scorer` | unsent, unclosed scorable rows with no `value` and with a source background; with `--fill`, also the scored rows Fit goes back to (the methodology, Fit); with `--redo`, also every scored row |
| `fit-judge` | rows with a `value` and no `fit` whose stars meet every `shortlist` condition that rests on them alone, or, with `--stars-from N`, are N or more; with `--redo`, also those that have a `fit` |
| `submitter --device ID` | the first staged listing of the ranking that is not drawn, or the first staged one of `--ids` (the methodology, Submit) |

No row that is removed, closed or submitted to is drawn for the researcher, the scorer or the fit judge.

A batch of the condition checker ends at 50 listings or about 100,000 characters, and one of the reader at 50 listings or about 170,000 characters, whichever comes first, unless the runner gives other limits; a batch of result lines ends at the characters alone. A listing that would carry a batch past a limit opens the next batch, and one larger than the limit goes alone. A batch of the researcher or the scorer holds as many listings as the runner names with `--size`. A batch of the fit judge ends at 40 listings, or the number `--size` names, or at about 85,000 characters.

## The `read` conditions

Before an opened page goes into any batch, `prepare` settles the campaign's `read` conditions on it, as the methodology says their words are matched. A page that fails one goes into no batch: the program saves the whole page as its listing description with a closing line naming the condition and the words it lacked, then puts the condition's `id` in `removed_by`. `--again` naming a `read` condition settles it the same way on the listing descriptions, and hands a row it no longer removes to the condition checker with the `score` conditions reading settles.

## The input file

1. The job's `prompt.md`, without its last line.
2. The items its `handed.md` lists, each under a heading `## ` naming it, as they stand: a part of the configuration as YAML; the applicant profile's entries a condition or a choice names, as the profile holds them; a file of the pipeline, such as the kind's knowledge file, whole. A file the agent reads with its own tools is given by its path.
3. `## The listings`, and under it, for each listing, a heading `### {key}`, a line saying which text follows (`Text: result line`, `Text: opened listing`, `Text: listing description` or `Text: listing file`; a row removed unopened is given as a result line), then:
   - for a find: the values the source's results showed, a `column: value` line each;
   - for a row: its filled columns, a `column: value` line each, then, for an opened listing, the page with each line prefixed by its number and `| ` (`12| text`), a page saved as JSON being first written out as text, each field under its name, and numbered as written; and for a listing description, the listing file's "Listing description" section;
   - for the researcher and the scorer (`Text: listing file`): the row's filled columns, then the listing file's sections up to its Fit section; for the scorer also a line `judge:` naming what is asked, the things it judges whose place in `value` is empty, and with `--redo` all of them, the `value` the row holds then being left out;
   - for the submitter (`Text: listing file`): the row's filled columns, all of them, then the listing file after its front matter, its Fit section included;
   - for the fit judge (`Text: listing description`): `title`, `on_behalf_of` and `location`, then the listing file's "Listing description" section without its closing lines;
   - for a listing whose first source copies (the configuration's `republishes`), except in the fit judge's batches, a line `Copy: found at a source that republishes listings published elsewhere`.
4. `## Your result file`, and under it the keys a line of the result file may hold, separated by commas, in the order of the tables below; none for the fit judge, whose prompt gives them, nor for the submitter, whose result file is no JSON.
5. The prompt's last line, with `{RESULT}` replaced by the result file's path.

## The result files

A result file is JSON Lines, in UTF-8: one JSON object on each line, one line for each listing of the batch, in any order, its keys the names below, every value a string unless said otherwise. `key` is the one every line has; a key with no value may be left out, and means the same as an empty one. `apply` and `bin/enter.py enter` read a line by its keys, so no value can stand in another column. A line that is not valid JSON, or has no `key`, is reported and its listing left as it was; a key the batch did not hold is ignored, and a listing with no line is left as it was. `apply` names the listings of the input that the file left out.

### The condition checker's

| Key | Holds |
|---|---|
| `key` | the listing's key as the batch gives it: the registry `id`, or the key of a find |
| `removed_by` | the `id` of the first condition handed that the listing fails; empty where it fails none |
| `words` | for a removal, the text's own words it rests on, quoted, then the reason in a few words |
| `note` | anything a person should check, in one short line |

### The reader's

| Key | Holds |
|---|---|
| `key` | the registry `id` |
| `page` | `listing`, `closed`, `not a listing` or `not the listing` |
| `lines` | for a listing, the numbers of the page's lines that are the listing's own text, as ranges (`12-87`), separated by commas |
| `title`, `source_name`, `on_behalf_of`, `date_posted`, `location`, `route` | as `registry.md` and the kind's spec define them, from the page |
| the kind's columns its spec marks as written by Sweep, in the spec's order | as the spec defines them |
| `limit` | a limit the listing states on submissions from one applicant, over all its publisher's listings: the number, `/`, the period in days, a space, and the listing's words in quotation marks (`2/180 "…"`) |
| `removed_by` | the `id` of the first condition reading settles that the listing fails; empty where it fails none |
| `words` | for a removal, the page's own words it rests on and the reason; for any `page` other than `listing`, what shows it |
| `estimated` | for each value estimated to settle a condition, the column, `: ` and the basis in one sentence, several separated by ` ; ` |
| `note` | anything a person should check, in one short line |

### The researcher's

| Key | Holds |
|---|---|
| `key` | the registry `id` |
| `row` | an object of the columns the research changes, each with its new value, empty to empty it |
| `source_account` | the publisher's page or account on the platform hosting the listing |
| `public` | what holds for any listing of the publisher, in Markdown, or `held` where the research its batch showed stands |
| `notes` | what concerns this listing alone, in Markdown |
| `removed_by`, `words` | as the condition checker's |
| `closed` | the words that show the listing closed at its publisher's own address; empty otherwise |
| `others` | a list of the publisher's other open listings met on the way, each with `url`, `title` and `source_name` |
| `note` | anything a person should check, in one short line |

### The scorer's

| Key | Holds |
|---|---|
| `key` | the registry `id` |
| `judged` | an object with an entry for each thing asked, by its name; each entry an object of `figure` and `why` |
| `notes` | the key judgements, with each estimate and its basis |
| `model` | the id of the model that scored |
| `note` | anything a person should check, in one short line |

### The fit judge's

| Key | Holds |
|---|---|
| `key` | the registry `id` |
| `subject` | how far the listing's subject matter is something the applicant has worked in, a whole number from 0 to 100 |
| `role` | how well the applicant could carry out what the role has to do, a whole number from 0 to 100 |
| `why` | what decides it, in one or two sentences |

## What `apply` writes

`apply <job> <result file>...` reads the result files and the input file beside each, and changes the registry in one write for them all. A listing that two of their lines judge is written from the first. Both `apply` and `bin/enter.py enter` check decoded result fields, including nested values and notes, against the profile entries in `withheld`. A match in any case leaves the listing unchanged. The refusal identifies the listing and omits the private words.

Every registry change goes through `lib/registry.py`. Each change restates `submission`, `removed_by` and the columns it replaces. The scorer and fit judge also check both `value` and `fit` against the row they read when applying the batch, including with `--redo`. A changed row keeps its evidence. A batch that shows a column the registry no longer has is refused.

Under the registry lock the program checks which changes still apply, writes their listing descriptions or Fit sections, then replaces the registry. If a reader stops before the replacement, the row stays in `reading`. Replaying the result replaces any description left by that attempt. Research adds the source background after the row is written. A limit is written to its party's row of the limits file, under the registry's lock; one for a party that has another is said and not written. `apply` prints a count for each outcome, for the condition checker each listing whose condition changed (`settled`, the key, the condition or `cleared`, the words), the keys it left alone, the listings the result file left out, and the lines of the file it could not read.

The listing file it writes has its front matter from the row and the page (`fetched` and `fetch_method` from the `fetched:` and `fetched_by:` lines `bin/fetch.py` wrote into the page's head), the page's named lines as its listing description (the whole page where `lines` is empty), and its closing lines as `specs/listing-file.md` gives them: `Removed by {id}: {words}`, `Estimated {column} {value}: {basis}`, `Reader's note: {note}`, and for a copy `Read as a copy at {url}.`

| Job | Result | What `apply` writes |
|---|---|---|
| condition checker, `--again` | removed | `removed_by`, where the row had none or one of the conditions handed; the listing file's closing line for it |
| | stands | `removed_by` cleared where it named one of the conditions handed; that closing line taken out |
| condition checker, `--finds` | | nothing: `bin/enter.py enter` reads the result file and enters each find with the `removed_by` its line gives |
| reader | `listing` | the listing file, then the values given, `route` as `none stated` where none is, or as the page's `Apply:` line gives it where the reader's names no listing, or only the page itself (`specs/listing-file.md`), `removed_by` where given, then a limit as its party's row of the limits file |
| | `listing`, and another row holds the same listing | as above; and the one of the two rows that repeats the other, be it the row read or the one held before, gets `removed_by` `same_listing`, and a line of its `notes_sweep` and its listing file's closing line name the row that stands, which gains the repeat's sources and any value it lacks (the methodology, "Listings and their identity"). The repeat is removed only where the row that stands does once the rest is written; otherwise it is left as it was, and said |
| | `closed` | `submission` `closed`, its time and session, and `words` as `notes_submission` |
| | `not a listing` | the row taken out of the registry, and its saved page deleted |
| | `not the listing` | the saved page deleted and the words added to `notes_sweep`; the row waits to be opened again |
| researcher | `public` given | the values given, then the source background, `held` replaced by the text held, with `source_account` in the front matter |
| | `public` given, whatever becomes of the listing | a line of `publishers.jsonl`; for `held`, only where the listing's account is new to it |
| | removed, or `closed` given | the values given; for a removal, the listing file's closing line for it, and for a closed listing the same four cells as the reader's |
| | a new `url` whose listing another row holds | nothing; the pair is printed for the runner |
| scorer | | the Fit section, its rows for what was not asked kept as they were; then the figures in their places in `value` and, where everything it judges was asked, `notes_fit` |
| fit judge | | the Fit section's line for `fit`, the rest of the section kept as it was; then `fit` |
