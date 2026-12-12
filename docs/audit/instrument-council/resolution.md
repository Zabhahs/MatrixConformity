# Instrument council: resolution

Papers: `psychometrics.md`, `systems.md`, `vision.md` (this folder). Owner's rulings:
`docs/VISION.md`, eleventh, twelfth and thirteenth statements. 2026-12-12. Where the papers differ,
the decisions below are final. The systems checklist is the backbone; the psychometrics paper gives
the scoring.

## Decisions

**A. SOI-R norms: a position, no cut-off.** `T.soir_norm` is deleted. The four `SOIR-*-NORM` rules
become one, `SOIR-NORM-POSITION`: it always fires and says in words which facet sits furthest from
its group's mean and on which side; no number on screen. Norm row: `subject.gender_identity` (man →
male, woman → female), else `subject.sex_at_birth` if male or female, else the pooled row of both
sexes, exact from the published N, M and SD (M = (n₁M₁ + n₂M₂)/N; SD² = [(n₁−1)SD₁² + (n₂−1)SD₂² +
n₁n₂/N·(M₁−M₂)²]/(N−1)). The in-session `anima_animus.input.*` answers are read only when neither
subject key is recorded (sessions that predate them). Age: whole years from `subject.birth.date`
to the take; outside a table, the nearest group, marked `age_outside_table`. z and the row are
stored on the SOI-R observation (`extra.norm`), not as profile keys. No second Desire-minus-Behavior
gap.

**B. Demographics once.** Asked once on the "About you" screen, before the first exam: "Sex at
birth" (Male / Female / Intersex / Prefer not to say), then "What sex or gender do you identify
with?" (Man / Woman / Non-binary / Prefer not to say). Values are the existing
`anima_animus.routing.ENUMS` (prefer not to say = `unknown`). Stored as account columns and as the
profile keys `subject.sex_at_birth` and `subject.gender_identity` (key observations of module
`subject`, so the birth take keeps its values). Items with `profile_fill` leave the path once the
key holds a given answer ("prefer not to say" is not one): the Anima / Animus routing items
`sex_at_birth`, `gender_identity` (filled) and `sex_now` (for man or woman), and the RAADS-R cover items `cover.gender`, `cover.age` (derived through the existing
ask-once overlaps). A field the account lacks is asked in-session and written back at finish.
Answers already stored in open sessions keep their place. Systems item 12 (Homunculus) is not
built: the Homunculus is not in code.

**C. AACS: a new module beside the TMF.** Six self-report items, 0–10 (0 extremely masculine, 5
equally masculine and feminine, 10 extremely feminine); item 4 is "How masculine or feminine do you
feel?". `aacs.continuum` = mean / 10, with 5 of 6 answered. One insight in words. Self form only.
The TMF-based Anima / Animus form is unchanged in behaviour; the `aacs` → `tmf_` remap is removed.
The AACS and the TMF are two separate readings (thirteenth statement: "AACS is direct. they expose
different surfaces"): both are always asked, and no ask-once or merge overlap lets one stand in for
the other. The AACS questions are not redundant with the BPD questions (twelfth statement), checked
by a test, and the AACS does not feed the Borderline composite.

**D. Open items.** The SOI-R norm threshold, the AACS slots and item bank, and the repeated
demographics are marked ruled in `TODO.md`, `docs/design/open-points.md` and
`implementation_plan.md` (VISION statements 11 and 12); the closed asks are removed from those
lists.

## Change list

- `modules/soir/norms.py`: `row_sex`, `pooled_row`, `nearest_group`, `mean_frac`, `reading`;
  `cell` takes male, female or pooled and the nearest age group. `observe.py`: `extra.norm` from
  `profile_values`. Tests updated.
- `modules/insights`: `thresholds.json` without `soir_norm`; `soir.json` with `SOIR-NORM-POSITION`;
  engine functions `soir_norm_frac`, `soir_norm_far`, `soir_norm_side`, `soir_norm_group`,
  `soir_norm_gap`, `aacs_side`; `aacs` mapped to its own module; EXAMS rows for `aacs.` and
  `subject.`; `rules/aacs.json` (`AACS-SIDE`); `keys.py` reads `docs/modules/aacs.md`.
  `tests/test_soir_norms.py` rewritten.
- `server/examrunner`: `migrations/0004_demographics.sql`; `app.py` `PUT /api/me/demographics`,
  `_me` fields, write-back at finish; `runner.py` `profile_fill` on the path and in the script,
  `by_exam` fills, `consistency_responses` adds the profile's demographics and birth date;
  `pipeline.py` SOI-R norm inputs and the `aacs` job. New `tests/test_demographics.py`; pipeline and
  review tests updated.
- `modules/exams`: `profile_fill` in the schema, the sequence and the builder; new `aacs` exam;
  the `not_included` note dropped; tests.
- `modules/consistency`: registry exam `aacs` → module `aacs`, wordings from
  `modules/instruments/aacs.json`; `aacs11` is a 0–10 Likert scale; registry rebuilt; tests.
- `modules/anima_animus`: remap removed; fixture block renamed `tmf`.
- New `modules/aacs/` (scorer, CLI, tests incl. non-redundancy) and `modules/instruments/aacs.json`.
- Registration: `axes.json` (module `aacs`, `aacs.continuum`, `subject.sex_at_birth`,
  `subject.gender_identity`), `profile.schema.json`, `tree.json` (`aacs` at Yesod),
  `visualizer/resolver/fidelity.py`, `visualizer/maps/clarity.json`.
- UI: `ui/prototype/live.html` and `js/live.js` ("About you" selects, route to it while answers are
  missing); `js/app.js` (the Anima form shows the two answers read-only, no "Sex now").
- Code review, fixed with regression tests: profile answers marked `profile` in the consistency
  responses and injected only for the exams that read them, so they derive without counting as exams
  taken; the anima_animus exam-form reader skips `aacs`; a skipped row is filled from the profile; an
  AACS take under 5 answers stores nothing; "unknown" is not a given answer and `sex_now` stays asked
  for non-binary or unknown; the profile keys are written before the account, and finish repairs a
  missing profile key; the insight names the age group read outside a table, and a negative age is
  refused.
- Docs: `docs/modules/{aacs,server,soi-r,insights,anima-animus-scorer}.md`,
  `docs/research/aacs/proposed-form.md`; `TODO.md`, `docs/design/open-points.md`,
  `implementation_plan.md`, `task.md`.
