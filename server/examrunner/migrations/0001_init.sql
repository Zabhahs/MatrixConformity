-- Exam runner store, migration 1: accounts, sign-in, birth data, exam sessions and answers.
-- Same SQL subset and placeholders as the Universal Profile store's migrations
-- (modules/profile/uprofile/adapter.py renders {pk} per dialect). IF NOT EXISTS adopts a store made
-- before migrations were tracked.
CREATE TABLE IF NOT EXISTS account (
  id          {pk},
  subject_uid TEXT UNIQUE NOT NULL,
  email       TEXT,
  created_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS identity (
  provider    TEXT NOT NULL,
  sub         TEXT NOT NULL,
  account_id  INTEGER NOT NULL REFERENCES account(id),
  email       TEXT,
  created_at  TEXT NOT NULL,
  PRIMARY KEY (provider, sub)
);
CREATE TABLE IF NOT EXISTS auth_session (
  token_hash  TEXT PRIMARY KEY,
  account_id  INTEGER NOT NULL REFERENCES account(id),
  created_at  TEXT NOT NULL,
  expires_at  TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS login_state (
  state         TEXT PRIMARY KEY,
  provider      TEXT NOT NULL,
  nonce         TEXT NOT NULL,
  code_verifier TEXT,
  redirect_uri  TEXT,
  created_at    DOUBLE PRECISION NOT NULL
);
CREATE TABLE IF NOT EXISTS birth (
  account_id            INTEGER PRIMARY KEY REFERENCES account(id),
  date                  TEXT NOT NULL,
  time                  TEXT,
  time_uncertainty_min  DOUBLE PRECISION,
  place_name            TEXT,
  lat                   DOUBLE PRECISION,
  lon                   DOUBLE PRECISION,
  tz                    TEXT,
  geocoder              TEXT,
  country_code          TEXT,
  updated_at            TEXT NOT NULL,
  geonameid             INTEGER,
  utc                   TEXT,
  utc_offset            TEXT,
  offset_source         TEXT,
  time_check            TEXT
);
CREATE TABLE IF NOT EXISTS exam_session (
  id           TEXT PRIMARY KEY,
  account_id   INTEGER NOT NULL REFERENCES account(id),
  exams        TEXT NOT NULL,
  sequence     TEXT NOT NULL,
  plan         TEXT,
  status       TEXT NOT NULL,
  created_at   TEXT NOT NULL,
  finished_at  TEXT,
  consistency  TEXT,
  scored       TEXT
);
CREATE TABLE IF NOT EXISTS answer (
  session_id   TEXT NOT NULL REFERENCES exam_session(id),
  exam         TEXT NOT NULL,
  item         TEXT NOT NULL,
  answer       TEXT,
  before_16    TEXT,
  skipped      INTEGER NOT NULL DEFAULT 0,
  via          TEXT,
  answered_at  TEXT NOT NULL,
  PRIMARY KEY (session_id, exam, item)
)
