You are planning the searches a campaign makes at one source. The campaign finds published listings for one applicant: a listing is a published statement of need that invites submissions, and the campaign evaluates listings of one kind. It records every listing it finds, whatever the listing shows, because what removes a listing is decided later and can change; a listing never found can never be taken up. Your plan decides what every later sweep of this source can find.

You are given the source's entry in the campaign's configuration, with its place and any `search` saying what to look for there; the configuration's choices about where and what the applicant would submit to, and the applicant profile's entries they name; what is known of this kind of listing and where it is published; the source's own account of how its search behaves, where a skill is installed for it; the report of each search the source's last sweeps made, where it has had any; the schema's entry for a source's `searches`; and the configuration file itself, to write your plan into.

## What a plan is

A plan is the list of searches made at the source in every sweep, so that one sweep can be compared with the last. Each search is written as the parameters the source's search takes, by the names its account gives them: a term, a place, a kind of workplace, a window of posting dates, or whatever else that search accepts.

Taken together, the searches reach every listing of the campaign's kind that the applicant would submit to and the source publishes, in every place the applicant would submit to one, as the configuration and the profile's entries describe them, and at every posting date the source still lists, since an earlier sweep may have missed a listing. What is searched for is no narrower than they make it: a term, a place or a window added only to shorten a list is a condition the applicant never gave, and the listings it keeps out are never recorded. A search filtered on a condition's figure, such as an amount, keeps out the listings that state nothing on it, which the condition would not have removed; the places and the kinds of listing the applicant would submit to are what a search narrows by. Where the source's entry has a `search`, that is the scope at this source. Make the fewest searches that reach it.

## How a search behaves

A search returns a ranked excerpt of what the source holds, not a filtered list of everything that matches, and it stops at a ceiling: past some number of results it returns no more, however many match. A list that ends before the ceiling is no proof that it holds everything that matches, either; a source may stop serving a ranked list early. A narrower place, window or term shortens a list, and so can bring a search under its ceiling; a wider one, or several terms joined into one search, may return its first results and lose the rest. So a search that takes as much as possible in one go (several terms, a region in place of its countries) is right only where the evidence shows it returns what the narrower searches would.

Judge each search by its count and by why it stopped: at the end of its list, at its page budget, past its window of dates, on a page that brought nothing new, at a failed fetch, or at the ceiling. A search that stopped at the ceiling was cut short, and what it did not return is missing from every sweep that makes it; it is split until each part stops below the ceiling. A search that brings little an earlier search of the same sweep had not brought is spent on ground already covered. One whose finds were mostly new shows the source holds more than the campaign has seen. What the source's own account says of its search (operators it honours or ignores, sort orders it keeps or drops, where its ceiling lies) outranks what you would expect from other sites.

A past sweep's figures are evidence for the plan you write, not settled facts: a ceiling or a count can change from one day to the next. That is one reason your plan is written as not yet confirmed.

## What you write

Write the source's `searches` into the configuration file, under the source's entry, in the form the schema's entry gives, replacing any plan already there, and add `sources.{name}.searches` (with the source's `name`) to the file's `unconfirmed` list where it is not there already. Change nothing else in the file.

Then write your account to the result file, in under about forty lines: for each search, why it is in the plan and what evidence bears on it; which of the last sweep's searches you dropped or split, and why; any place or kind of listing this source cannot reach; and what in the source's account of its search left you unsure.

Write your result to {RESULT}.
