-- Exam runner store, migration 6: the daily loop (docs/research/daily-practice/progression.md section 6): the
-- account's time zone, home place and presentation; what was done on a day; the day's sky, shared and per account.
ALTER TABLE account ADD COLUMN tz TEXT;
ALTER TABLE account ADD COLUMN home_place_name TEXT;
ALTER TABLE account ADD COLUMN home_lat DOUBLE PRECISION;
ALTER TABLE account ADD COLUMN home_lon DOUBLE PRECISION;
ALTER TABLE account ADD COLUMN home_geonameid INTEGER;
ALTER TABLE account ADD COLUMN presentation TEXT;
CREATE TABLE activity (
  account_id  INTEGER NOT NULL REFERENCES account(id),
  local_date  TEXT NOT NULL,
  kind        TEXT NOT NULL,
  ref         TEXT NOT NULL,
  at          TEXT NOT NULL,
  PRIMARY KEY (account_id, local_date, kind, ref)
);
CREATE TABLE sky_cache (
  scope          TEXT NOT NULL,
  key            TEXT NOT NULL,
  local_date     TEXT NOT NULL,
  engine_version TEXT NOT NULL,
  payload        TEXT NOT NULL,
  created_at     TEXT NOT NULL,
  PRIMARY KEY (scope, key, local_date)
);
-- birth_version: a hash of what the card is made from (the birth record, its version included, the place and
-- the zone).
CREATE TABLE daily_card (
  account_id    INTEGER NOT NULL REFERENCES account(id),
  local_date    TEXT NOT NULL,
  kind          TEXT NOT NULL,
  birth_version TEXT NOT NULL,
  payload       TEXT NOT NULL,
  created_at    TEXT NOT NULL,
  PRIMARY KEY (account_id, local_date, kind)
);
