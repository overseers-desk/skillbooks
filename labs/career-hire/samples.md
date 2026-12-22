# Putting CVs where the owner reads them

When a batch of CVs is for the owner to read, each goes into Dropbox as one PDF, in the folder

`3 Applications, e.g. VISA/Job Applications/Samples, HIRE <version>/<yyyy-mm-dd>/`

The version is the one named in the comment that closes the CV's Markdown, and the date is the day the batch is put there. The samples are for the owner alone, and none of them is sent to an employer.

**The PDF** opens on a page about the job, and the CV follows it. The page gives, from the listing's row in the campaign's registry: the link, the publisher, the location, the stars, the chance, the parts of the value, the unmet requirements and Fit's reasoning. It closes on the versions the CV was made with. The registry does not hold the stars and the chance; `pipelines/listing-sifts/bin/shortlist.py <campaign> --all` prints them. The page is written in Markdown and typeset as the CV is, and `pdfunite` joins the two.

**The name** is `<id> <publisher> - <title> - <stars> stars - <chance>% chance.pdf`. A CV revised after it was put there replaces its PDF.
