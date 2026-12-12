-- Exam runner store, migration 5: what an item with `fills` showed when it was answered ({"by": profile key,
-- "pole": its value then}), so the scorer reads the pole the subject saw (docs/modules/server.md, Pipeline).
ALTER TABLE answer ADD COLUMN shown TEXT;
