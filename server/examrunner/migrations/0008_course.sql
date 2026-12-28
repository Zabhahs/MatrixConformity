-- Exam runner store, migration 8: the course and its hands (docs/design/daily-loop-api.md section 4). A course is one
-- exam_session of kind 'course' that holds every instrument; course_no counts an account's courses from 1.
ALTER TABLE exam_session ADD COLUMN kind TEXT NOT NULL DEFAULT 'session';
ALTER TABLE exam_session ADD COLUMN course_no INTEGER;
CREATE UNIQUE INDEX exam_session_course ON exam_session (account_id, course_no);
-- presentation_assigned: "cards" or "list", assigned once; account.presentation, the person's own choice, comes first
ALTER TABLE account ADD COLUMN presentation_assigned TEXT;
-- meta: JSON, for an answer in a course: group, subscale, position (0 the scale's low end, 1 its high end, in the
-- scored direction), local_date, shown_pole; from the client: hand, presentation, ms_on_card, changes
ALTER TABLE answer ADD COLUMN meta TEXT;
-- done_on, done_hand: the hand that closed the group. locked_at: when its answers went into a score
CREATE TABLE group_state (
  session_id TEXT NOT NULL REFERENCES exam_session(id),
  group_id   TEXT NOT NULL,
  started_at TEXT NOT NULL,
  done_at    TEXT,
  done_on    TEXT,
  done_hand  INTEGER,
  locked_at  TEXT,
  PRIMARY KEY (session_id, group_id)
);
CREATE TABLE exam_progress (
  session_id TEXT NOT NULL REFERENCES exam_session(id),
  exam       TEXT NOT NULL,
  started_at TEXT NOT NULL,
  done_at    TEXT,
  done_on    TEXT,
  done_hand  INTEGER,
  PRIMARY KEY (session_id, exam)
);
-- One row for each hand. cards: JSON, in dealing order. divergences: JSON, the ids of the divergences the consistency
-- check found when the hand closed and no earlier hand of the course had (the check itself is exam_session.consistency).
CREATE TABLE daily_plan (
  account_id  INTEGER NOT NULL REFERENCES account(id),
  local_date  TEXT NOT NULL,
  number      INTEGER NOT NULL,
  session_id  TEXT NOT NULL REFERENCES exam_session(id),
  cards       TEXT NOT NULL,
  dealt_at    TEXT NOT NULL,
  done_at     TEXT,
  divergences TEXT,
  PRIMARY KEY (account_id, local_date, number)
);
CREATE INDEX daily_plan_session ON daily_plan (session_id);

-- Cards against the plain list (decision L3): one row for each subscale and presentation. mean_position is on 0 to 1.
CREATE VIEW v_presentation AS
SELECT m.exam, m.subscale, m.presentation, count(DISTINCT m.account_id) AS people, count(*) AS cards,
       sum(m.skipped) AS skips, avg(m.position) AS mean_position, avg(m.ms_on_card) AS mean_ms_on_card
FROM (SELECT s.account_id, n.exam, n.skipped, CAST(n.meta AS {json}) ->> 'subscale' AS subscale,
             CAST(n.meta AS {json}) ->> 'presentation' AS presentation,
             CAST(CAST(n.meta AS {json}) ->> 'position' AS DOUBLE PRECISION) AS position,
             CAST(CAST(n.meta AS {json}) ->> 'ms_on_card' AS DOUBLE PRECISION) AS ms_on_card
      FROM answer n JOIN exam_session s ON s.id = n.session_id WHERE n.meta IS NOT NULL) m
WHERE m.presentation IS NOT NULL AND m.subscale IS NOT NULL
GROUP BY m.exam, m.subscale, m.presentation;
