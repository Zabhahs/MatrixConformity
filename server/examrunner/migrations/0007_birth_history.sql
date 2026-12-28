-- Exam runner store, migration 7: verified birth time (docs/design/daily-loop-api.md section 3): how the birth
-- time is known, the record's version, and every record that was submitted. A birth row from before is version 1.
ALTER TABLE birth ADD COLUMN time_source TEXT;
ALTER TABLE birth ADD COLUMN time_source_note TEXT;
ALTER TABLE birth ADD COLUMN time_attested_at TEXT;
ALTER TABLE birth ADD COLUMN time_sources INTEGER;
ALTER TABLE birth ADD COLUMN version INTEGER NOT NULL DEFAULT 1;
-- record: the birth record as JSON; charts: what the readings made of it, as JSON
CREATE TABLE birth_history (
  account_id    INTEGER NOT NULL REFERENCES account(id),
  version       INTEGER NOT NULL,
  record        TEXT NOT NULL,
  time_source   TEXT,
  charts        TEXT,
  created_at    TEXT NOT NULL,
  superseded_at TEXT,
  PRIMARY KEY (account_id, version)
);
