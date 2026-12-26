#!/bin/sh
export STATES_DIR=$(cd -- "$(dirname -- "$0")" && pwd); T=$(mktemp /tmp/states_sql.XXXXXX); tail -n +3 "$0" > "$T"; sqlite3 :memory: -batch -init "$T" </dev/null; R=$?; rm -f "$T"; exit $R
-- This file is protected by the pipeline's INVARIANTS.md: no change deletes it, or moves a state's predicate into a program, unless the owner has first changed that line.
-- SQL is chosen so that every state is declared by a predicate; in a program a state's boundary can stay hidden until it is found too late, so convenience is no reason to move one.
-- Print how many listings of a SIFTS campaign are in each state. Run it in the campaign directory; it takes no argument and writes nothing.
-- A submittable listing, told by the file of its submission, is counted as shortlisted, and one held back from sending as held. No column holds a state: a listing's state is the first WHEN below that holds.
.bail on
.mode ascii
.separator "\t" "\n"
.import registry.tsv registry
-- The ids shortlist.py, which lies beside this file, prints: the shortlist, and the listings waiting for the fit judge.
.import "|python3 \"$STATES_DIR/shortlist.py\" . --all | cut -f1" shortlist
.import "|python3 \"$STATES_DIR/shortlist.py\" . --unfitted 2>/dev/null" unfitted

-- route is filled by the reader alone, so it shows that an AI has read the listing.
CREATE TABLE state AS SELECT CASE
    WHEN submission = 'sent'                          THEN 'submitted'
    WHEN removed_by <> '' AND route = ''              THEN 'dismissed'
    WHEN removed_by <> ''                             THEN 'discarded'
    WHEN submission = 'closed'                        THEN 'closed'
    WHEN id IN shortlist AND submission = 'held'      THEN 'held'
    WHEN id IN shortlist                              THEN 'shortlisted'
    WHEN value <> '' AND id NOT IN unfitted           THEN 'shelved'
    WHEN route <> ''                                  THEN 'scorable'
    ELSE                                                   'readable'
  END AS state FROM registry;

.mode list
.separator "\t" "\n"
WITH names(n, state) AS (VALUES (1,'readable'), (2,'scorable'), (3,'shortlisted'), (4,'held'), (5,'submitted'), (6,'dismissed'), (7,'discarded'), (8,'shelved'), (9,'closed'))
  SELECT state, (SELECT count(*) FROM state WHERE state.state = names.state) FROM names ORDER BY n;
