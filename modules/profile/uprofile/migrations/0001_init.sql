-- Universal Profile store, migration 1: registry, observations, values, responses, windows, snapshots.
-- Written in the subset SQLite and PostgreSQL share. Two placeholders are rendered per dialect
-- by uprofile/db.py: {pk} (an auto-assigned integer key) and {without_rowid} (SQLite's
-- clustered-table clause; nothing in PostgreSQL). Design: docs/modules/profile.md.

-- Tree of Life stations (docs/audit/council/resolution.md) and the modules (namespaces) on them.
CREATE TABLE station (
  code        TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  occupant    TEXT
);

CREATE TABLE module (
  code                  TEXT PRIMARY KEY,
  station               TEXT NOT NULL REFERENCES station(code),
  route                 TEXT,      -- channel numbers to Malkhut, e.g. '14 9 10' (tree.json ruling.routes + Tav)
  doc                   TEXT,
  retest_interval_days  INTEGER,
  default_confidence    DOUBLE PRECISION,
  half_life_days        INTEGER,
  items_total           INTEGER
);

-- The axis registry: one row per profile key. value_type decides the value column.
CREATE TABLE axis (
  id          {pk},
  key         TEXT NOT NULL UNIQUE,
  module      TEXT NOT NULL REFERENCES module(code),
  station     TEXT NOT NULL REFERENCES station(code),
  value_type  TEXT NOT NULL,
  levels      TEXT,              -- JSON array for ordinal / categorical; the stored code is the index
  min_value   DOUBLE PRECISION,
  max_value   DOUBLE PRECISION,
  unit        TEXT,
  aggregation TEXT,
  retest      TEXT,
  time_window TEXT,              -- kind in time_window whose label this key reads (Jyotish periods)
  status      TEXT NOT NULL,     -- sourced | proposed | unregistered
  source      TEXT
);

CREATE TABLE axis_alias (
  alias       TEXT PRIMARY KEY,
  axis_id     INTEGER NOT NULL REFERENCES axis(id),
  pre_ruling  SMALLINT NOT NULL DEFAULT 0,  -- the name readers used before the decisions council's renames
  source      TEXT
);

CREATE TABLE subject (
  id          {pk},
  uid         TEXT NOT NULL UNIQUE,
  synthetic   SMALLINT NOT NULL DEFAULT 0,
  created_at  TEXT NOT NULL
);

CREATE TABLE instrument (
  id          {pk},
  name        TEXT NOT NULL,
  version     TEXT NOT NULL DEFAULT '',
  UNIQUE (name, version)
);

-- One administration of an instrument or one engine run (role 'take'); a key observed apart
-- from its module's take, such as an observer rating (role 'key'); or answers not yet scored
-- (role 'responses'). Provenance lives here once, not on every value.
CREATE TABLE observation (
  id              {pk},
  uid             TEXT NOT NULL,
  subject_id      INTEGER NOT NULL REFERENCES subject(id),
  module          TEXT NOT NULL REFERENCES module(code),
  role            TEXT NOT NULL DEFAULT 'take',
  instrument_id   INTEGER REFERENCES instrument(id),
  observed_at     TEXT NOT NULL,    -- ISO-8601 UTC, YYYY-MM-DDTHH:MM:SSZ
  confidence      DOUBLE PRECISION, -- NULL: not supplied; export fills the module default
  retake_count    INTEGER,          -- NULL: not supplied; export counts earlier takes
  rater           TEXT,             -- self | observer | computed
  source          TEXT,             -- in_app | transcribed | engine | computed | synthetic
  items_answered  INTEGER,
  items_total     INTEGER,
  meta            TEXT,             -- JSON: module observation fields (test_form, polarity_range, ...)
  extra           TEXT,             -- JSON: module output that is not a profile key, minus time windows
  origin          TEXT,             -- file or command the observation came from
  content_hash    TEXT NOT NULL,
  ingested_at     TEXT NOT NULL,
  UNIQUE (subject_id, uid)
);
CREATE INDEX observation_by_subject ON observation (subject_id, module, role, observed_at);

-- Values: one narrow row per (observation, axis). Exactly one of num / txt / jsn is set, or
-- none for a stored null. Categorical and ordinal values are level indexes in num.
CREATE TABLE value (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  axis_id         INTEGER NOT NULL REFERENCES axis(id),
  num             DOUBLE PRECISION,
  txt             TEXT,
  jsn             TEXT,
  PRIMARY KEY (observation_id, axis_id)
){without_rowid};

-- Item-level answers, kept apart from scores.
CREATE TABLE item (
  id          {pk},
  instrument  TEXT NOT NULL,
  code        TEXT NOT NULL,
  UNIQUE (instrument, code)
);

CREATE TABLE response (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  item_id         INTEGER NOT NULL REFERENCES item(id),
  num             DOUBLE PRECISION,
  txt             TEXT,
  answered_at     TEXT,
  PRIMARY KEY (observation_id, item_id)
){without_rowid};

-- Dated periods an engine run lists (Vimshottari periods, Saturn transits, Sade Sati cycles).
CREATE TABLE time_window (
  observation_id  INTEGER NOT NULL REFERENCES observation(id) ON DELETE CASCADE,
  kind            TEXT NOT NULL,
  seq             INTEGER NOT NULL,
  label           TEXT,
  start_date      TEXT,
  end_date        TEXT,
  PRIMARY KEY (observation_id, kind, seq)
){without_rowid};

-- Exported or ingested snapshots, pinned to the observations they hold.
CREATE TABLE snapshot (
  id            {pk},
  uid           TEXT NOT NULL UNIQUE,
  subject_id    INTEGER NOT NULL REFERENCES subject(id),
  as_of         TEXT NOT NULL,
  previous_uid  TEXT,
  meta          TEXT,             -- JSON: synthetic, note, module notes
  created_at    TEXT NOT NULL
);

CREATE TABLE snapshot_member (
  snapshot_id     INTEGER NOT NULL REFERENCES snapshot(id) ON DELETE CASCADE,
  observation_id  INTEGER NOT NULL REFERENCES observation(id),
  PRIMARY KEY (snapshot_id, observation_id)
){without_rowid};
