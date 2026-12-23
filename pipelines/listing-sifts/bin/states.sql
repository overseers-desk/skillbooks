#!/usr/bin/env -S sh -c 'exec sqlite3 :memory: -batch -init "$0" </dev/null'
-- Print how many listings of a SIFTS campaign are in each state. Run it in the campaign directory; it takes no argument and writes nothing.
-- A submittable listing, told by the file of its submission, is counted as shortlisted. No column holds a state: a listing's state is the first WHEN below that holds.
.bail on
.mode ascii
.separator "\t" "\n"
.import registry.tsv registry
-- The ids shortlist.py, which lies beside this file, prints: the shortlist, and the listings waiting for the fit judge; the file's own path is read from the command that runs it.
.import "|python3 \"$(dirname \"$(ps -o args= -p $PPID | sed 's/.* -init //')\")/shortlist.py\" . --all | cut -f1" shortlist
.import "|python3 \"$(dirname \"$(ps -o args= -p $PPID | sed 's/.* -init //')\")/shortlist.py\" . --unfitted 2>/dev/null" unfitted

-- submission_route is filled by the reader alone, so it shows that an AI has read the listing.
CREATE TABLE state AS SELECT CASE
    WHEN attempt LIKE 'submitted%'                    THEN 'submitted'
    WHEN removed_by <> '' AND submission_route = ''   THEN 'dismissed'
    WHEN removed_by <> ''                             THEN 'discarded'
    WHEN alive = 'no'                                 THEN 'closed'
    WHEN id IN shortlist                              THEN 'shortlisted'
    WHEN value <> '' AND id NOT IN unfitted           THEN 'shelved'
    WHEN submission_route <> ''                       THEN 'scorable'
    ELSE                                                   'readable'
  END AS state FROM registry;

.mode list
.separator "\t" "\n"
WITH names(n, state) AS (VALUES (1,'readable'), (2,'scorable'), (3,'shortlisted'), (4,'submitted'), (5,'dismissed'), (6,'discarded'), (7,'shelved'), (8,'closed'))
  SELECT state, (SELECT count(*) FROM state WHERE state.state = names.state) FROM names ORDER BY n;
