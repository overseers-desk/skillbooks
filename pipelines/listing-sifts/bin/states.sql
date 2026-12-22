#!/usr/bin/env -S sqlite3 :memory: -batch -init
-- Print how many listings of a SIFTS campaign are in each state. Run it in the campaign directory; it takes no argument and writes nothing.
-- No column holds a state: a listing's state is the first WHEN below that holds.
.bail on
.mode ascii
.separator "\t" "\n"
.import registry.tsv registry
.import "|echo id; ls listings | sed 's/[.]md$//'" listing_file
.import "|python3 \"$(dirname \"$(ps -o args= -p $PPID | sed 's/.* -init //')\")/shortlist.py\" . --all 2>/dev/null | cut -f1" shortlist
.import "|python3 -c 'import yaml; print(\"id\", *[c[\"id\"] for c in (yaml.safe_load(open(\"campaign.yaml\")).get(\"read\") or {}).get(\"conditions\") or []], sep=chr(10))'" read_condition

-- Whether an AI has read the listing. The registry has no column for it: a listing file shows it, except where a `read` condition, which a program checks, removed the listing.
CREATE TABLE listing AS SELECT *, id IN listing_file AND removed_by NOT IN read_condition AS been_read FROM registry;

CREATE TABLE state AS SELECT CASE
    WHEN attempt LIKE 'submitted%'                THEN 'submitted'
    WHEN removed_by <> '' AND NOT been_read       THEN 'dismissed'
    WHEN removed_by <> '' AND been_read           THEN 'unscorable'
    WHEN alive = 'no'                             THEN 'closed'
    WHEN chance_base <> '' AND id IN shortlist    THEN 'shortlisted'
    WHEN chance_base <> ''                        THEN 'discarded'
    WHEN been_read                                THEN 'scorable'
    ELSE                                               'readable'
  END AS state FROM listing;

.mode list
.separator "\t" "\n"
WITH names(n, state) AS (VALUES (1,'readable'), (2,'scorable'), (3,'shortlisted'), (4,'submitted'), (5,'dismissed'), (6,'unscorable'), (7,'discarded'), (8,'closed'))
  SELECT state, (SELECT count(*) FROM state WHERE state.state = names.state) FROM names ORDER BY n;
.exit 0
