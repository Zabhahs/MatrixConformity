-- Exam runner store, migration 12: reminders (push.py). reminder is the account's own setting: the time of day
-- (HH:MM, in the account's zone), on or off, the local date of the last visit (the cadence thins from it) and the
-- local date a reminder was last sent. push_subscription is one device or phone shell to send to; its endpoint is
-- a web push URL or a phone token, and belongs to the account that last subscribed it.
CREATE TABLE reminder (
  account_id INTEGER PRIMARY KEY REFERENCES account(id) ON DELETE CASCADE,
  at_time    TEXT NOT NULL,
  enabled    INTEGER NOT NULL,
  seen_on    TEXT NOT NULL,
  sent_on    TEXT,
  updated_at TEXT NOT NULL
);
CREATE TABLE push_subscription (
  id              {pk},
  account_id      INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  channel         TEXT NOT NULL CHECK (channel IN ('webpush', 'apns', 'fcm')),
  endpoint        TEXT UNIQUE NOT NULL,
  p256dh          TEXT,
  auth            TEXT,
  created_at      TEXT NOT NULL,
  last_success_at TEXT
);
