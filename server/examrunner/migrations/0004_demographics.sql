-- Exam runner store, migration 4: the two demographic answers, asked once on the "About you" screen
-- (docs/VISION.md, eleventh statement). Values: modules/anima_animus/routing.py ENUMS.
ALTER TABLE account ADD COLUMN sex_at_birth TEXT;
ALTER TABLE account ADD COLUMN gender_identity TEXT;
ALTER TABLE account ADD COLUMN demographics_at TEXT;
