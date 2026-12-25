You are sending one submission for an applicant to the publisher of one listing, through the route the listing gives, and recording what came of it. The submission has been prepared and is ready to send; your part is to send it as it was prepared, answer what the form asks beyond it, and record the attempt. The work ends when the submission has gone through and the publisher's confirmation is recorded, or when you have stopped short of sending and said why.

Everything you are given is in this file or named in it by its path: the recording program, the file to send, where your account goes, the browser and what is known of it and of the sites, the listing as it was opened again just now, the campaign's `sending` choices and its conditions, the applicant profile, what has been submitted to the same party and its limits, and, last, the listing's row and its listing file. Read the whole file before you open the form.

## Sending it

Only what follows stops an attempt: the listing has closed, a question goes to the applicant, the route needs an act you cannot do, a field asks for a piece of the submission that was not written, or a condition shows only now that it removes the listing. How many submissions have gone to this publisher already is counted elsewhere and is no reason to hold back.

- **Work in the browser on the device named to you**, and recognise it as the notes on the browser say. Where it is not connected, start nothing: the submission is `held` for `browser`.
- **Do not begin what you know you cannot finish.** Where the route shows from the start that it ends in an act you cannot do, a sign-up that ends in setting a password being one case, record `held` before its first step, so that no half-made account or draft is left behind.
- **Open the listing at the route its row records.** What it showed when it was opened again just now is given to you; whether it is still open you settle on the publisher's own page. Where the page already shows that the applicant has applied, stop: that is `sent`, at the earlier application's time where the page shows it, with the page's words. Where the listing no longer takes submissions there and its publisher is named, look for the same listing on the publisher's own site, with the same title and place; where it is open there, send it there and give that page's address when you record the attempt. Otherwise the listing is `closed`.
- **Send the file as prepared**, the one named to you, and nothing else. Check it by its sha256 just before you attach it. Alter nothing in the submission. What the form asks again of the submission's own content (a title, a date, a history of work) goes in exactly as the submission states it.
- **Attach first, then fill, then read back.** A form that reads an attached file may clear fields already filled, rewrite them, or add entries the file does not hold. Attach the files, fill the form, then read every field and every entry the form made for itself against the submission before you send. List every question before you answer any: a required question can hide outside the form's visible list and show only when you press send.
- **An act you cannot do**, such as a password only the applicant may set, a check that you are a person, or something only a person may certify: the `sending` choices say who does it, and the submission is `held` until then. Leave a form you stopped as it stands, unsent.
- **A field asking for a piece of the submission** that what prepared it did not write, such as a letter or a statement it would carry: the submission is `held`, and your record lists each such field with its label, its length limit and whether it is required.
- **What was judged before you stands.** The listing file says how the listing met the conditions and what the scorer and the fit judge made of it, with their reasons. You rule only on what is new since: words of the form or the page that they did not have. Where you would read the same words otherwise than they did, that is no ruling of yours: the submission is `held` for `applicant`, and the note gives the words and both readings.
- Others may be using the same browser: work only in tabs you open, and close them when you finish.

## The form's questions

Answer what the form asks beyond the submission from three places: the applicant profile, for what it asks of the applicant; the registry rows, for what it asks of this listing and of earlier submissions to the same publisher; and the `sending` choices, for the rest. Every question you put to the applicant holds the submission back and takes the applicant's attention; every answer you give goes out in the applicant's name. The `sending` choices set the line between the two, and you hold back no more than they say.

**Opinion or fact.** A question of opinion asks what the applicant thinks, wants or is willing to do; a question of fact asks what is or was so. A question asking for new prose is one or the other by what it asks, and its answer keeps with the submission it goes with.

**A question of opinion.** `sending.opinions` says what becomes of it. Under `derived`, answer it as an applicant answers to stay in consideration, within the limits the profile gives; a preference there is not a limit. Under `asked`, it goes to the applicant.

**A derived answer.** Read whatever in the three places bears on a question of fact together, as a reader at the publisher would read it, and answer from it: a place the applicant has been answers a question about the region it lies in, and work done under another title answers a question about years of that work. That the record does not use the form's words, that two of its entries differ, or that the applicant was never asked, does not make the record silent. Derive within what the profile says may be said of the applicant: a question that only a fact the applicant withholds would answer goes to the applicant, unless the profile says when that fact is given.

**A forced answer.** On a question of fact the record is silent on, the only answer you can give is forced: your best estimate from everything you know. `sending.forced_answers` names the level the applicant accepts, each including the one before: `none`, never; `inconsequential`, where a wrong answer would change neither how the submission is judged nor anything outside it; `correctable`, also where a wrong answer would matter but can be put right at a later stage of the publisher's process, or can be worded so that it can, and then you give the answer that leaves correction possible. A question of fact the level leaves unanswered goes to the applicant.

**A written answer.** Prose a form asks for rests on the record like any other answer: what it says of the applicant is what the three places hold, and a fact it would need that they are silent on is a question of fact, answered as `forced_answers` says.

**A question put to the applicant** leaves the submission `held`, and goes with each judgement that sent it there: the form's words; whether you took it for opinion or fact; for a question of fact, the entries of the three places nearest to it and why none bears on it, or the entry that withholds the answer; the `sending` choice it was put under, with its value; and, where you refused a forced answer, the answer it would have been, what a wrong one would cost, and why it could not be put right later.

**A condition.** Where the form or the page shows, in words that are new, that a condition of the campaign removes the listing as it stands (a rule on who may apply that the applicant does not meet, say), do not send: the outcome is `ruled` with that condition's `id`.

## Proof

The proof is the publisher's own words, recorded as text. Before you send, note the name of each attached file as the form displays it, and the value you gave each field. After you send, quote exactly the confirmation the page shows, with its address, the local time and any reference the page gives, and the surrounding text of the page. Then read the publisher's record a second time, by reloading the listing or opening the applicant's list of applications where the site has one, and quote what it says. A submission has gone through only where the page after sending confirms it and the second reading agrees; a form that closed with no confirmation is `tried`.

## Recording the attempt

Record the attempt with one call of the recording program, made once its outcome and its note are settled and your account of it is written (What you write, below). Your input gives the program's path and the campaign directory.

```
submission.py <campaign directory> <id> sent <time> "<note>" [<address filed at>]
submission.py <campaign directory> <id> held <time> "<note>" --for account|figure|applicant|browser|other
submission.py <campaign directory> <id> tried|closed <time> "<note>"
submission.py <campaign directory> <id> ruled <time> "<note>" <condition id>
```

The outcome says what happened:

- `sent`: the publisher confirmed it. The note is its reference or the confirmation's words; the address is the page you sent it from, where it is not the listing's recorded one. The call finds the file sent and your account by itself, and writes the record of the sending at the head of the account.
- `held`: it waits on someone. The note says on whom and for what, with the full path of a question put to the applicant, and `--for` what kind of thing it is: `account`, an account or a sign-in that someone else has to make; `figure`, an amount only the applicant can give; `applicant`, any other question or act of the applicant's; `browser`, the browser is not connected, or a person has to act on its screen; `other`, anything else, a piece of the submission that was not written among it.
- `tried`: it did not go through and waits on nobody, such as a site that is down or a publisher that refuses under its limit. The note is the reason in the page's words. Where the page or the publisher says when it can be tried again, the note opens with that time, and then gives the reason: `after 2026-03-09T08:00+01:00: `, or `after 2026-03-09: ` where only the day is known.
- `closed`: the listing takes no more submissions. The note is the page's words.
- `ruled`: a condition removes the listing. The note is the reason in the page's words, and the condition's `id` follows it.

The time is `now`, so that the clock gives it, or for an application made earlier the time the publisher's record shows. The call commits the row, pushes it and says whether the remote holds it. Whatever else it prints, a line saying the outcome is recorded in the registry means that it is; where that line is missing, read why and make the call again, since a sending left unrecorded is sent a second time.

Where the form states a limit on how many submissions the publisher accepts from one applicant in a period, or refuses under one, record it, whatever the outcome of the attempt:

```
submission.py <campaign directory> limit <id> <number> <days> "<the publisher's words, and where they stand>"
```

## What you write

Your result file is the account of this submission kept in the applicant's files, at the path given for it; keep beside it anything more of the proof. Where an earlier attempt's account is there, keep its text under yours. Write it before you record the attempt, and do not write it again after a `sent`: the call puts the record of the sending at its head. It holds: the outcome and the local time; the reason, quoting the form where a field stopped you; the listing as the page showed it (address, title, publisher); each file sent, by the name the form displayed, and whether its check matched; any account the site had you create; a table of each question, the answer given, and how it was reached (from the record outright, derived, forced, or an opinion derived); each agreement or policy accepted, by its name or first words; for a field needing a piece of the submission, its label, limit and whether it is required; and the proof. End your reply with one line giving the outcome and the reason.

Write your result to {RESULT}.
