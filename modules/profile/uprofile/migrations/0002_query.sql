-- Universal Profile store, migration 2: axis levels as rows, store metadata, the population index
-- and the views a person can query directly. Same SQL subset as migration 1. Design and example
-- queries: docs/modules/profile.md §3.5-3.6.

-- One row per level of an ordinal or categorical axis, so a stored level index reads as its label
-- in plain SQL (no JSON functions). Kept in step with axis.levels by the registry sync.
CREATE TABLE axis_level (
  axis_id  INTEGER NOT NULL REFERENCES axis(id),
  idx      INTEGER NOT NULL,
  label    TEXT NOT NULL,
  PRIMARY KEY (axis_id, idx)
){without_rowid};

-- Small key/value bookkeeping (the hash of the generated pivot views).
CREATE TABLE store_meta (
  key    TEXT PRIMARY KEY,
  value  TEXT
);

-- Population questions across subjects ("everyone with raadsr.total >= 100") without a scan.
CREATE INDEX value_by_axis ON value (axis_id, num);

-- Every stored value with its subject, observation and axis key. num: numbers, booleans (0/1)
-- and the level index of ordinal and categorical axes; txt: text values and level labels; json:
-- objects and lists.
CREATE VIEW v_value AS
SELECT s.uid AS subject, o.module, a.key AS axis, a.value_type, v.num,
       COALESCE(l.label, v.txt) AS txt, v.jsn AS json,
       o.observed_at, o.uid AS observation, o.role, o.rater, o.source, o.confidence,
       s.id AS subject_pk, o.id AS observation_pk, a.id AS axis_id
FROM value v
JOIN observation o ON o.id = v.observation_id
JOIN subject s ON s.id = o.subject_id
JOIN axis a ON a.id = v.axis_id
LEFT JOIN axis_level l ON l.axis_id = v.axis_id AND l.idx = v.num AND v.txt IS NULL;

-- The latest stored value of every axis for every subject (takes and key observations).
CREATE VIEW v_current AS
SELECT subject, module, axis, value_type, num, txt, json, observed_at, observation, role, confidence
FROM (SELECT x.*, ROW_NUMBER() OVER (PARTITION BY x.subject_pk, x.axis_id
                                     ORDER BY x.observed_at DESC, x.observation_pk DESC) AS rn
      FROM v_value x WHERE x.role IN ('take', 'key')) t
WHERE rn = 1;

-- Every value an axis has had, per subject, numbered oldest first (append-only: retakes are kept).
CREATE VIEW v_history AS
SELECT subject, module, axis,
       ROW_NUMBER() OVER (PARTITION BY subject_pk, axis_id ORDER BY observed_at, observation_pk) AS take_no,
       observed_at, num, txt, json, observation, role, rater, source, confidence
FROM v_value WHERE role IN ('take', 'key');

-- One row per observation with its provenance.
CREATE VIEW v_observation AS
SELECT s.uid AS subject, o.module, o.role, o.uid AS observation, o.observed_at, i.name AS instrument,
       i.version AS instrument_version, o.confidence, o.retake_count, o.rater, o.source,
       o.items_answered, o.items_total, o.origin, o.ingested_at
FROM observation o
JOIN subject s ON s.id = o.subject_id
LEFT JOIN instrument i ON i.id = o.instrument_id;

-- Item answers, per exam (instrument) and observation.
CREATE VIEW v_item_answer AS
SELECT s.uid AS subject, o.module, i.instrument AS exam, i.code AS item, r.num, r.txt, r.answered_at,
       o.uid AS observation, o.observed_at
FROM response r
JOIN item i ON i.id = r.item_id
JOIN observation o ON o.id = r.observation_id
JOIN subject s ON s.id = o.subject_id;

-- Dated periods (Jyotish dashas, Saturn transits) per subject.
CREATE VIEW v_time_window AS
SELECT s.uid AS subject, o.module, w.kind, w.seq, w.label, w.start_date, w.end_date, o.uid AS observation
FROM time_window w
JOIN observation o ON o.id = w.observation_id
JOIN subject s ON s.id = o.subject_id
