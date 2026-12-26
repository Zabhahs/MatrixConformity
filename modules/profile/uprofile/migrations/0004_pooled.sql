-- Universal Profile store, migration 4: the pooled polar positions in the readings table (resolution T1, group 8 of the essence
-- change). A position drawn from several spheres' shares has no take, so w_value (one row per take) cannot hold it: w_pooled
-- holds one row per subject and pooled key (the 15 polar positions), and v_now gains a branch for them, held 'pooled'. Like
-- w_value it is a REBUILDABLE COPY (`python3 -m uprofile rebuild-readings`), never a source, dropped by `drop-readings`,
-- left out of export-bundle. jsn is the whole record (placed, position, answered, shown, coverage, confidence, one_sided,
-- pooled_from, missing_sphere), as w_value holds a vector reading.

-- ==== the readings table: everything below is made again by `python3 -m uprofile rebuild-readings` when it was dropped ====

-- The tables of migration 3 again, if not there: a store whose readings table was dropped (`drop-readings`) must still upgrade,
-- since PostgreSQL checks the tables a view names when it is created. (The index and v_reading come back with rebuild-readings.)
CREATE TABLE IF NOT EXISTS w_value (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  axis_id         INTEGER NOT NULL REFERENCES axis(id),
  num             DOUBLE PRECISION,
  txt             TEXT,
  jsn             TEXT,
  is_current      SMALLINT NOT NULL,
  PRIMARY KEY (observation_id, axis_id)
){without_rowid};

-- Which observation is each module's current take for a subject, chosen as the opened view chooses it.
-- is_current 1: the current take, or a key observation that gives a current value of the module; 0: an earlier take.
CREATE TABLE IF NOT EXISTS w_take (
  observation_id  INTEGER NOT NULL PRIMARY KEY REFERENCES observation(id) ON DELETE CASCADE,
  is_current      SMALLINT NOT NULL
){without_rowid};

-- The stored values the opened view shows now: one row per current stored cell (observation, axis), taken from the
-- opened document itself when the subject's rows are built, so v_now never restates the opened view's rule for which
-- stored value is current (descent.passage). The value stays in the value table; this holds only which cells count.
CREATE TABLE IF NOT EXISTS w_stored (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  axis_id         INTEGER NOT NULL REFERENCES axis(id),
  PRIMARY KEY (observation_id, axis_id)
){without_rowid};

-- When each subject's rows were built, the as-of date they were worked out for, and the versions of the reading
-- functions that made them. stale 1: the last refresh failed, so the rows may not match the answers.
CREATE TABLE IF NOT EXISTS w_meta (
  subject_id  INTEGER NOT NULL PRIMARY KEY REFERENCES subject(id) ON DELETE CASCADE,
  built_at    TEXT NOT NULL,
  as_of       TEXT NOT NULL,
  versions    TEXT NOT NULL,     -- the reading functions' versions, as 'module=version;...'
  stale       SMALLINT NOT NULL DEFAULT 0,
  stale_note  TEXT
){without_rowid};

CREATE TABLE IF NOT EXISTS w_pooled (
  subject_id  INTEGER NOT NULL REFERENCES subject(id) ON DELETE CASCADE,
  axis_id     INTEGER NOT NULL REFERENCES axis(id),
  jsn         TEXT NOT NULL,
  PRIMARY KEY (subject_id, axis_id)
){without_rowid};

-- v_now as migration 3 made it, with the pooled positions added: no take, so no observation and no date.
DROP VIEW IF EXISTS v_now;
CREATE VIEW v_now AS
SELECT s.uid AS subject, o.module, m.station, m.leaves_by AS path, p.translit AS letter, a.key AS axis,
       v.num, COALESCE(l.label, v.txt) AS txt, v.jsn AS json, o.observed_at, o.uid AS observation, 'stored' AS held
FROM w_stored c
JOIN value v ON v.observation_id = c.observation_id AND v.axis_id = c.axis_id
JOIN observation o ON o.id = c.observation_id
JOIN subject s ON s.id = o.subject_id
JOIN axis a ON a.id = c.axis_id
JOIN module m ON m.code = o.module
LEFT JOIN tree_path p ON p.n = m.leaves_by
LEFT JOIN axis_level l ON l.axis_id = v.axis_id AND l.idx = v.num AND v.txt IS NULL
UNION ALL
SELECT s.uid, o.module, m.station, m.leaves_by, p.translit, a.key,
       w.num, COALESCE(l.label, w.txt), w.jsn, o.observed_at, o.uid, 'worked out'
FROM w_value w
JOIN observation o ON o.id = w.observation_id
JOIN subject s ON s.id = o.subject_id
JOIN axis a ON a.id = w.axis_id
JOIN module m ON m.code = o.module
LEFT JOIN tree_path p ON p.n = m.leaves_by
LEFT JOIN axis_level l ON l.axis_id = w.axis_id AND l.idx = w.num AND w.txt IS NULL
WHERE w.is_current = 1
UNION ALL
SELECT s.uid, a.module, m.station, m.leaves_by, p.translit, a.key, NULL, NULL, w.jsn, NULL, NULL, 'pooled'
FROM w_pooled w
JOIN subject s ON s.id = w.subject_id
JOIN axis a ON a.id = w.axis_id
JOIN module m ON m.code = a.module
LEFT JOIN tree_path p ON p.n = m.leaves_by
