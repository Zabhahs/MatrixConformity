-- Exam runner store, migration 2: indexes for per-account reads and the views a person can query.
CREATE INDEX IF NOT EXISTS exam_session_by_account ON exam_session (account_id, created_at);
CREATE INDEX IF NOT EXISTS auth_session_by_account ON auth_session (account_id);

-- Every answer with its account's subject id and its session.
CREATE VIEW v_answer AS
SELECT a.subject_uid AS subject, s.id AS session, s.status AS session_status, n.exam, n.item, n.answer,
       n.before_16, n.skipped, n.via, n.answered_at
FROM answer n
JOIN exam_session s ON s.id = n.session_id
JOIN account a ON a.id = s.account_id;

-- Exam sessions with their answer counts.
CREATE VIEW v_exam_session AS
SELECT a.subject_uid AS subject, s.id AS session, s.exams, s.status, s.created_at, s.finished_at, s.scored,
       (SELECT count(*) FROM answer n WHERE n.session_id = s.id) AS answers
FROM exam_session s
JOIN account a ON a.id = s.account_id
