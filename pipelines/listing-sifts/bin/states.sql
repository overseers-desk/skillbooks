#!/bin/sh
D=$(cd -- "$(dirname -- "$0")" && pwd) || exit 2; cd -- "${1:-.}" || exit 2; C=$(printf %s "$PWD/campaign.json5" | od -An -tx1 | tr -d ' \n'); W=$(python3 "$D/../lib/registry.py" . working-directory) || exit 2; cd -- "$W" || exit 2; P=$(sqlite3 -batch -cmd ".parameter set @config X'$C'" :memory: -cmd ".parameter set @pipe \"'$D'\"" "SELECT 'printf ''%s\n'' ''states.sql: sqlite3 3.42 or later is needed; this is ' || sqlite_version() || ''' >&2; exit 2' WHERE CAST(substr(sqlite_version(), 3) AS INTEGER) < 42 AND CAST(sqlite_version() AS INTEGER) = 3; WITH f(s) AS (SELECT CAST(readfile(@config) AS TEXT)), g AS (SELECT s, json_error_position(s) AS e FROM f), k AS (SELECT s, e, CASE WHEN e = 0 THEN s ->> 'kind' END AS kind, CASE WHEN e = 0 THEN s -> 'submissions' ->> 'written' END AS w FROM g), p AS (SELECT *, CAST(readfile(@pipe || '/../specs/' || kind || '.md') AS TEXT) AS spec FROM k), b AS (SELECT *, substr(spec, 1, instr(spec, char(96) || ', in the form ' || char(96) || 'registry.md' || char(96) || ' gives a limits file') - 1) AS before FROM p), n AS (SELECT *, substr(before, length(rtrim(before, replace(before, char(96), ''))) + 1) AS limits, replace(rtrim(coalesce(w, ''), replace(coalesce(w, ''), '/', '')), '{id}', '*') AS dir FROM b) SELECT CASE WHEN s IS NULL THEN 'printf ''%s\n'' ''states.sql: there is no campaign.json5 in the campaign folder'' >&2; exit 2' WHEN e > 0 THEN 'printf ''%s\n'' ''states.sql: campaign.json5 does not parse at line ' || (1 + length(substr(s, 1, e)) - length(replace(substr(s, 1, e), char(10), ''))) || ''' >&2; exit 2' WHEN before <> '' AND limits NOT REGEXP '^[-A-Za-z0-9._]+$' THEN 'printf ''%s\n'' ''states.sql: specs/' || kind || '.md names a limits file that is no plain file name'' >&2; exit 2' ELSE 'STATES_LIMITS=' || CASE WHEN coalesce(before, '') = '' THEN '' ELSE limits END || '; STATES_GLOB=''' || replace(CASE WHEN w IS NULL OR instr(w, '{id}') = 0 THEN '' ELSE dir || '*' END, '''', '''\''''') || '''' END FROM n;"); R=$?; eval "$P"; [ $R = 0 ] || exit 2; export STATES_LIB="$D/../lib" STATES_GLOB STATES_LIMITS; tail -n +3 "$D/${0##*/}" | sqlite3 -batch -cmd ".parameter set @config X'$C'" -bail :memory: -cmd ".parameter set @show \"'${2:-counts}'\"" -cmd ".parameter set @asof \"'${3:-now}'\""; exit $?
-- This file is protected by the pipeline's INVARIANTS.md: no change deletes it, or moves a state's predicate into a program, unless the owner has first changed that line.
-- SQL is chosen so that every state is declared by a predicate; in a program a state's boundary can stay hidden until it is found too late, so convenience is no reason to move one.
--
-- Every listing's state in a SIFTS campaign, worked out from the campaign's files and a date. Nothing is stored and nothing is written.
-- Usage: bin/states.sql [campaign folder] [what] [date]
--   what: `counts` (the default), how many listings are in each state;
--         a state's name, its listings in rank order (`openable`: in the order their pages are opened), with why each is there and,
--         for `shelved`, when it comes back;
--         `names`, the registry's spellings that look like a party of the limits file and are not among its names;
--         `assay`, by band of assay, how many listings were read and how many of those the campaign wanted (on the ranking, or sent,
--         held or tried), so that a person sees what the cut-off loses;
--         `fill`, each scored listing whose empty places the scorer could be asked, where some figures for them would let it on;
--         `check`, the file, draw and undefined bounds for the registry checker;
--         `rows`, a header and a line for every listing, for programs: id state rank party room sent cap days stated stars fit starsok waits
--         text file drawn why assay. `waits` is 1 for a listing that waits for the fit judge; `text` is its written text, set where `file`, the one
--         file to send, is not as well; a submission counts as written exactly where `file` is set.
--   date: the moment the states hold at (default now). A date with no time is midnight UTC; a time with no offset is UTC.
-- It reads campaign.json5; registry.tsv and the limits file, both by `lib/registry.py . cat`, which holds the registry's lock while it reads;
-- the files beside the written submissions and the pages saved in data/pages, by shell globs; and the submitters' inputs in data/batches. Line 2
-- checks that campaign.json5 parses, and hands on the limits file's name, the one the kind's spec names in backquotes before ", in the form
-- `registry.md` gives a limits file", and the folders the written submissions lie in. A campaign with no limits file (none yet, or its kind
-- names none) has none: every party takes quota.default. Any fault in what it reads stops it with a line naming the fault and a non-zero exit.
.bail on
.headers off
.mode list
.separator "\t" "\n"
CREATE TABLE fault(what TEXT);
CREATE TABLE took(what TEXT, ok INTEGER CONSTRAINT faults_found CHECK (ok));
CREATE TABLE line(t TEXT);
CREATE TABLE lline(t TEXT);
CREATE TABLE fl(name TEXT);
CREATE TABLE ml(name TEXT);
CREATE TABLE pl(name TEXT);
CREATE TABLE fold(letter TEXT PRIMARY KEY, folded TEXT);
.mode ascii
.separator "\037" "\n"
.import '|python3 "$STATES_LIB/registry.py" . casefold' fold
.import "|python3 \"$STATES_LIB/registry.py\" . cat registry.tsv" line
.import '|if [ -n "$STATES_LIMITS" ]; then python3 "$STATES_LIB/registry.py" . cat "$STATES_LIMITS"; else printf "\004\n"; fi' lline
.import '|IFS=; for f in $STATES_GLOB; do [ -f "$f" ] && printf "%s\n" "$f"; done; echo .' fl
.import '|for f in data/batches/submitter-*.md; do [ -f "$f" ] && printf "%s\n" "$f"; done; echo .' ml
.import '|for f in data/pages/*.md data/pages/*.json data/pages/*.md.gz data/pages/*.json.gz; do [ -f "$f" ] && printf "%s\n" "$f"; done; echo .' pl
.mode list
.separator "\t" "\n"
-- Each input ends with its sentinel, \x04 or '.', or it was not read whole; the sentinel is then taken off.
INSERT INTO fault SELECT 'the Unicode case table was not read whole' WHERE NOT EXISTS (SELECT 1 FROM fold WHERE letter = char(4));
INSERT INTO fault SELECT 'registry.tsv was not read whole' WHERE coalesce((SELECT t FROM line ORDER BY rowid DESC LIMIT 1), '') <> char(4);
INSERT INTO fault SELECT 'the limits file was not read whole' WHERE coalesce((SELECT t FROM lline ORDER BY rowid DESC LIMIT 1), '') <> char(4);
INSERT INTO fault SELECT 'the written submissions were not listed' WHERE coalesce((SELECT name FROM fl ORDER BY rowid DESC LIMIT 1), '') <> '.';
INSERT INTO fault SELECT 'data/batches was not listed' WHERE coalesce((SELECT name FROM ml ORDER BY rowid DESC LIMIT 1), '') <> '.';
INSERT INTO fault SELECT 'data/pages was not listed' WHERE coalesce((SELECT name FROM pl ORDER BY rowid DESC LIMIT 1), '') <> '.';
DELETE FROM line WHERE rowid = (SELECT max(rowid) FROM line);
DELETE FROM lline WHERE rowid = (SELECT max(rowid) FROM lline);
DELETE FROM fl WHERE rowid = (SELECT max(rowid) FROM fl);
DELETE FROM ml WHERE rowid = (SELECT max(rowid) FROM ml);
DELETE FROM pl WHERE rowid = (SELECT max(rowid) FROM pl);
INSERT INTO fault SELECT 'there is no registry.tsv, or it is empty' WHERE NOT EXISTS (SELECT 1 FROM line) AND NOT EXISTS (SELECT 1 FROM fault);

-- ---------------------------------------------------------------- the date and what to print
CREATE TABLE asof(t REAL);
INSERT INTO asof VALUES (julianday(coalesce(nullif(@asof, ''), 'now')));
INSERT INTO fault SELECT 'the date ' || @asof || ' is not one sqlite3 reads (2027-01-25 or 2027-01-25T12:00:00Z)' FROM asof WHERE t IS NULL;
CREATE TABLE statename(n INTEGER, state TEXT);
INSERT INTO statename VALUES (1,'openable'), (2,'readable'), (3,'scorable'), (4,'shortlisted'), (5,'held'), (6,'submittable'), (7,'submitted'), (8,'skipped'), (9,'dismissed'), (10,'discarded'), (11,'shelved'), (12,'closed');
INSERT INTO fault SELECT 'there is no output ' || @show || '; the outputs are counts, names, fill, rows, check, assay and the states: ' || (SELECT group_concat(state, ', ') FROM statename)
  WHERE @show NOT IN ('counts', 'names', 'fill', 'rows', 'check', 'assay') AND @show NOT IN (SELECT state FROM statename);

-- ---------------------------------------------------------------- settings: each key is read on one line here, so a rename is one edit
CREATE TABLE kv AS SELECT replace(fullkey, '"', '') AS path, atom AS value FROM json_tree(json(CAST(readfile(@config) AS TEXT))) WHERE type NOT IN ('object', 'array');
INSERT INTO fault SELECT 'campaign.json5 was not read' WHERE NOT EXISTS (SELECT 1 FROM kv);
CREATE INDEX kv_path ON kv(path);
CREATE TABLE setting AS SELECT
  (SELECT value FROM kv WHERE path = '$.value.formula') AS formula,
  (SELECT value FROM kv WHERE path = '$.submissions.written') AS written,
  (SELECT value FROM kv WHERE path = '$.id_format') AS id_format,
  (SELECT value FROM kv WHERE path = '$.currency') AS currency,
  (SELECT value FROM kv WHERE path = '$.shortlist.size') AS size,
  (SELECT value FROM kv WHERE path = '$.quota.default.cap') AS dcap,
  (SELECT value FROM kv WHERE path = '$.quota.default.days') AS ddays,
  coalesce((SELECT value FROM kv WHERE path = '$.quota.write'), 100) AS write,
  coalesce((SELECT value FROM kv WHERE path = '$.quota.send'), 100) AS send,
  coalesce((SELECT value FROM kv WHERE path = '$.assay.cutoff'), 0) AS cutoff;
CREATE TABLE readcond AS SELECT value AS id FROM kv WHERE path GLOB '$.read.conditions[[]*[]].id';   -- settled on the page's text
CREATE VIEW kvw AS SELECT CAST(substr(path, 16, instr(substr(path, 16), ']') - 1) AS INTEGER) AS i,
                          substr(path, 16 + instr(substr(path, 16), ']') + 1) AS rest, value
                   FROM kv WHERE path LIKE '$.value.weighs[%';
CREATE TABLE by_hand AS SELECT lower(trim(value, ' ' || char(9, 10, 13))) AS name FROM kv WHERE path = '$.sending.by_hand' OR path GLOB '$.sending.by_hand[[]*[]]';
CREATE TABLE rate AS SELECT substr(path, 9) AS code, CAST(value AS REAL) AS r FROM kv WHERE path GLOB '$.rates.*' AND typeof(value) IN ('integer', 'real');
CREATE TABLE unitkv AS SELECT substr(path, 9) AS k, value FROM kv WHERE path GLOB '$.units.*';
CREATE INDEX unitkv_k ON unitkv(k);
CREATE TABLE unconfirmed AS SELECT value AS name FROM kv WHERE path GLOB '$.unconfirmed[[]*[]]';
-- The conditions on stars or fit, of any stage: field, side, the bound as an expression over stars and fit.
CREATE TABLE bound AS
  WITH c AS (SELECT substr(path, 1, instr(path, ']')) AS cond, substr(path, instr(path, ']') + 2) AS rest, value FROM kv
             WHERE path GLOB '$.*.conditions[[]*[]].*')
  SELECT f.cond || '.' || b.rest AS cond, (SELECT value FROM c i WHERE i.cond = f.cond AND i.rest = 'id') AS name, f.value AS field, b.rest AS side, b.value AS expr
  FROM c f JOIN c b ON b.cond = f.cond AND b.rest IN ('floor', 'ceiling')
  WHERE f.rest = 'field' AND f.value IN ('stars', 'fit');
CREATE TABLE weigh AS SELECT i, max(CASE rest WHEN 'name' THEN value END) AS name, max(CASE rest WHEN 'field' THEN value END) AS field,
                             CAST(max(CASE rest WHEN 'unscored' THEN value END) AS REAL) AS unscored,
                             coalesce(max(CASE rest WHEN 'retired' THEN value END), 0) AS retired
                      FROM kvw GROUP BY i;
CREATE TABLE step AS SELECT i, CAST(substr(rest, 6) AS REAL) AS figure, CAST(value AS REAL) AS least FROM kvw WHERE rest LIKE 'from.%';
CREATE TABLE scale AS SELECT i, CAST(substr(rest, 7) AS REAL) AS figure FROM kvw WHERE rest LIKE 'scale.%' AND instr(substr(rest, 7), '.') = 0
                      UNION SELECT i, CAST(substr(rest, 7) AS REAL) FROM kvw WHERE rest LIKE 'scale.%' AND substr(rest, 7) REGEXP '^-?[0-9]*\.[0-9]+$';
INSERT INTO fault SELECT 'quota.default needs both cap, a whole number, and days, a whole number above 0' FROM setting
  WHERE (dcap IS NOT NULL OR ddays IS NOT NULL) AND NOT (typeof(dcap) = 'integer' AND dcap >= 0 AND typeof(ddays) = 'integer' AND ddays > 0);
INSERT INTO fault SELECT 'quota.write and quota.send are percentages, numbers of 0 or more' FROM setting
  WHERE typeof(write) NOT IN ('integer', 'real') OR typeof(send) NOT IN ('integer', 'real') OR write < 0 OR send < 0;
INSERT INTO fault SELECT 'assay.cutoff is a number' FROM setting WHERE typeof(cutoff) NOT IN ('integer', 'real');

-- ---------------------------------------------------------------- registry.tsv, read once: each line as a JSON array of its cells, columns by the header
-- A cell is reached by its place in the header (`cells ->> k`), since static SQL cannot name a column held in data.
CREATE TABLE header AS SELECT CAST(key AS INTEGER) AS k, value AS name
  FROM json_each((SELECT '["' || replace(replace(replace(replace(t, '\', '\\'), '"', '\"'), char(13), '\r'), char(9), '","') || '"]' FROM line WHERE rowid = 1));
CREATE TABLE col AS SELECT
  (SELECT k FROM header WHERE name = 'id') AS id, (SELECT k FROM header WHERE name = 'on_behalf_of') AS on_behalf_of,
  (SELECT k FROM header WHERE name = 'title') AS title, (SELECT k FROM header WHERE name = 'value') AS value,
  (SELECT k FROM header WHERE name = 'fit') AS fit, (SELECT k FROM header WHERE name = 'removed_by') AS removed_by,
  (SELECT k FROM header WHERE name = 'route') AS route, (SELECT k FROM header WHERE name = 'submission') AS submission,
  (SELECT k FROM header WHERE name = 'submission_at') AS submission_at, (SELECT k FROM header WHERE name = 'notes_submission') AS notes_submission,
  (SELECT k FROM header WHERE name = 'date_found') AS date_found, (SELECT k FROM header WHERE name = 'date_posted') AS date_posted,
  (SELECT k FROM header WHERE name = 'notes_sweep') AS notes_sweep, (SELECT k FROM header WHERE name = 'assay') AS assay;   -- a registry without it: every assay empty
INSERT INTO fault SELECT 'registry.tsv has no column ' || c FROM (SELECT 'id' AS c UNION ALL SELECT 'on_behalf_of' UNION ALL SELECT 'title' UNION ALL SELECT 'value'
  UNION ALL SELECT 'fit' UNION ALL SELECT 'removed_by' UNION ALL SELECT 'route' UNION ALL SELECT 'submission' UNION ALL SELECT 'submission_at'
  UNION ALL SELECT 'notes_submission') WHERE c NOT IN (SELECT name FROM header) AND EXISTS (SELECT 1 FROM line);
-- Each line is made JSONB once (MATERIALIZED, or every reference to `cells` would build it again).
CREATE TABLE registry AS WITH r AS MATERIALIZED (SELECT rowid AS n, jsonb('["' || replace(replace(replace(replace(t, '\', '\\'), '"', '\"'), char(13), '\r'), char(9), '","') || '"]') AS cells
                                               FROM line WHERE rowid > 1)
  SELECT n, cells ->> c.id AS id, cells ->> c.on_behalf_of AS on_behalf_of, cells ->> c.title AS title, cells ->> c.value AS value,
    cells ->> c.fit AS fit, cells ->> c.removed_by AS removed_by, cells ->> c.route AS route, cells ->> c.submission AS submission,
    cells ->> c.submission_at AS submission_at, cells ->> c.notes_submission AS notes_submission,
    lower(trim(cells ->> c.on_behalf_of, ' ' || char(9, 10, 13))) AS key, json_array_length(cells) AS nf,
    CASE WHEN trim(cells ->> c.assay) REGEXP '^[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)$' THEN CAST(trim(cells ->> c.assay) AS REAL) END AS assay,
    coalesce(nullif(cells ->> c.date_posted, ''), cells ->> c.date_found) AS posted, cells ->> c.date_found AS date_found,
    length(cells ->> c.notes_sweep) - length(replace(cells ->> c.notes_sweep, ' not opened: ', '')) > 13 AS failed,   -- could not be opened twice (fetch.py's note)
    CASE WHEN (cells ->> c.removed_by) = '' AND (cells ->> c.submission) <> 'closed' AND trim(cells ->> c.value, ' ' || char(9, 10, 13)) <> '' THEN cells END AS cells   -- kept only where a row can rank
  FROM r, col c;
INSERT INTO fault SELECT 'registry.tsv line ' || n || ' has ' || nf || ' fields and the header ' || (SELECT count(*) FROM header)
  FROM registry WHERE nf <> (SELECT count(*) FROM header) LIMIT 3;
CREATE INDEX registry_id ON registry(id);
INSERT INTO fault SELECT 'value.weighs: ' || name || ' is decided by ' || field || ', which is no column of registry.tsv' FROM weigh
  WHERE field IS NOT NULL AND field NOT IN (SELECT name FROM header) AND EXISTS (SELECT 1 FROM header);

-- ---------------------------------------------------------------- the limits file: names (separated by ;), cap, days, stated
CREATE TABLE lheader AS SELECT CAST(key AS INTEGER) AS k, value AS name
  FROM json_each((SELECT '["' || replace(replace(replace(replace(t, '\', '\\'), '"', '\"'), char(13), '\r'), char(9), '","') || '"]' FROM lline WHERE rowid = 1));
INSERT INTO fault SELECT 'the limits file has no column ' || c FROM (SELECT 'names' AS c UNION ALL SELECT 'cap' UNION ALL SELECT 'days' UNION ALL SELECT 'stated')
  WHERE c NOT IN (SELECT name FROM lheader) AND EXISTS (SELECT 1 FROM lline);
CREATE TABLE lrow AS SELECT rowid AS n, '["' || replace(replace(replace(replace(t, '\', '\\'), '"', '\"'), char(13), '\r'), char(9), '","') || '"]' AS cells FROM lline WHERE rowid > 1;
INSERT INTO fault SELECT 'the limits file, line ' || n || ', has ' || json_array_length(cells) || ' fields and the header ' || (SELECT count(*) FROM lheader)
  FROM lrow WHERE json_array_length(cells) <> (SELECT count(*) FROM lheader);
CREATE TABLE emp0 AS SELECT n AS e, trim(cells ->> (SELECT k FROM lheader WHERE name = 'names')) AS names,
    trim(cells ->> (SELECT k FROM lheader WHERE name = 'cap')) AS cap, trim(cells ->> (SELECT k FROM lheader WHERE name = 'days')) AS days,
    coalesce(cells ->> (SELECT k FROM lheader WHERE name = 'stated'), '') AS stated FROM lrow;
-- A party whose cap and days are both empty takes quota.default; otherwise both are whole numbers.
INSERT INTO fault SELECT 'the limits file, line ' || e || ' (' || names || '): cap ' || quote(cap) || ' and days ' || quote(days) || ' are not both whole numbers, days above 0, nor both empty'
  FROM emp0 WHERE NOT ((cap = '' AND days = '') OR (cap REGEXP '^[0-9]+$' AND days REGEXP '^[0-9]+$' AND CAST(days AS INTEGER) > 0));
CREATE TABLE emp AS SELECT e, names, CAST(nullif(cap, '') AS INTEGER) AS cap, CAST(nullif(days, '') AS INTEGER) AS days, stated FROM emp0;
CREATE TABLE spelling AS WITH RECURSIVE sp(e, rest, name) AS (
    SELECT e, names || ';', NULL FROM emp
    UNION ALL SELECT e, substr(rest, instr(rest, ';') + 1), lower(trim(substr(rest, 1, instr(rest, ';') - 1), ' ' || char(9, 10, 13))) FROM sp WHERE rest <> '')
  SELECT DISTINCT e, name FROM sp WHERE name <> '';
-- SQLite lower() handles ASCII. Fold each distinct non-ASCII spelling once, including expansions such as ß to ss.
CREATE TABLE folded AS WITH RECURSIVE names(s) AS (
    SELECT key FROM registry UNION SELECT name FROM by_hand UNION SELECT name FROM spelling),
  parts(s, rest, result) AS (
    SELECT s, s, '' FROM names WHERE length(s) <> length(CAST(s AS BLOB))
    UNION ALL SELECT s, substr(rest, 2), result || coalesce(f.folded, substr(rest, 1, 1))
    FROM parts LEFT JOIN fold f ON f.letter = substr(rest, 1, 1) WHERE rest <> '')
  SELECT s, result FROM parts WHERE rest = '';
CREATE UNIQUE INDEX folded_s ON folded(s);
UPDATE registry SET key = result FROM folded WHERE key = s;
UPDATE by_hand SET name = result FROM folded WHERE name = s;
CREATE TABLE empname AS SELECT DISTINCT e, coalesce(result, name) AS name FROM spelling LEFT JOIN folded ON name = s;
CREATE INDEX empname_name ON empname(name);
INSERT INTO fault SELECT 'the limits file: the name "' || name || '" is under more than one party (lines ' || group_concat(e, ', ') || ')'
  FROM empname GROUP BY name HAVING count(DISTINCT e) > 1;

-- What was read stops here where any of it is at fault.
.once /dev/stderr
SELECT 'states.sql: ' || what FROM fault;
INSERT INTO took SELECT 'inputs', NOT EXISTS (SELECT 1 FROM fault);

-- ---------------------------------------------------------------- the expression evaluator: formula and bounds, arithmetic over names
-- expr(eid, text): 'stars' is the formula; each bound is one more. Tokens, then shunting-yard to RPN, then a stack machine per row.
CREATE TABLE expr AS SELECT 'stars' AS eid, formula AS text FROM setting WHERE formula IS NOT NULL
                     UNION ALL SELECT cond, CAST(expr AS TEXT) FROM bound;
CREATE TABLE tok0 AS WITH RECURSIVE s(eid, k, kind, val, rest) AS (
    SELECT eid, 0, NULL, NULL, ltrim(text, ' ' || char(9, 10, 13)) FROM expr
    UNION ALL
    SELECT eid, k + 1,
      CASE WHEN rest GLOB '[0-9.]*' THEN 'n' WHEN rest GLOB '[A-Za-z_]*' THEN 'v' WHEN substr(rest, 1, 1) IN ('+', '-', '*', '/', '(', ')') THEN 'o' ELSE 'bad' END,
      substr(rest, 1, CASE WHEN rest GLOB '[0-9.]*' THEN length(rest) - length(ltrim(rest, '0123456789.'))
                           WHEN rest GLOB '[A-Za-z_]*' THEN length(rest) - length(ltrim(rest, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')) ELSE 1 END),
      ltrim(substr(rest, 1 + CASE WHEN rest GLOB '[0-9.]*' THEN length(rest) - length(ltrim(rest, '0123456789.'))
                                  WHEN rest GLOB '[A-Za-z_]*' THEN length(rest) - length(ltrim(rest, 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_')) ELSE 1 END),
            ' ' || char(9, 10, 13))
    FROM s WHERE rest <> '')
  SELECT eid, k, CASE WHEN kind = 'n' AND NOT val REGEXP '^([0-9]+(\.[0-9]+)?|\.[0-9]+)$' THEN 'bad' ELSE kind END AS kind, val FROM s WHERE k > 0;
-- A + or - is unary at the start or after an operator other than ')'. Unary + is dropped; unary - is 'neg'.
CREATE TABLE tok AS SELECT eid, row_number() OVER (PARTITION BY eid ORDER BY k) AS k, kind, val FROM (
  SELECT eid, k, kind, CASE WHEN un AND val = '-' THEN 'neg' ELSE val END AS val, un AND val = '+' AS drop_ FROM (
    SELECT *, kind = 'o' AND val IN ('+', '-') AND (lag(kind) OVER w IS NULL OR (lag(kind) OVER w = 'o' AND lag(val) OVER w <> ')')) AS un
    FROM tok0 WINDOW w AS (PARTITION BY eid ORDER BY k))) WHERE NOT drop_;
CREATE TABLE rpn0 AS WITH RECURSIVE
  prec(op, p) AS (VALUES ('neg', 3), ('*', 2), ('/', 2), ('+', 1), ('-', 1), ('(', 0)),
  s(eid, k, out_, ops, bad) AS (
    SELECT eid, 1, json_array(), json_array(), 0 FROM expr
    UNION ALL
    SELECT s.eid,
      CASE WHEN t.kind IN ('n', 'v') OR t.val IN ('(', 'neg') THEN s.k + 1
           WHEN t.val = ')' THEN CASE WHEN json_extract(s.ops, '$[#-1]') = '(' THEN s.k + 1 ELSE s.k END
           WHEN t.kind = 'o' THEN CASE WHEN json_extract(s.ops, '$[#-1]') IS NOT NULL AND tp.p >= cp.p THEN s.k ELSE s.k + 1 END
           ELSE s.k + 1 END,
      CASE WHEN t.kind IN ('n', 'v') THEN json_insert(s.out_, '$[#]', t.kind || t.val)
           WHEN t.val IN ('(', 'neg') THEN s.out_
           WHEN t.val = ')' THEN CASE WHEN json_extract(s.ops, '$[#-1]') IN ('(') OR json_extract(s.ops, '$[#-1]') IS NULL THEN s.out_
                                      ELSE json_insert(s.out_, '$[#]', 'o' || json_extract(s.ops, '$[#-1]')) END
           WHEN t.kind = 'o' THEN CASE WHEN json_extract(s.ops, '$[#-1]') IS NOT NULL AND tp.p >= cp.p
                                       THEN json_insert(s.out_, '$[#]', 'o' || json_extract(s.ops, '$[#-1]')) ELSE s.out_ END
           WHEN t.kind IS NULL THEN json_insert(s.out_, '$[#]', 'o' || json_extract(s.ops, '$[#-1]'))
           ELSE s.out_ END,
      CASE WHEN t.kind IN ('n', 'v') THEN s.ops
           WHEN t.val IN ('(', 'neg') THEN json_insert(s.ops, '$[#]', t.val)
           WHEN t.val = ')' THEN json_remove(s.ops, '$[#-1]')
           WHEN t.kind = 'o' THEN CASE WHEN json_extract(s.ops, '$[#-1]') IS NOT NULL AND tp.p >= cp.p THEN json_remove(s.ops, '$[#-1]')
                                       ELSE json_insert(s.ops, '$[#]', t.val) END
           ELSE json_remove(s.ops, '$[#-1]') END,
      coalesce(s.bad OR t.kind = 'bad' OR (t.val = ')' AND json_extract(s.ops, '$[#-1]') IS NULL) OR (t.kind IS NULL AND json_extract(s.ops, '$[#-1]') = '('), 0)
    FROM s LEFT JOIN tok t ON t.eid = s.eid AND t.k = s.k
           LEFT JOIN prec tp ON tp.op = json_extract(s.ops, '$[#-1]') LEFT JOIN prec cp ON cp.op = t.val AND t.kind = 'o'
    WHERE NOT s.bad AND (t.kind IS NOT NULL OR json_array_length(s.ops) > 0))
  SELECT eid, out_, bad FROM s WHERE bad OR (k > (SELECT count(*) FROM tok WHERE tok.eid = s.eid) AND json_array_length(ops) = 0);
CREATE TABLE rpn AS SELECT eid, CAST(key AS INTEGER) + 1 AS j, substr(value, 1, 1) AS kind, substr(value, 2) AS val FROM rpn0, json_each(rpn0.out_) WHERE NOT bad;
CREATE INDEX rpn_ej ON rpn(eid, j);
CREATE TABLE rpnlen AS SELECT eid, max(j) AS n FROM rpn GROUP BY eid;
-- A fault in a formula or bound: a token that is not arithmetic, an unclosed bracket, a name the settings do not give it.
INSERT INTO fault SELECT 'empty expression ' || eid FROM expr WHERE eid NOT IN (SELECT eid FROM rpnlen);
INSERT INTO fault
  SELECT 'expression ' || eid || ': not arithmetic or brackets unbalanced' FROM rpn0 WHERE bad
  UNION ALL SELECT 'formula: ' || val || ' is not a name under value.weighs' FROM tok WHERE eid = 'stars' AND kind = 'v' AND val NOT IN (SELECT name FROM weigh)
  UNION ALL SELECT 'bound ' || eid || ': may name only stars and fit, names ' || val FROM tok WHERE eid <> 'stars' AND kind = 'v' AND val NOT IN ('stars', 'fit');
-- job(id, eid) and fig(id, name, v) are filled before each use of ev. The stack is eight columns, top first, so that no figure passes through JSON
-- (sqlite's JSON writes a real at 15 significant digits) and the arithmetic is the double arithmetic Python does.
CREATE TABLE job(id TEXT, eid TEXT);
CREATE TABLE fig(id TEXT, name TEXT, v REAL, PRIMARY KEY (id, name));
CREATE VIEW ev AS WITH RECURSIVE e(id, eid, j, d, s1, s2, s3, s4, s5, s6, s7, s8) AS (
    SELECT id, eid, 1, 0, NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL FROM job
    UNION ALL
    SELECT e.id, e.eid, e.j + 1,
      CASE WHEN r.kind IN ('n', 'v') THEN e.d + 1 WHEN r.val = 'neg' THEN e.d ELSE e.d - 1 END,
      CASE WHEN r.kind = 'n' THEN CAST(r.val AS REAL) WHEN r.kind = 'v' THEN f.v WHEN r.val = 'neg' THEN -e.s1
           WHEN r.val = '+' THEN e.s2 + e.s1 WHEN r.val = '-' THEN e.s2 - e.s1 WHEN r.val = '*' THEN e.s2 * e.s1 WHEN r.val = '/' THEN e.s2 / e.s1 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s1 WHEN r.val = 'neg' THEN e.s2 ELSE e.s3 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s2 WHEN r.val = 'neg' THEN e.s3 ELSE e.s4 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s3 WHEN r.val = 'neg' THEN e.s4 ELSE e.s5 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s4 WHEN r.val = 'neg' THEN e.s5 ELSE e.s6 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s5 WHEN r.val = 'neg' THEN e.s6 ELSE e.s7 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s6 WHEN r.val = 'neg' THEN e.s7 ELSE e.s8 END,
      CASE WHEN r.kind IN ('n', 'v') THEN e.s7 WHEN r.val = 'neg' THEN e.s8 ELSE NULL END
    FROM e JOIN rpn r ON r.eid = e.eid AND r.j = e.j LEFT JOIN fig f ON f.id = e.id AND f.name = r.val AND r.kind = 'v')
  SELECT e.id, e.eid, CASE WHEN d = 1 THEN s1 END AS v, d FROM e JOIN rpnlen l ON l.eid = e.eid WHERE e.j = l.n + 1;

-- ---------------------------------------------------------------- the rows that can rank: not removed, not closed, scored
CREATE TABLE cand AS SELECT id, value, fit, submission, on_behalf_of, key, cells FROM registry
  WHERE removed_by = '' AND submission <> 'closed' AND trim(value, ' ' || char(9, 10, 13)) <> '';
CREATE TABLE place AS SELECT c.id, CAST(p.key AS INTEGER) AS i, trim(replace(p.value, '−', '-'), ' ' || char(9, 10, 13)) AS cell
  FROM cand c, json_each('["' || replace(replace(replace(c.value, '\', '\\'), '"', '\"'), ',', '","') || '"]') p;
-- An amount as the listing states it (a weighed thing's `field`): sign, currency code, a figure or a range with k/m, a unit; the middle of a range;
-- converted by the settings' rates and units. NULL where it is no amount or the settings lack its rate or unit.
CREATE TABLE amt AS
  WITH a0 AS MATERIALIZED (SELECT c.id, w.i, c.cells,
                replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(
                  coalesce(c.cells ->> h.k, ''), ' ', ''), char(9), ''), char(10), ''), char(13), ''), char(160), ''), char(8239), ''),
                  char(8201), ''), ',', ''), '$', ''), '€', ''), '£', ''), '¥', ''), '''', ''), char(11), '') AS t
              FROM cand c JOIN weigh w ON w.field IS NOT NULL LEFT JOIN header h ON h.name = w.field),
       a1 AS MATERIALIZED (SELECT *, CASE WHEN t LIKE '<=%' THEN '<=' WHEN substr(t, 1, 1) IN ('~', '>', '<') THEN substr(t, 1, 1) ELSE '' END AS sign FROM a0),
       a2 AS MATERIALIZED (SELECT *, substr(t, length(sign) + 1, 3) GLOB '[A-Za-z][A-Za-z][A-Za-z]' AND substr(t, length(sign) + 4, 1) GLOB '[~><0-9]' AS has_code FROM a1),
       a3 AS MATERIALIZED (SELECT id, i, cells, CASE WHEN has_code THEN upper(substr(t, length(sign) + 1, 3)) END AS code,
                lower(replace(replace(CASE WHEN has_code THEN sign || substr(t, length(sign) + 4) ELSE t END, '–', '-'), '—', '-')) AS s FROM a2),
       a4 AS MATERIALIZED (SELECT id, i, cells, code, ltrim(s, '~<>=') AS b FROM a3
              WHERE s REGEXP '^([~>]|<=?)?[0-9]+(\.[0-9]+)?[km]?(-[0-9]+(\.[0-9]+)?[km]?)?(/[a-z]+)?$'),
       a5 AS MATERIALIZED (SELECT *, substr(b, 1, length(b) - length(ltrim(b, '0123456789.'))) AS lo FROM a4),
       a6 AS MATERIALIZED (SELECT *, CASE WHEN substr(b, length(lo) + 1, 1) IN ('k', 'm') THEN substr(b, length(lo) + 1, 1) ELSE '' END AS lo_m FROM a5),
       a7 AS MATERIALIZED (SELECT *, substr(b, length(lo) + length(lo_m) + 1) AS r FROM a6),
       a8 AS MATERIALIZED (SELECT *, CASE WHEN substr(r, 1, 1) = '-' THEN substr(substr(r, 2), 1, length(r) - 1 - length(ltrim(substr(r, 2), '0123456789.'))) END AS hi FROM a7),
       a9 AS MATERIALIZED (SELECT *, CASE WHEN hi IS NOT NULL AND substr(r, 2 + length(hi), 1) IN ('k', 'm') THEN substr(r, 2 + length(hi), 1) ELSE '' END AS hi_m,
                CASE WHEN instr(r, '/') THEN substr(r, instr(r, '/') + 1) END AS unit FROM a8),
       b0 AS MATERIALIZED (SELECT id, i, cells, code, unit,
                CASE WHEN hi IS NULL THEN CAST(lo AS REAL) * CASE coalesce(nullif(lo_m, ''), hi_m) WHEN 'k' THEN 1e3 WHEN 'm' THEN 1e6 ELSE 1 END
                     ELSE (CAST(lo AS REAL) * CASE coalesce(nullif(lo_m, ''), hi_m) WHEN 'k' THEN 1e3 WHEN 'm' THEN 1e6 ELSE 1 END
                           + CAST(hi AS REAL) * CASE hi_m WHEN 'k' THEN 1e3 WHEN 'm' THEN 1e6 ELSE 1 END) / 2 END AS n FROM a9),
       b1 AS MATERIALIZED (SELECT b0.*, CASE WHEN code IS NULL OR code = (SELECT currency FROM setting) THEN 1.0 ELSE (SELECT r FROM rate WHERE rate.code = b0.code) END AS rate,
                CASE WHEN unit IS NULL THEN 1.0
                     WHEN (SELECT typeof(value) FROM unitkv WHERE k = unit) IN ('integer', 'real') THEN (SELECT value FROM unitkv WHERE k = unit)
                     ELSE (SELECT CASE WHEN typeof(value) IN ('integer', 'real') THEN value END FROM unitkv WHERE k = unit || '.' ||
                            trim(cells ->> (SELECT k FROM header WHERE name = (SELECT value FROM unitkv WHERE k = unit || '.by')), ' ' || char(9, 10, 13))) END AS per FROM b0)
  SELECT id, i, n * rate * per AS n FROM b1;
CREATE INDEX amt_id ON amt(id, i);
CREATE INDEX place_id ON place(id, i);
CREATE INDEX cand_id ON cand(id);
-- What each thing weighed is for each row: a field's step its amount reaches, else the number in its place, else `unscored`.
CREATE TABLE rowfig AS SELECT c.id, w.i, w.name,
    coalesce(CASE WHEN w.field IS NOT NULL THEN (SELECT max(s.figure) FROM step s JOIN amt a ON a.id = c.id AND a.i = w.i WHERE s.i = w.i AND a.n >= s.least)
                  WHEN p.cell REGEXP '^[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)$' THEN CAST(p.cell AS REAL) END, w.unscored) AS v,
    w.field IS NULL AND coalesce(p.cell, '') <> '' AND NOT p.cell REGEXP '^[-+]?([0-9]+\.?[0-9]*|\.[0-9]+)$' AS badcell
  FROM cand c JOIN weigh w LEFT JOIN place p ON p.id = c.id AND p.i = w.i;
CREATE TABLE unstarred AS
  SELECT id, 'value holds more places than value.weighs lists' AS why FROM place GROUP BY id HAVING max(i) >= (SELECT count(*) FROM weigh)
  UNION SELECT id, 'value place ' || (i + 1) || ' (' || name || ') is no number' FROM rowfig WHERE badcell;
-- Rows with the same figures have the same stars, so the formula is worked once for each set of figures, on the first row that has it.
CREATE TABLE figset AS SELECT id, group_concat(CASE WHEN v IS NULL THEN '-' ELSE printf('%!.17g', v) END, '|') AS figs FROM (SELECT id, v FROM rowfig ORDER BY id, i) GROUP BY id;
CREATE TABLE firstof AS SELECT figs, min(id) AS id FROM figset GROUP BY figs;
INSERT INTO fig SELECT r.id, r.name, r.v FROM rowfig r JOIN firstof f USING (id);
INSERT INTO job SELECT id, 'stars' FROM firstof WHERE EXISTS (SELECT 1 FROM expr WHERE eid = 'stars');
-- Both the ranking and --fill evaluate the same figures, by formula or by addition of all active places.
CREATE VIEW evaluated AS SELECT id, v, d FROM ev
  UNION ALL
  SELECT f.id, sum(f.v), 1 FROM fig f JOIN weigh w ON w.name = f.name
  WHERE NOT EXISTS (SELECT 1 FROM expr WHERE eid = 'stars') AND NOT w.retired
  GROUP BY f.id HAVING count(f.v) = count(*);
CREATE TABLE ev1 AS SELECT s.id, e.v, e.d FROM evaluated e JOIN firstof f ON f.id = e.id JOIN figset s ON s.figs = f.figs;
INSERT INTO fault SELECT DISTINCT 'expression stars: leaves ' || d || ' figures on the stack, not one' FROM ev1 WHERE d <> 1;
CREATE TABLE stars AS SELECT id, v AS stars FROM ev1 WHERE id NOT IN (SELECT id FROM unstarred) AND v IS NOT NULL;
INSERT INTO unstarred SELECT id, 'a figure the formula needs is missing, or it divides by zero' FROM cand
  WHERE id NOT IN (SELECT id FROM stars) AND id NOT IN (SELECT id FROM unstarred);

-- ---------------------------------------------------------------- fit, the bounds, the ranking
CREATE TABLE fitv AS SELECT id, sqrt(CAST(CAST(substr(f, 1, instr(f, ',') - 1) AS INTEGER) * CAST(substr(f, instr(f, ',') + 1) AS INTEGER) AS REAL)) AS fit
  FROM (SELECT id, trim(fit, ' ' || char(9, 10, 13)) AS f FROM cand)
  WHERE f REGEXP '^[0-9]{1,3},[0-9]{1,3}$' AND CAST(substr(f, 1, instr(f, ',') - 1) AS INTEGER) <= 100 AND CAST(substr(f, instr(f, ',') + 1) AS INTEGER) <= 100;
CREATE TABLE bneeds AS SELECT b.cond, b.name, b.field, b.side, max(b.field = 'fit' OR coalesce(t.val, '') = 'fit') AS needs_fit
  FROM bound b LEFT JOIN tok t ON t.eid = b.cond AND t.kind = 'v' GROUP BY b.cond;
DELETE FROM job;
DELETE FROM fig;
INSERT INTO fig SELECT id, 'stars', stars FROM stars;
INSERT INTO fig SELECT id, 'fit', fit FROM fitv WHERE id IN (SELECT id FROM stars);
INSERT INTO job SELECT s.id, b.cond FROM stars s JOIN bneeds b WHERE b.needs_fit = 0 OR s.id IN (SELECT id FROM fitv);
-- Use the same comparison on actual and hypothetical figures. An undefined bound cannot admit a listing.
CREATE VIEW failed AS SELECT e.id, e.eid AS cond, bn.name, bn.needs_fit, e.v IS NULL AS undefined
  FROM ev e JOIN bneeds bn ON bn.cond = e.eid JOIN fig f ON f.id = e.id AND f.name = bn.field
  WHERE e.v IS NULL OR CASE bn.side WHEN 'floor' THEN f.v < e.v ELSE f.v > e.v END;
CREATE TABLE failsbound AS SELECT * FROM failed;
CREATE INDEX failsbound_id ON failsbound(id);
-- On the ranking: stars and a fit, every bound met; not sent, since a sent listing counts against its party's limit instead.
CREATE TABLE ranked AS SELECT s.id, s.stars, f.fit, s.stars * f.fit AS score, c.on_behalf_of, c.key, c.submission FROM stars s JOIN fitv f USING (id) JOIN cand c USING (id)
  WHERE c.submission <> 'sent' AND s.id NOT IN (SELECT id FROM failsbound);
-- Waiting for the fit judge: stars, no fit, the bounds on stars alone met.
CREATE TABLE waits AS SELECT s.id FROM stars s JOIN cand c USING (id)
  WHERE c.submission <> 'sent' AND s.id NOT IN (SELECT id FROM fitv) AND s.id NOT IN (SELECT id FROM failsbound WHERE needs_fit = 0);
CREATE INDEX waits_id ON waits(id);
CREATE INDEX stars_id ON stars(id);
CREATE INDEX fitv_id ON fitv(id);

-- ---------------------------------------------------------------- parties and their limits
-- A registry name belongs to a party of the limits file when it is one of its names, case-folded and trimmed; any other name is a party of its own.
CREATE TABLE party AS SELECT key, coalesce((SELECT 'e' || min(e) FROM empname WHERE empname.name = key), 'k:' || key) AS party
  FROM (SELECT DISTINCT key FROM registry UNION SELECT name FROM by_hand);
CREATE INDEX party_key ON party(key);
-- Its limit: its own, where the limits file gives it a cap; else quota.default; else none.
CREATE TABLE plim AS SELECT q.party, coalesce(em.names, substr(q.party, 3)) AS pname,
    CASE WHEN em.cap IS NOT NULL THEN em.cap ELSE (SELECT dcap FROM setting) END AS cap,
    CASE WHEN em.cap IS NOT NULL THEN em.days ELSE (SELECT ddays FROM setting) END AS days, coalesce(em.stated, '') AS stated
  FROM (SELECT DISTINCT party FROM party) q LEFT JOIN emp em ON q.party = 'e' || em.e;
-- Sendings, by `submission_at`; a time that cannot be read counts as inside every period.
CREATE TABLE sent AS SELECT r.id, p.party, julianday(r.submission_at) AS t FROM registry r JOIN party p ON p.key = r.key
  WHERE r.submission = 'sent';
CREATE INDEX sent_party ON sent(party);
-- Drawn for a submitter with no outcome recorded: data/batches/submitter-{id}-N-N-N.md (a settled one ends .md.settled), its listing not sent.
CREATE TABLE marks AS WITH m0 AS (SELECT name, substr(name, 24, length(name) - 26) AS rest FROM ml),
  m1 AS (SELECT name, rest, rtrim(rest, '0123456789') AS x FROM m0),
  m2 AS (SELECT name, rest, rtrim(substr(x, 1, length(x) - 1), '0123456789') AS x FROM m1),
  m3 AS (SELECT name, rest, rtrim(substr(x, 1, length(x) - 1), '0123456789') AS x FROM m2)
  SELECT name, CASE WHEN rest REGEXP '-[0-9]+-[0-9]+-[0-9]+$' THEN substr(x, 1, length(x) - 1) ELSE rest END AS id FROM m3;
CREATE TABLE drawn AS SELECT m.id, min(m.name) AS mark, p.party FROM marks m JOIN registry r ON r.id = m.id
  JOIN party p ON p.key = r.key WHERE r.submission <> 'sent' GROUP BY m.id;
CREATE INDEX drawn_id ON drawn(id);
-- Room: the limit, less what was sent inside the period, less the listings drawn; never below 0. No limit, no room counted (NULL).
-- W and S: the room times quota.write and quota.send over 100, rounded up.
CREATE TABLE inperiod AS SELECT l.*, (SELECT count(*) FROM drawn d WHERE d.party = l.party) AS drawn_n, count(s.id) AS sentin
  FROM plim l LEFT JOIN sent s ON s.party = l.party AND (l.days IS NULL OR s.t IS NULL OR (SELECT t FROM asof) - s.t < l.days) GROUP BY l.party;
CREATE TABLE allow AS SELECT *, CAST(room * w / 100.0 AS INTEGER) + (room * w / 100.0 > CAST(room * w / 100.0 AS INTEGER)) AS wn,
    CAST(room * s / 100.0 AS INTEGER) + (room * s / 100.0 > CAST(room * s / 100.0 AS INTEGER)) AS sn
  FROM (SELECT i.*, cap - sentin - drawn_n AS raw, max(0, cap - sentin - drawn_n) AS room, (SELECT write FROM setting) AS w, (SELECT send FROM setting) AS s FROM inperiod i);
CREATE INDEX allow_party ON allow(party);

-- ---------------------------------------------------------------- the files on disk: written submissions and saved pages
CREATE TABLE wpat AS SELECT written AS pat, rtrim(id_format, '0123456789') AS prefix, substr(written, 1, instr(written, '{id}') - 1) AS pre FROM setting
  WHERE instr(written, '{id}') > 0;
INSERT INTO fault SELECT 'submissions.written: the part before {id} holds a wildcard or no folder' FROM wpat
  WHERE pre GLOB '*[*?[]*' OR instr(pre, '/') = 0;
CREATE TABLE files AS SELECT name, rtrim(name, replace(name, '/', '')) AS dir, substr(name, length(rtrim(name, replace(name, '/', ''))) + 1) AS base FROM fl;
CREATE INDEX files_dir ON files(dir);
-- A text: matches the pattern, '*' kept inside one folder (GLOB's '*' crosses '/').
-- GLOB matches but captures nothing, so the id is read at the place {id} stands: the prefix of id_format, then its digits.
CREATE TABLE texts AS SELECT name, dir, base, prefix || substr(after, 1, length(after) - length(ltrim(after, '0123456789'))) AS id
  FROM (SELECT x.*, w.prefix, substr(x.name, length(w.pre) + length(w.prefix) + 1) AS after
        FROM files x, wpat w
        WHERE x.name GLOB replace(w.pat, '{id}', '*') AND length(x.name) - length(replace(x.name, '/', '')) = length(w.pat) - length(replace(w.pat, '/', ''))
          AND substr(x.name, length(w.pre) + 1, length(w.prefix)) = w.prefix);
DELETE FROM texts WHERE id = (SELECT prefix FROM wpat) OR NOT name GLOB replace((SELECT pat FROM wpat), '{id}', id);
-- The file sent: beside a text (.md), the one file of the same name with another ending; any other text is itself sent.
CREATE TABLE tosend AS SELECT t.id, t.name AS text,
    CASE WHEN t.base NOT LIKE '%.md' THEN t.name
         WHEN (SELECT count(*) FROM files b WHERE b.dir = t.dir AND b.name <> t.name
                 AND CASE WHEN rtrim(b.base, replace(b.base, '.', '')) IN ('', '.') THEN b.base ELSE substr(b.base, 1, length(rtrim(b.base, replace(b.base, '.', ''))) - 1) END
                     = substr(t.base, 1, length(t.base) - 3)) = 1
         THEN (SELECT b.name FROM files b WHERE b.dir = t.dir AND b.name <> t.name
                 AND CASE WHEN rtrim(b.base, replace(b.base, '.', '')) IN ('', '.') THEN b.base ELSE substr(b.base, 1, length(rtrim(b.base, replace(b.base, '.', ''))) - 1) END
                     = substr(t.base, 1, length(t.base) - 3)) END AS file
  FROM texts t;
-- Written: some text of the listing has the one file to send beside it.
CREATE TABLE written AS SELECT id, min(file) AS file, (SELECT min(text) FROM tosend b WHERE b.id = a.id AND b.file = min(a.file)) AS text
  FROM tosend a WHERE file IS NOT NULL GROUP BY id;
CREATE INDEX written_id ON written(id);
CREATE INDEX tosend_id ON tosend(id, text);   -- a listing's text where no file to send stands beside it (`rows`)
-- A saved page: data/pages/<id>.md, or <id>.json, a skill's answer as it came.
CREATE TABLE page AS SELECT DISTINCT substr(name, 12, length(name) - CASE WHEN name LIKE '%.json' THEN 16 ELSE 14 END) AS id FROM (SELECT CASE WHEN name LIKE '%.gz' THEN substr(name,1,length(name)-3) ELSE name END AS name FROM pl);
CREATE INDEX page_id ON page(id);

-- ---------------------------------------------------------------- held, the allowances, and every listing's state
-- A tried listing waits until the time its note opens with (`after <ISO time>:`), else a day after the attempt.
CREATE TABLE tried AS SELECT id, coalesce(at_, julianday(submission_at) + 1) AS until FROM (
    SELECT id, submission_at, CASE WHEN lower(substr(n, 1, 6)) = 'after ' THEN julianday(CASE WHEN tk LIKE '%:' THEN substr(tk, 1, length(tk) - 1) ELSE tk END) END AS at_
    FROM (SELECT id, submission_at, n, substr(n, 7, instr(substr(n, 7) || ' ', ' ') - 1) AS tk
          FROM (SELECT id, submission_at, replace(replace(replace(notes_submission, char(9), ' '), char(10), ' '), char(13), ' ') AS n FROM registry WHERE submission = 'tried')));
-- A recorded hold, held whatever its place and taking no send place: `submission` is held, or it was tried and its wait is not over.
CREATE TABLE heldwhy AS SELECT * FROM (
  SELECT k.id, CASE WHEN r.submission = 'held' THEN 'held: ' || r.notes_submission
                    WHEN r.submission = 'tried' AND t.until > (SELECT t FROM asof) THEN 'tried, waits until ' || datetime(t.until) || ': ' || r.notes_submission END AS why
  FROM ranked k JOIN registry r USING (id) LEFT JOIN tried t ON t.id = k.id) WHERE why IS NOT NULL;
CREATE INDEX heldwhy_id ON heldwhy(id);
-- Each party's line: its listings on the ranking in rank order. Positions count neither sent listings (off the ranking) nor drawn ones;
-- `pos` counts listings on a recorded hold, `posnh` does not. Inside the write share: pos <= W, then cut at shortlist.size over the whole
-- ranking. A send place: no recorded hold, and posnh <= S. A party of sending.by_hand is sent to by the applicant and no submitter, so its
-- listing with a send place is held for him rather than submittable; it takes its place like any other.
CREATE TABLE line0 AS SELECT k.id, k.stars, k.fit, k.score, p.party, row_number() OVER (ORDER BY k.score DESC, k.stars DESC, k.id) AS rank,
    h.why AS held, w.id IS NOT NULL AS written, d.id IS NOT NULL AS drawn, p.party IN (SELECT q.party FROM by_hand b JOIN party q ON q.key = b.name) AS byhand
  FROM ranked k JOIN party p ON p.key = k.key LEFT JOIN heldwhy h ON h.id = k.id
    LEFT JOIN written w ON w.id = k.id LEFT JOIN drawn d ON d.id = k.id;
CREATE TABLE line1 AS SELECT l.*, a.wn, a.sn,
    CASE WHEN NOT drawn THEN sum(NOT drawn) OVER win END AS pos,
    CASE WHEN NOT drawn AND held IS NULL THEN sum(NOT drawn AND held IS NULL) OVER win END AS posnh
  FROM line0 l JOIN allow a USING (party) WINDOW win AS (PARTITION BY l.party ORDER BY l.rank ROWS UNBOUNDED PRECEDING);
CREATE TABLE quota AS WITH shares AS (
    SELECT l.*, coalesce(pos <= wn, NOT drawn) AS share, coalesce(posnh <= sn, posnh IS NOT NULL) AS place FROM line1 l),
  places AS (SELECT *, CASE WHEN share THEN sum(share) OVER (ORDER BY rank) END AS write_pos FROM shares)
  SELECT *, share AND (size IS NULL OR write_pos <= CAST(size AS INTEGER)) AS inw FROM places CROSS JOIN (SELECT size FROM setting);
CREATE INDEX quota_id ON quota(id);
-- An assay not above the cut-off: such a listing is skipped unread, but for one in twenty, the number its id ends in a multiple of twenty,
-- kept to be opened so that what the cut-off loses can be seen (`assay`).
CREATE TABLE low AS SELECT id, CAST(substr(id, length(rtrim(id, '0123456789')) + 1) AS INTEGER) % 20 = 0 AS kept FROM registry
  WHERE assay <= (SELECT cutoff FROM setting);
CREATE INDEX low_id ON low(id);
-- The state: the first WHEN that holds. A drawn listing is submittable whatever its place, since it is being sent. Of a listing no AI has
-- read, removed: dismissed where a condition settled on the page's text removed it, skipped where any other did.
CREATE TABLE state AS SELECT r.id, CASE
    WHEN r.submission = 'sent'                     THEN 'submitted'
    WHEN r.removed_by <> '' AND r.route <> ''      THEN 'discarded'
    WHEN r.removed_by IN (SELECT id FROM readcond) THEN 'dismissed'
    WHEN r.removed_by <> ''                        THEN 'skipped'
    WHEN r.submission = 'closed'                   THEN 'closed'
    WHEN q.held IS NOT NULL                        THEN 'held'
    WHEN d.id IS NOT NULL                          THEN 'submittable'
    WHEN q.written AND q.place AND q.byhand        THEN 'held'
    WHEN q.written AND q.place                     THEN 'submittable'
    WHEN q.written                                 THEN 'shelved'
    WHEN q.inw                                     THEN 'shortlisted'
    WHEN q.id IS NOT NULL                          THEN 'shelved'
    WHEN r.value <> '' AND wt.id IS NULL           THEN 'shelved'
    WHEN r.route <> ''                             THEN 'scorable'
    WHEN NOT lo.kept                               THEN 'skipped'
    WHEN pg.id IS NOT NULL                         THEN 'readable'
    ELSE                                                'openable'
  END AS state FROM registry r LEFT JOIN quota q USING (id) LEFT JOIN drawn d USING (id) LEFT JOIN waits wt USING (id) LEFT JOIN page pg USING (id)
    LEFT JOIN low lo USING (id);
CREATE INDEX state_id ON state(id);
-- The order pages are opened in: the highest assay first, the most recently posted first among equals, with one of the listings kept below
-- the cut-off after every nineteen of them (those kept among themselves the most recently posted first), so that what the cut-off loses is
-- measured while a backlog lasts; then those with no assay, the most recently posted first; and last the listings that could not be opened
-- twice, since a site is left alone after some failures in a row, and with those at the head every run stops at them.
CREATE TABLE opening AS SELECT id, row_number() OVER (ORDER BY failed, assay IS NULL, CASE WHEN kept THEN 20 * j ELSE j + (j - 1) / 19 END, posted DESC, date_found DESC, n) AS k
  FROM (SELECT s.id, r.failed, r.assay, r.posted, r.date_found, r.n, coalesce(lo.kept, 0) AS kept,
          row_number() OVER (PARTITION BY r.failed, r.assay IS NULL, coalesce(lo.kept, 0) ORDER BY CASE WHEN NOT coalesce(lo.kept, 0) THEN r.assay END DESC, r.posted DESC, r.date_found DESC, r.n) AS j
        FROM state s JOIN registry r USING (id) LEFT JOIN low lo USING (id) WHERE s.state = 'openable');
CREATE INDEX opening_id ON opening(id);

-- ---------------------------------------------------------------- why each listing is where it is, and when a shelved one comes back
-- A listing at position p needs room r with ceil(r x pct / 100) >= p, that is r = floor((p - 1) x 100 / pct) + 1; room grows by one as each
-- sending inside the period lapses, oldest first. Past cap less drawn, time alone never brings it back.
CREATE TABLE lapse AS SELECT s.party, s.t, row_number() OVER (PARTITION BY s.party ORDER BY s.t IS NULL, s.t) AS k
  FROM sent s JOIN allow a USING (party) WHERE a.days IS NOT NULL AND (s.t IS NULL OR (SELECT t FROM asof) - s.t < a.days);
CREATE INDEX lapse_pk ON lapse(party, k);
CREATE TABLE back AS SELECT id, party, why, CASE WHEN pct = 0 OR need > cap - drawn_n THEN 'back once listings ahead of it are sent and their period ends'
    ELSE coalesce('back ' || (SELECT datetime(l.t + a.days) FROM lapse l WHERE l.party = a.party AND l.k = a.need - a.raw), 'never: a sending ahead of it has no time') END AS back
  FROM (SELECT q.id, q.party, al.cap, al.days, al.raw, al.drawn_n, CASE WHEN q.written THEN al.s ELSE al.w END AS pct,
          CAST((CASE WHEN q.written THEN q.posnh ELSE q.pos END - 1) * 100.0 / nullif(CASE WHEN q.written THEN al.s ELSE al.w END, 0) AS INTEGER) + 1 AS need,
          CASE WHEN q.written THEN 'written, with no send place: ' || q.posnh || CASE q.posnh % 10 WHEN 1 THEN 'st' WHEN 2 THEN 'nd' WHEN 3 THEN 'rd' ELSE 'th' END
                 || ' not held in its party''s line, which has ' || al.sn || ' send places'
               ELSE 'outside the write share: ' || q.pos || CASE q.pos % 10 WHEN 1 THEN 'st' WHEN 2 THEN 'nd' WHEN 3 THEN 'rd' ELSE 'th' END
                 || ' in its party''s line, which may have ' || al.wn || ' written' END
          || ' (limit ' || al.cap || ' in ' || al.days || ' days; ' || al.sentin || ' sent in the period, ' || al.drawn_n || ' drawn)' AS why
        FROM quota q JOIN state st USING (id) JOIN allow al USING (party) WHERE st.state = 'shelved' AND @show NOT IN ('counts', 'names', 'fill', 'check')) a;
CREATE INDEX back_id ON back(id);
-- Every listing as the outputs print it: the `rows` columns, then its row number and title for the lists.
CREATE VIEW listing AS SELECT r.id, s.state, q.rank, al.pname AS party, al.room, al.sentin AS sent, al.cap, al.days, al.stated, st.stars, fv.fit,
    CASE WHEN st.id IS NOT NULL THEN st.id NOT IN (SELECT id FROM failsbound WHERE needs_fit = 0) END AS starsok,
    wt.id IS NOT NULL AS waits, coalesce(wr.text, (SELECT min(t.text) FROM tosend t WHERE t.id = r.id), '') AS text, coalesce(wr.file, '') AS file, d.id IS NOT NULL AS drawn, CASE s.state
    WHEN 'submitted' THEN 'sent ' || r.submission_at
    WHEN 'skipped' THEN coalesce('removed by ' || nullif(r.removed_by, ''), 'assay ' || printf('%g', r.assay) || ', not above the cut-off ' || (SELECT cutoff FROM setting))
    WHEN 'dismissed' THEN 'removed by ' || r.removed_by
    WHEN 'discarded' THEN 'removed by ' || r.removed_by
    WHEN 'closed' THEN 'closed: ' || r.notes_submission
    WHEN 'held' THEN coalesce(q.held, 'written, with a send place, and sent by hand (sending.by_hand)')
    WHEN 'submittable' THEN CASE WHEN d.id IS NOT NULL THEN 'drawn for a submitter: ' || d.mark ELSE 'written, with a send place' END
    WHEN 'shortlisted' THEN 'inside the write share' || CASE WHEN q.wn IS NOT NULL THEN ': ' || q.pos || ' of ' || q.wn ELSE '' END
    WHEN 'shelved' THEN coalesce(CASE WHEN NOT q.written AND q.share AND NOT q.inw
                                   THEN 'rank ' || q.rank || ', position ' || q.write_pos || ' inside write shares, beyond shortlist.size ' || q.size || ', back when a place opens or the size increases' END,
                                 b.why || '; ' || b.back, (SELECT 'no stars: ' || why FROM unstarred u WHERE u.id = r.id),
                                 (SELECT 'not met: ' || group_concat(coalesce(f.name, f.cond) || CASE WHEN f.undefined THEN ' (undefined ' || f.cond || ')' ELSE '' END, ', ') FROM failsbound f WHERE f.id = r.id))
    WHEN 'scorable' THEN CASE WHEN wt.id IS NOT NULL THEN 'waits for the fit judge' ELSE 'read, not scored' END
    ELSE CASE WHEN lo.kept THEN 'assay ' || printf('%g', r.assay) || ', not above the cut-off: one in twenty kept' ELSE '' END END AS why, CASE WHEN r.assay IS NOT NULL THEN printf('%g', r.assay) END AS assay, o.k, r.n, r.title
  FROM registry r JOIN state s USING (id) LEFT JOIN quota q USING (id) LEFT JOIN drawn d USING (id) LEFT JOIN back b USING (id) LEFT JOIN waits wt USING (id)
    LEFT JOIN stars st USING (id) LEFT JOIN fitv fv USING (id) LEFT JOIN written wr USING (id) LEFT JOIN party p ON p.key = r.key LEFT JOIN allow al ON al.party = p.party
    LEFT JOIN low lo USING (id) LEFT JOIN opening o USING (id);

-- ---------------------------------------------------------------- fill: places the scorer could be asked
-- Of a scored listing on its way (not removed, not closed, not sent), the empty places of the things the scorer judges (neither retired nor decided by a
-- column) that are not in `unconfirmed`, where some figures on their scales, the other places as they are, give stars and fit meeting every bound
-- that rests on the figures it has.
CREATE TABLE asked AS SELECT c.id, w.i, w.name FROM cand c JOIN weigh w ON w.field IS NULL AND NOT w.retired AND w.name NOT IN (SELECT name FROM unconfirmed)
  LEFT JOIN place p ON p.id = c.id AND p.i = w.i
  WHERE @show = 'fill' AND c.submission <> 'sent' AND coalesce(p.cell, '') = '' AND c.id NOT IN (SELECT id FROM unstarred WHERE why NOT LIKE 'a figure%');
CREATE TABLE combo AS WITH RECURSIVE a AS (SELECT id, i, name, row_number() OVER (PARTITION BY id ORDER BY i) AS k FROM asked),
  c(id, k, figs) AS (SELECT DISTINCT id, 0, json_object() FROM a
                     UNION ALL SELECT c.id, c.k + 1, json_set(c.figs, '$.' || a.name, s.figure) FROM c JOIN a ON a.id = c.id AND a.k = c.k + 1 JOIN scale s ON s.i = a.i)
  SELECT id, row_number() OVER () AS n, figs FROM c WHERE k = (SELECT max(k) FROM a WHERE a.id = c.id);
DELETE FROM job;
DELETE FROM fig;
INSERT INTO fig SELECT c.id || '#' || c.n, r.name, coalesce(json_extract(c.figs, '$.' || r.name), r.v) FROM combo c JOIN rowfig r ON r.id = c.id;
INSERT INTO job SELECT id || '#' || n, 'stars' FROM combo WHERE EXISTS (SELECT 1 FROM expr WHERE eid = 'stars');
CREATE TABLE ev3 AS SELECT id, v FROM evaluated;
DELETE FROM job;
DELETE FROM fig;
INSERT INTO fig SELECT e.id, 'stars', e.v FROM ev3 e WHERE e.v IS NOT NULL;
INSERT INTO fig SELECT e.id, 'fit', f.fit FROM ev3 e JOIN combo c ON c.id || '#' || c.n = e.id JOIN fitv f ON f.id = c.id WHERE e.v IS NOT NULL;
INSERT INTO job SELECT e.id, b.cond FROM ev3 e JOIN combo c ON c.id || '#' || c.n = e.id JOIN bneeds b
  WHERE e.v IS NOT NULL AND (b.needs_fit = 0 OR c.id IN (SELECT id FROM fitv));
CREATE TABLE failed_combo AS SELECT DISTINCT id FROM failed;
CREATE TABLE fill AS SELECT DISTINCT c.id FROM combo c JOIN ev3 e ON e.id = c.id || '#' || c.n
  WHERE e.v IS NOT NULL AND e.id NOT IN (SELECT id FROM failed_combo);

-- What is computed stops here where any of it is at fault.
.once /dev/stderr
SELECT 'states.sql: ' || what FROM fault;
INSERT INTO took SELECT 'computed', NOT EXISTS (SELECT 1 FROM fault);

-- ---------------------------------------------------------------- outputs: only the one named prints
SELECT n.state, (SELECT count(*) FROM state s WHERE s.state = n.state) FROM statename n WHERE @show = 'counts' ORDER BY n.n;
.headers on
SELECT id, rank, coalesce(party, '') AS party, round(stars, 2) AS stars, round(fit) AS fit, why, title FROM listing WHERE state = @show ORDER BY rank IS NULL, rank, k, n;
SELECT id, state, rank, party, room, sent, cap, days, stated, stars, fit, starsok, waits, text, file, drawn, why, assay FROM listing WHERE @show = 'rows' ORDER BY k, n;
SELECT id, file, drawn, (SELECT group_concat(cond, ', ') FROM failsbound f WHERE f.id = l.id AND f.undefined) AS undefined
  FROM listing l WHERE @show = 'check';
WITH b(n, band) AS (VALUES (1, 'below -5'), (2, '-5 up to 0'), (3, '0'), (4, 'above 0 to 5'), (5, 'above 5 to 10'), (6, 'above 10'))
SELECT b.band, count(x.id) AS read, coalesce(sum(x.wanted), 0) AS wanted FROM b LEFT JOIN (SELECT id, CASE WHEN assay < -5 THEN 1 WHEN assay < 0 THEN 2 WHEN assay = 0 THEN 3 WHEN assay <= 5 THEN 4 WHEN assay <= 10 THEN 5 ELSE 6 END AS n,
               id IN (SELECT id FROM ranked) OR (submission IN ('sent', 'held', 'tried') AND removed_by <> 'same_listing') AS wanted
             FROM registry WHERE @show = 'assay' AND route <> '' AND assay IS NOT NULL) x ON x.n = b.n
  WHERE @show = 'assay' GROUP BY b.n ORDER BY b.n;
SELECT a.id, group_concat(a.name, ',') AS ask FROM (SELECT * FROM asked ORDER BY id, i) a WHERE a.id IN (SELECT id FROM fill) GROUP BY a.id ORDER BY a.id;
-- names: registry spellings, among parties with listings on the ranking, that look like another and are not among a listed party's names: like a
-- party of the limits file (`of` is `listed party`, `looks_like` its names), or like another such spelling (`of` is `spelling`, each pair once,
-- `on_ranking` counting both), since each spelling is then a party with an allowance of its own. "Look like": the same after lower case,
-- punctuation dropped, hyphens and slashes as spaces, a company ending (Inc, Ltd, ...) dropped; or the same with spaces taken out; or one is the
-- other with one more word.
CREATE TABLE ending(e TEXT);
INSERT INTO ending VALUES (' inc'), (' ltd'), (' llc'), (' gmbh'), (' corp'), (' corporation'), (' co'), (' company'), (' limited'), (' plc'), (' sa'), (' sl'), (' ag'), (' bv'), (' srl'), (' pte'), (' pty'), (' oy'), (' ab'), (' as');
CREATE TABLE spelled AS WITH RECURSIVE
  raw(name, folded) AS (SELECT DISTINCT on_behalf_of, key FROM ranked WHERE @show = 'names' UNION SELECT DISTINCT name, name FROM empname WHERE @show = 'names'),
  n0(name, s) AS (SELECT name, trim(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(replace(folded,
                    ',', ''), '.', ''), '''', ''), '’', ''), '!', ''), '(', ' '), ')', ' '), '-', ' '), '/', ' '), '_', ' '), '&', ' and '), '  ', ' ')) FROM raw),
  n1(name, s, k) AS (SELECT name, replace(replace(s, '  ', ' '), '  ', ' '), 0 FROM n0
                     UNION ALL SELECT name, substr(s, 1, length(s) - length(e)), k + 1 FROM n1 JOIN ending ON s LIKE '%' || e AND length(s) > length(e) WHERE k < 2)
  SELECT name, s FROM n1 WHERE NOT EXISTS (SELECT 1 FROM ending WHERE n1.s LIKE '%' || e AND length(n1.s) > length(e) AND n1.k < 2);
CREATE VIEW alike AS SELECT a.name AS spelling, b.name AS other, CASE WHEN a.s = b.s THEN 1 WHEN replace(a.s, ' ', '') = replace(b.s, ' ', '') THEN 2 ELSE 3 END AS how
  FROM spelled a JOIN spelled b ON a.name <> b.name AND (a.s = b.s OR replace(a.s, ' ', '') = replace(b.s, ' ', '') OR a.s LIKE b.s || ' %' OR b.s LIKE a.s || ' %')
  WHERE a.name IN (SELECT on_behalf_of FROM ranked WHERE key NOT IN (SELECT name FROM empname));
SELECT spelling, on_ranking, looks_like, "of", CASE how WHEN 1 THEN 'same once normalised' WHEN 2 THEN 'same without spaces' ELSE 'one word more' END AS how FROM (
  SELECT l.spelling, (SELECT count(*) FROM ranked WHERE on_behalf_of = l.spelling) AS on_ranking, em.names AS looks_like, 'listed party' AS "of", min(l.how) AS how, em.e AS k
    FROM alike l JOIN empname n ON n.name = lower(trim(l.other)) JOIN emp em ON em.e = n.e GROUP BY l.spelling, em.e
  UNION ALL
  SELECT l.spelling, (SELECT count(*) FROM ranked WHERE on_behalf_of IN (l.spelling, l.other)), l.other, 'spelling', l.how, NULL
    FROM alike l WHERE l.spelling < l.other AND l.other IN (SELECT on_behalf_of FROM ranked WHERE key NOT IN (SELECT name FROM empname))
      AND (SELECT key FROM ranked WHERE on_behalf_of = l.spelling) <> (SELECT key FROM ranked WHERE on_behalf_of = l.other))
ORDER BY "of", k, looks_like, spelling;
