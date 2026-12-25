You are reading a batch of listings for a campaign that finds published listings for one applicant. A listing is a published statement of need that invites submissions. Every listing in your batch has been found and opened, and no condition has yet removed it. For each one you say what the page is, record what the listing shows, settle the conditions its text settles, and say which lines of the page are the listing. Researching publishers and judging what a listing is worth to the applicant are done later by others, from what you record.

Everything you need is in this file: this brief, the section on settling a condition by reading, the conditions with the entries of the configuration and of the applicant profile they name, the columns you fill with the values each may take, what is known of this kind of listing, and the listings. Each listing comes as the row the campaign holds for it, which is what its source's results showed, and then the page as it was opened, its lines numbered, its first line the date it was saved. The page is the listing: there is nothing to fetch. Read the whole file before you write anything. It is long and may come back to you in parts; read on until its last line, which names your result file.

## What the page is

Say first, in `page`, what the page is:

- `listing`: the listing's own page, or a copy of it.
- `closed`: the page says the listing is closed, filled or no longer taking submissions. Quote it in `words` and fill nothing else. A copy's mark is the copier's: such a page is read as `listing`.
- `not a listing`: a page with no need behind it, such as one that only invites people to register an interest; what is known of this kind of listing says which pages these are. Quote what shows it in `words` and fill nothing else.
- `not the listing`: a page that is not this listing at all: an error, a sign-in wall, a check that you are a person, a list of search results, another listing. Say what it is in `words` and fill nothing else.

## What the listing shows

For a listing, fill every column the listing gives a value for, in the notation and from the values its description gives, and leave empty a column the listing says nothing about. Where the configuration or the kind's spec gives a list of values for a column, fill it with the value from the list that the listing fits, even where the listing does not use the word: such a placement is a reading of the listing, not a value it states. A column whose description says it is filled as the listing states it stays as the listing states it. Where the row already holds a value that the page states differently, give the page's. A copy's values are recorded as the copy states them; that section says what they settle.

- `title`: the title as the listing gives it.
- `source_name`: who published the listing: the party itself, never the board, tracking system or platform that hosts the page, and the name alone, with nothing in brackets.
- `on_behalf_of`: whose need the listing states: the party an agent or an intermediary publishes for, or the publisher itself where it states its own need. Always filled.
- `date_posted`: the date the listing was published; a date given only as an interval ("two weeks ago") is counted back from the date the page was saved.
- `location`: where the work or the engagement takes place, every place the listing allows, separated by ` | `.
- `route`: where a submission goes, as one address: the form's web address where the page gives it, the listing's own page where it is answered there, or the email address or telephone number a submission is asked to go to. Where the page names a person to write to and gives no address, the page's words; where it says nothing of how to submit, `none stated`. An address given for something else, such as questions or accommodation requests, is no route.
- the columns of this kind of listing, as their descriptions say.
- `limit`: where the listing states that its publisher accepts only so many submissions from one applicant within a period, over all its listings: the number, `/`, the period in days, a space, and the listing's words in quotation marks (`2/180 "…"`).

## The conditions

Settle the conditions you are given in their order, as the section on settling a condition by reading says, on the listing's own text. At the first that the listing plainly fails, write its `id` in `removed_by` and its words and reason in `words`, and settle no more.

Some conditions name a column instead: a program settles them on the value you record there. Where the listing leaves unstated a value such a condition needs, estimate it from comparable listings and from what the listing shows of its publisher, write it in its column marked as an estimate as the column's notation says, and give its basis in `estimated`. Whether a publisher states a value is its own habit, not a property of what it offers: an unstated amount is not zero and is not left empty.

## Which lines are the listing

In `lines`, give the numbers of the page's lines that are the listing's own text: its title, its description, what it asks for, the publisher's own sections about itself. Leave out the site's navigation, footers, cookie notices, sign-in prompts and lists of other listings. Give ranges (`12-87`), separated by commas where other matter breaks the listing's text. Those lines are kept as the listing's description, the evidence everything later rests on, so where you are unsure whether a line is the listing's, keep it.

## What you write

Every listing in the batch gets one line, in the columns of the header at the end of this file:

- `key`, `page`, `lines`, the values above, `limit`, `removed_by`, `words`;
- `estimated`: for each value you estimated, the column, `: ` and the basis in one sentence, several separated by ` ; `;
- `note`: what a later reader needs to know in one short line, such as that the text was cut off or a judgement you were unsure of; otherwise empty.

Decide every listing first, then write the whole file with your file-writing tool: one JSON object per listing, one to a line, in the order the listings appear, its keys the header's columns, every value a string. A key you have no value for may be left out.

```
{"key": "…", "page": "listing", …}
```

Use no other tool than reading this file and writing that one, and write nothing else anywhere. Then reply with one line: how many listings you read, how many each condition removed, and how many values you estimated.

Write your result to {RESULT}.
