-- Exam runner store, migration 11: the conversation with the Homunculus (docs/modules/homunculus.md).
-- account.homunculus_name: the name the person gave him. account.insights_seen: the ids of the insights the person has
-- last seen, a JSON list; NULL until the page first says they were seen.
ALTER TABLE account ADD COLUMN homunculus_name TEXT;
ALTER TABLE account ADD COLUMN insights_seen TEXT;
-- ended_at: no more messages are taken
CREATE TABLE conversation (
  id         {pk},
  account_id INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  started_at TEXT NOT NULL,
  ended_at   TEXT
);
CREATE INDEX conversation_account ON conversation(account_id, id);
-- sources: the ids his reply cites, a JSON list. versions: the character and stance the reply was made from, JSON.
CREATE TABLE conversation_message (
  id              {pk},
  conversation_id INTEGER NOT NULL REFERENCES conversation(id) ON DELETE CASCADE,
  role            TEXT NOT NULL,
  text            TEXT NOT NULL,
  sources         TEXT,
  versions        TEXT,
  created_at      TEXT NOT NULL
);
CREATE INDEX conversation_message_order ON conversation_message(conversation_id, id);
-- the items of modules/homunculus/memory.py; one kept from a conversation goes when the conversation is deleted
CREATE TABLE conversation_memory (
  id              {pk},
  account_id      INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  conversation_id INTEGER REFERENCES conversation(id) ON DELETE CASCADE,
  kind            TEXT NOT NULL,
  text            TEXT NOT NULL,
  date            TEXT NOT NULL,
  due             TEXT
);
CREATE INDEX conversation_memory_account ON conversation_memory(account_id, date);
-- one row per call to a provider. date: the person's local day, which the draught is counted by. counted: 1 when the
-- call used a reply of that day's draught. cost: millionths of a dollar.
CREATE TABLE usage_ledger (
  id         {pk},
  account_id INTEGER NOT NULL REFERENCES account(id) ON DELETE CASCADE,
  date       TEXT NOT NULL,
  route      TEXT NOT NULL,
  provider   TEXT NOT NULL,
  model      TEXT NOT NULL,
  status     TEXT NOT NULL,
  counted    INTEGER NOT NULL,
  tokens_in  INTEGER NOT NULL,
  tokens_out INTEGER NOT NULL,
  cost       {bigint} NOT NULL,
  created_at TEXT NOT NULL
);
CREATE INDEX usage_ledger_day ON usage_ledger(account_id, date);
