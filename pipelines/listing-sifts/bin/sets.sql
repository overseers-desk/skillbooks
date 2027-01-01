#!/bin/sh
. "$(dirname -- "$0")/states.sql"
-- Usage: bin/sets.sql [campaign folder] [counts | set name]
-- The shared launcher runs this in the same database as the campaign's scoring rules.
CREATE TABLE populations(depth INTEGER, name TEXT);
INSERT INTO populations VALUES (1,'openable'), (2,'readable'), (3,'scorable'), (4,'submittable');
.once /dev/stderr
SELECT 'sets.sql: expected counts or ' || group_concat(name, ', ') FROM populations
  HAVING @population <> 'counts' AND @population NOT IN (SELECT name FROM populations);
INSERT INTO took SELECT 'set name', @population = 'counts' OR @population IN (SELECT name FROM populations);

-- The reader writes the permanent description before filling route.
CREATE TABLE membership AS SELECT r.id, r.title, CASE
    WHEN r.route <> '' AND r.removed_by = '' THEN
        CASE WHEN r.id IN (SELECT id FROM qualified) THEN 4 ELSE 3 END
    WHEN r.route <> '' OR pg.id IS NOT NULL THEN 2
    WHEN r.removed_by = '' AND r.submission <> 'closed' AND coalesce(lo.kept, 1) THEN 1
    ELSE 0 END AS depth
  FROM registry r LEFT JOIN page pg USING (id) LEFT JOIN low lo USING (id);

.headers off
SELECT name, (SELECT count(*) FROM membership m WHERE m.depth >= p.depth)
  FROM populations p WHERE @population = 'counts' ORDER BY depth;
.headers on
SELECT id, title FROM membership WHERE depth >= (SELECT depth FROM populations WHERE name = @population)
  ORDER BY id;
