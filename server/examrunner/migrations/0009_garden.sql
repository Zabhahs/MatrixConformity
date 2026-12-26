-- Exam runner store, migration 9: the days a person signed in, one row per account and local day, with the
-- time of the first signed-in request of that day (the garden of the mind, docs/modules/garden.md).
CREATE TABLE IF NOT EXISTS login_day (
  account_id  INTEGER NOT NULL REFERENCES account(id),
  day         TEXT NOT NULL,
  first_at    TEXT NOT NULL,
  PRIMARY KEY (account_id, day)
);
