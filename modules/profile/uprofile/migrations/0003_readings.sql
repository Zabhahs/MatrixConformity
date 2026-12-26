-- Universal Profile store, migration 3: the readings table for queries across profiles, and the tree as
-- reference tables. Same SQL subset as migrations 1 and 2. Design and example queries: docs/modules/profile.md,
-- "Queries across profiles: the readings table".
--
-- w_value, w_take, w_stored and w_meta are a REBUILDABLE COPY of the readings the app works out when it opens a profile
-- (docs/design/essence.md). They are never a source: the app never reads them, they are left out of export-bundle,
-- and they can be dropped and made again at any time (`python3 -m uprofile rebuild-readings`).
-- tree_path and module_route are reference rows synced from modules/structure/tree.json at every open, as
-- station is; module.leaves_by, axis.held and item.module are synced from the registry the same way.

ALTER TABLE module ADD COLUMN leaves_by INTEGER;   -- the number of the path the module's readings leave by (tree_path.n)
ALTER TABLE axis ADD COLUMN held TEXT;             -- stored | passage | removed (registry/axes.json `held`)
ALTER TABLE item ADD COLUMN module TEXT;           -- the module that files this answer (registry/items.json)

-- The 22 paths of the tree: number, Hebrew letter, its name in Latin letters, its class, the two spheres it joins.
CREATE TABLE tree_path (
  n         INTEGER PRIMARY KEY,
  letter    TEXT NOT NULL,       -- the Hebrew letter
  translit  TEXT NOT NULL,       -- its name (Lamed, Bet, ...)
  class     TEXT,                -- mother | double | simple
  sphere_a  TEXT NOT NULL,       -- station.code of one end
  sphere_b  TEXT NOT NULL        -- station.code of the other end
);

-- The steps of each module's route to Malkhut, one row per path (tree.json ruling.routes, then Tav).
CREATE TABLE module_route (
  module  TEXT NOT NULL,
  step    INTEGER NOT NULL,
  path    INTEGER NOT NULL,
  PRIMARY KEY (module, step)
){without_rowid};

-- ==== the readings table: everything below is made again by `python3 -m uprofile rebuild-readings` when it was dropped ====

-- One row per worked-out reading of a take (a reading held 'passage' in the registry): the number, text or JSON
-- of the value, as the value table holds a stored one. is_current: 1 for the module's current take (and the key
-- observations its current values came from), 0 for an earlier take.
CREATE TABLE IF NOT EXISTS w_value (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  axis_id         INTEGER NOT NULL REFERENCES axis(id),
  num             DOUBLE PRECISION,
  txt             TEXT,
  jsn             TEXT,
  is_current      SMALLINT NOT NULL,
  PRIMARY KEY (observation_id, axis_id)
){without_rowid};

-- 'One reading across everyone' without a scan.
CREATE INDEX IF NOT EXISTS w_value_by_axis ON w_value (axis_id, is_current, num);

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

-- Every worked-out reading with its names: subject, module, station (sphere), the path the module's readings leave
-- by (number and Hebrew letter name), the axis, the value and the take it was worked out from.
DROP VIEW IF EXISTS v_reading;
CREATE VIEW v_reading AS
SELECT s.uid AS subject, o.module, m.station, m.leaves_by AS path, p.translit AS letter, a.key AS axis,
       w.num, COALESCE(l.label, w.txt) AS txt, w.jsn AS json, o.observed_at, o.uid AS observation, w.is_current,
       'worked out' AS held
FROM w_value w
JOIN observation o ON o.id = w.observation_id
JOIN subject s ON s.id = o.subject_id
JOIN axis a ON a.id = w.axis_id
JOIN module m ON m.code = o.module
LEFT JOIN tree_path p ON p.n = m.leaves_by
LEFT JOIN axis_level l ON l.axis_id = w.axis_id AND l.idx = w.num AND w.txt IS NULL;

-- Everything a profile holds now, in one place: the stored values the opened view shows (held 'stored', the cells
-- recorded in w_stored) and the worked-out readings of the current takes (held 'worked out'), each with its module,
-- station and the path it leaves by. Which stored value is current is the opened view's choice, recorded at the
-- last refresh of the subject; so every row here is as fresh as that refresh (the value table and v_current are live).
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
