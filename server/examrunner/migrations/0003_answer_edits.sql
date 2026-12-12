-- Exam runner store, migration 3: answers that can be changed and replayed; where the subject was.
ALTER TABLE answer ADD COLUMN revision INTEGER NOT NULL DEFAULT 1;
ALTER TABLE answer ADD COLUMN client_at TEXT;
ALTER TABLE answer ADD COLUMN op_id TEXT;
ALTER TABLE exam_session ADD COLUMN cursor TEXT;
ALTER TABLE exam_session ADD COLUMN cursor_at TEXT;
ALTER TABLE exam_session ADD COLUMN updated_at TEXT;
UPDATE exam_session SET updated_at = COALESCE(finished_at, created_at) WHERE updated_at IS NULL;
CREATE INDEX IF NOT EXISTS exam_session_open ON exam_session (account_id, status, updated_at);
