-- Exam runner store, migration 10: the journal's entries (the intake module's `entry` record, kept here so they are
-- backed up, exported and deleted with the account) and the import tokens, each with its full-text index. A line
-- starting {only_sqlite} or {only_pg} is a comment on the other database (uprofile/adapter.py render).
-- ref: an optional outside id, one entry per (account, kind, ref): the outbox's operation id, an import's content
-- hash, an explanation's prompt id. exercise_id: the reflection exercise an entry answers.
CREATE TABLE journal_entry (
  id            {pk},
  account_id    INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  kind          TEXT NOT NULL,
  ref           TEXT,
  exercise_id   TEXT,
  title         TEXT,
  text          TEXT NOT NULL,
  ts_utc        TEXT NOT NULL,
  local         TEXT NOT NULL,
  tz            TEXT NOT NULL,
  time_inferred INTEGER NOT NULL DEFAULT 0,
  source        TEXT NOT NULL,
  meta          TEXT,
  created_at    TEXT NOT NULL,
  UNIQUE (account_id, kind, ref)
);
CREATE INDEX journal_entry_time ON journal_entry(account_id, ts_utc);
{only_sqlite} CREATE VIRTUAL TABLE journal_fts USING fts5(title, text, content='journal_entry', content_rowid='id');
{only_sqlite} CREATE TRIGGER journal_fts_insert AFTER INSERT ON journal_entry BEGIN
{only_sqlite}   INSERT INTO journal_fts(rowid, title, text) VALUES (new.id, new.title, new.text);
{only_sqlite} END;
{only_sqlite} CREATE TRIGGER journal_fts_delete AFTER DELETE ON journal_entry BEGIN
{only_sqlite}   INSERT INTO journal_fts(journal_fts, rowid, title, text) VALUES ('delete', old.id, old.title, old.text);
{only_sqlite} END;
{only_sqlite} CREATE TRIGGER journal_fts_update AFTER UPDATE ON journal_entry BEGIN
{only_sqlite}   INSERT INTO journal_fts(journal_fts, rowid, title, text) VALUES ('delete', old.id, old.title, old.text);
{only_sqlite}   INSERT INTO journal_fts(rowid, title, text) VALUES (new.id, new.title, new.text);
{only_sqlite} END;
{only_pg} CREATE INDEX journal_entry_search ON journal_entry
{only_pg}   USING gin (to_tsvector('simple', coalesce(title, '') || ' ' || left(text, 300000)));
CREATE TABLE journal_token (
  id         {pk},
  account_id INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  token_hash TEXT UNIQUE NOT NULL,
  label      TEXT,
  created_at TEXT NOT NULL,
  revoked_at TEXT
);
