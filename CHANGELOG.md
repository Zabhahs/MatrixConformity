# Changelog

This file records every version change in MatrixConformity: database migrations, version fields, format names, rule and key counts, importance weights and the numbers that tests pin. It is read from git, from the first commit (af78f36, 2026-12-09) to the branch tip (9aea7ce, 2026-12-12). Each line says what changed, from what to what, and in which commit; where a file changed but its version number did not move, the line says "no version number moved".

How it was read: the clone is complete (not shallow, 129 commits). Main is e3d03b6 (the merge of pull request #7, 2026-12-12); that commit is not in the local clone, so I read it from a scratch clone of origin, and its files are identical to ea279a5's. "On main" below means that state. Pull request #8 (draft, head 9aea7ce) holds the 14 commits after ea279a5. Every from-to pair and every count below was taken from the files at the commit named, not from commit messages.

## Versions now

State of the tree on branch claude/inspiring-babbage-4cqxng after polar-finish was merged into it (2026-12-13); every count below was checked against that tree's files. Where main differs, the cell says so.

| # | Thing | Path | Now | Last moved |
|---|---|---|---|---|
| 1 | Exam runner store migrations | server/examrunner/migrations/ | 5 (0001_init, 0002_query, 0003_answer_edits, 0004_demographics, 0005_answer_shown). Pinned by server/tests/test_storage.py and test_exam_flow.py (max 5) | ea279a5 |
| 2 | Universal Profile store migrations | modules/profile/uprofile/migrations/ | 2 (0001_init, 0002_query). test_durable.py compares the stored maximum to the last file | de03297 |
| 3 | Exam definition format | modules/exams/build.py (FORMAT), modules/exams/schema/exam.schema.json | exam-definition/1 | 19cd2e2 (never moved) |
| 4 | Exam definitions (no version field of their own) | modules/exams/defs/ | 11 files. Items: aacs 6, anima_animus 50, borderline_pas 73, paibor 24, pas_wechsler 11, pasq 70, pasqb 75, qcae 31, raadsr 92, soir 9, type_modes 24 | f5665c1 (11th file) |
| 5 | AACS instrument | modules/instruments/aacs.json | version "1", status adopted, 6 items | f5665c1 |
| 6 | Jungian instrument set | modules/instruments/jungian.json | version "0.1-draft", 62 items, 6 adopted | 28b7e85 (never moved) |
| 7 | Borderline and PAS draft items | modules/instruments/borderline_pas.json | no version field; date 2026-12-10, status draft, 73 items | 28b7e85 |
| 8 | PASQ item key | modules/instruments/pasq_key.json | no version field; status "probed", date 2026-12-10. Measured against PASF's "Scoring Algorithm Version 2.0, February 2026" (the file's own words) | f810407 |
| 9 | PASQ provisional key | modules/pas/data/pasq_key_provisional.json | key_id "pasq-provisional-2026-12-10", status provisional | 19cd2e2 |
| 10 | Borderline scorer and coordinate | modules/borderline/scorer.py, modules/borderline/data/coordinate.default.json | VERSION "1"; coordinate id "borderline.coordinate.default.v1" (status proposed) | 19cd2e2 |
| 11 | RAADS-R scorer | modules/raadsr/scorer.py | VERSION "1" | 19cd2e2 |
| 12 | Consistency checker | modules/consistency/check.py | VERSION "1" | 28b7e85 |
| 13 | AACS scorer | modules/aacs/scoring.py | INSTRUMENT_VERSION "AACS self form, project wording v1 (modules/instruments/aacs.json)" | f5665c1 |
| 14 | QCAE scorer | modules/qcae/scoring.py | INSTRUMENT_VERSION "Reniers et al. 2011; EMERGE item order (docs/modules/qcae.md)" | 19cd2e2 |
| 15 | Anima/Animus scorer | modules/anima_animus/scorer.py | writes the item bank's version, which is the Jungian set's "0.1-draft" | 19cd2e2 |
| 16 | PAS scorer | modules/pas/observe.py, modules/pas/supplement.py | instrument_version "NL29; <chart>" for the Wechsler form; "Primitive (<status> key <key_id>)" and "Basic (<status> key <key_id>)" for PASQ, taken from the PASQ keys; the supplement writes "modules/instruments/borderline_pas.json (draft); scoring proposed" | 19cd2e2 (observe.py), 78c52ae (supplement.py) |
| 17 | SOI-R scorer | modules/soir/observe.py | instrument_version "SOI-R <form> (Penke & Asendorpf 2008)" | 19cd2e2 |
| 18 | Insights engine | modules/insights/__init__.py, modules/insights/engine.py | __version__ "1.0.0"; each result carries version "1" | 28b7e85 |
| 19 | Write-up engine | modules/writeup/engine.py | version "1" | 66624ac |
| 20 | Descent gather | modules/descent/gather.py | version "1" | 66624ac |
| 21 | Intake module | modules/intake/__init__.py | __version__ "1.0.0" | 19265db / dc39c60 |
| 22 | Exam runner | server/examrunner/__init__.py, server/examrunner/app.py | __version__ "1"; server_version "examrunner/1" | f810407 |
| 23 | GeoNames import | server/examrunner/geonames_import.py | SCHEMA_VERSION "1" | 78c52ae |
| 24 | Profile snapshot | modules/visualizer/schema/profile.schema.json; written by the scorers, the profile export and the resolver | the schema accepts schema_version "1" or "2" (main: the fixed value "1"). The profile export (modules/profile/uprofile/export.py, SCHEMA_VERSION) writes "2" and reads "1" and "2"; the scorers still write "1". One test fixture, modules/insights/tests/fixtures/profile_cross.json, carries "1.0", which the schema does not accept | 7a9d3e2 (schema and export), 19cd2e2 (scorers) |
| 25 | Scene | modules/visualizer/schema/scene.schema.json, modules/visualizer/resolver/resolve.py | schema_version "1" (fixed); test_resolver.py pins it | 28b7e85 (schema), 78c52ae (resolver) |
| 26 | Profile data bundle | modules/profile/uprofile/bundle.py | format "matrixconformity-bundle", VERSION 1 | de03297 |
| 27 | Runner backup | server/examrunner/__main__.py | format "matrixconformity-backup", version 1 | de03297 |
| 28 | Runner data export | server/examrunner/app.py | format "matrixconformity-export/2" (main: "matrixconformity-export/1"); a reader accepts /1 and /2 (EXPORT_FORMATS) | 7a9d3e2 |
| 29 | Chart sphere cache | modules/visualizer/astrofait/chart_sphere.py | FORMAT 3 | 45d98ff |
| 30 | API paths | server/examrunner/app.py | no version in any path (all start /api/ or /healthz); 33 routes (main: 33) | f5665c1 |
| 31 | Profile key registry | modules/profile/uprofile/registry/axes.json | version 1; 361 axes (main: 288); held 104 stored, 173 passage, 84 removed; 173 passages rows (none marked `not_made` or `kept_stored`); 16 modules; 12 stations; 22 families (main: 23); 8 aliases | 7a9d3e2 (361 axes, held, passages), 1a444c1 (held 103 / 174 / 84, 174 passages rows), group 2 of the essence change, not yet committed (held 104 / 173 / 84, 173 rows; the `kept_stored` field is defined, no row carries it since X17) |
| 32 | Consistency registry | modules/consistency/registry/items.json, overlaps.json | 243 items, 8 exams, 98 overlap groups | 28b7e85 (counts never moved) |
| 33 | Insights rules | modules/insights/rules/ | 190 rules (main: 182) in 12 files: aacs 1, anima_animus 15, babylonian 9, borderline 36 (main 33), cross 34 (main 30), data 7, jyotish 12, pas 29, qcae 19 (main 18), raadsr 9, soir 7, writing 12. Also 41 thresholds and 48 tables (main: 46 tables). test_rules.py pins only a floor (at least 60 rules, at least 25 cross rules) | 46f85e9 |
| 34 | Importance weights | modules/visualizer/maps/clarity.json, tables.importance_weights | 9 modules, sum 1.0: aacs 0.04, anima_animus 0.134, borderline 0.134, jyotish 0.134, pas 0.173, qcae 0.106, raadsr 0.106, soir 0.096, journal 0.077. Main has aacs 0.0 and the older set (0.14, 0.14, 0.14, 0.18, 0.11, 0.11, 0.10, 0.08). Pinned by test_resolver.py | 4b72496 |
| 35 | Familiar map | modules/visualizer/maps/familiar.json | version "1" | 28b7e85 (never moved) |
| 36 | Forms map | modules/visualizer/maps/forms.json | version "0.1 (proposal)" | 28b7e85 (never moved) |
| 37 | Motion map | modules/visualizer/maps/motion.json | version "0.2.0" | 28b7e85 (never moved) |
| 38 | Style map | modules/visualizer/maps/style.json | version "0.1.0" | 28b7e85 (never moved) |
| 39 | Clarity, metals and sky maps | modules/visualizer/maps/clarity.json, metals.json, skybox.json | no version field (namespace names only) | 28b7e85 |
| 40 | Tree of Life | modules/structure/tree.json | no version field; arrangement "ari"; 10 sefirot plus Da'at; 22 paths; 7 ratified decisions; 6 worlds | 66624ac (decisions 3 to 7) |
| 41 | Symbol lexicons | modules/symbols/lexicon/ | no version field; alchemy 87, media 62, rosenkreutz_dante_descartes 103 entries | ca4086f |
| 42 | SOI-R norm tables | modules/soir/norms.json | no version field; dated 2026-12-12, status published | cdfbddb |
| 43 | Polar spec (not on main) | docs/design/polar-spec.json | versions key-2, frame-1, rule-1, lines-3, views-1; 21 two-pole lines | 1aa1edb |
| 44 | Vendored AstroFAIT | modules/astrofait/ | Astrolog 7.80 (README: released June 20, 2025); Swiss Ephemeris SE_VERSION "2.10.03" (sweph.h) | f0a1c75 |
| 45 | Runtime pins | .github/workflows/ci.yml, .github/workflows/pages.yml, server/Dockerfile (both stages), server/requirements.txt | Python 3.12; PyJWT 2.15.0, cryptography 50.0.1, jsonschema 4.26.0, timezonefinder 8.2.5, tzdata 2026.6 | 78c52ae (tzdata) |
| 46 | Sample data in the UI prototype | ui/prototype/js/data.js | a copy of one insights run: version "1", summary rules 182, insight_rule_count 184 (the registry now has 190, so this copy is out of date) | f5665c1 |
| 47 | Polar data files (not on main) | modules/polar/data/ (written by modules/polar/build_data.py, VERSIONS) | lines "lines-3" (21 lines), key "key-2", rule "rule-1", frame "frame-1", views "views-1" | 1aa1edb |
| 48 | Polar table export (not on main) | modules/polar/table.py | format "matrixconformity-polar-table/1" | 3e158b4 (never moved) |
| 49 | Profile items registry (not on main) | modules/exams/build.py (ITEMS_FORMAT), modules/profile/uprofile/registry/items.json | format "profile-items/1"; 459 item, 6 observer, 7 pointer and 9 entry rows | 7a9d3e2 (format), 1a444c1 (entry rows) |
| 50 | Reading functions (not on main) | readings.py in qcae, raadsr, soir, aacs, pas, anima_animus, borderline, consistency, jyotish, babylonian and intake | VERSION "1" in each; a take records it in its observation as `readings_version` | 7a9d3e2 (never moved) |

## History

Newest first. Times are author dates. Pull requests are named where the clone shows them.

### 2026-12-12 · ea279a5 · PR #7 (merged as e3d03b6)
- Exam runner store migrations: 4 to 5. New 0005_answer_shown.sql adds the answer.shown column. Test pins moved with it: [1, 2, 3, 4] to [1, 2, 3, 4, 5] and max 4 to max 5.
- Importance weights: a new entry "aacs" at 0.0. Nine entries instead of eight; the sum stays 1.0; the other eight values did not change.
- No version number moved: exam.schema.json (+4/-1), the raadsr exam definition (+10/-2), thresholds.json (+10/-5; still 41), tree.json (+124/-1; still 10 sefirot, 22 paths, 7 decisions), clarity.json (+27/-68), forms.json (+4/-4), scene.schema.json (+40), the consistency checker (+40), the insights engine (+74/-64), the exam runner app.py (+85/-75). The commit message says what these do: one source per fact, sessions score against their frozen definitions, the PAS supplement scores the pole the subject saw.

### 2026-12-12 · f5665c1 · PR #7
- New instrument modules/instruments/aacs.json: version "1" (none before), status adopted, 6 items.
- Exam definitions: 10 to 11 files. New aacs.json with 6 items; format stays exam-definition/1.
- New scorer string: AACS instrument_version "AACS self form, project wording v1 (modules/instruments/aacs.json)".
- Profile key registry: 285 to 288 axes; modules 15 to 16. Version stays 1.
- Insights rules: 184 to 182. New aacs.json with 1 rule; soir.json 10 to 7. Thresholds 42 to 41.
- Exam runner store migrations: 3 to 4. New 0004_demographics.sql adds account.sex_at_birth, gender_identity and demographics_at. Test pin [1, 2, 3] to [1, 2, 3, 4].
- API: 32 to 33 routes (new PUT /api/me/demographics).
- UI prototype sample (data.js): summary rules 184 to 182; insight_rule_count 186 to 184.
- No version number moved: the insights engine (+65/-18), the consistency checker (+8/-2; VERSION still "1"), the consistency registry (items.json +143/-71, overlaps.json +2/-2; still 243 items, 8 exams, 98 overlap groups), exam.schema.json (+7), profile.schema.json (+75), clarity.json (+1/-6), the anima_animus exam definition (+21/-10), the raadsr definition (+12/-2), tree.json (+1).

### 2026-12-12 · cdfbddb and 655ac47 · PR #7
- cdfbddb: exam definitions 9 to 10 files. New paibor.json: 24 items, status adopted, format exam-definition/1.
- cdfbddb: profile key registry 280 to 285 axes.
- cdfbddb: new modules/soir/norms.json (no version field; dated 2026-12-12, status published).
- No version number moved in cdfbddb: the consistency registry items.json (+881/-228; still 243 items), jungian.json (+3/-3; still "0.1-draft"), the SOI-R insight rules (+12/-12; still 10), thresholds.json (+5/-5; still 42), the borderline scorer (+10/-1; VERSION still "1"), the Borderline params (+8/-1), the anima_animus exam definition (+1/-1), the insights engine (+36/-1), profile.schema.json (+4).
- No version number moved in 655ac47: the pasq and pasqb exam definitions were rebuilt (+200/-200 and +149/-154 lines); item counts stay 70 and 75.

### 2026-12-12 · e68f653 · PR #7
- Exam runner store migrations: 2 to 3. New 0003_answer_edits.sql adds answer.revision, client_at and op_id, and exam_session.cursor, cursor_at and updated_at, plus an index. Test pin [1, 2] to [1, 2, 3].
- API: 27 to 32 routes. New: GET /api/exam-sessions, GET /api/exam-sessions/{id}/script, POST /api/exam-sessions/{id}/answers:batch, PUT /api/exam-sessions/{id}/answers/{exam}/{item}, PUT /api/exam-sessions/{id}/cursor.
- No version number moved: the export format stays "matrixconformity-export/1", but answers hidden by a branch change are now left out of it (commit message).

### 2026-12-11 · 45d98ff (merge of branch claude/gifted-fermat-uluzjd; no pull request number in the clone)
- Chart sphere cache: FORMAT 2 to 3. sphere.py (FORMAT 2) became chart_sphere.py (FORMAT 3); a new sphere.py kept main's route (c) generator.
- On this branch the merge brought in the Babylonian work from pull requests #4 to #6: insights rules 175 to 184, profile key registry 258 to 280 axes, modules 14 to 15.
- Rule tables (tables.json): 34 to 46, against the first parent.
- API: 26 to 27 routes (guest login, from PR #6).
- No version number moved: skybox.json and scene.schema.json gained the sky.mode, sky.tradition and sky.observer fields; style.json stays "0.1.0".

### 2026-12-11 · 4bd24a6 · PR #6 (merged as ff676ed)
- API: 26 to 27 routes. New POST /api/auth/guest.

### 2026-12-11 · 055e418 and 893c9a1 (branch claude/gifted-fermat-uluzjd)
- No version number moved: style.json stays "0.1.0".
- 893c9a1: opacity_night 0.6 to 0.4; halo_night 0.6 to 0.25.
- 055e418: eye_moon_diameter_deg 16 to 40; eye_moon_engraving 0.12 to 0.1. New keys: moon_surface "moon", eye_moon_surface "eye", eye_moon_anchor "fixed", eye_moon_fixed_az_offset_deg -26, eye_moon_fixed_alt_deg -4. scene.schema.json +20 lines; its schema_version stays "1".

### 2026-12-11 · 65655bb and ce1601d · PR #5 (merged as b1b3b13)
- No version number moved. The Babylonian council's rulings changed these files: the insights engine (+24/-4), the Babylonian engine (+33/-5), clarity.json (+5/-4), familiar.json (+56/-31; still version "1"), skybox.json (+46/-22), profile.schema.json (+1/-1), scene.schema.json (+4/-2), axes.json (+1/-1; still 280 axes).
- 65655bb: UI prototype sample (data.js, +1/-1): summary rules 174 to 184; insight_rule_count 176 to 186. ce1601d rewrote the file again (+1/-1) with the same counts.
- ce1601d (omen wording): babylonian.json +1/-1 and tables.json +1/-1; still 9 Babylonian rules.

### 2026-12-10 · de10825 (branch claude/gifted-fermat-uluzjd)
- Chart sphere cache: FORMAT 1 to 2 (every chart sphere now carries Astrolog glyphs).
- No version number moved: style.json (+95/-69; still "0.1.0"), scene.schema.json (+270/-46).

### 2026-12-10 · d090b0b, b458b5b and 52c11f9 · PR #5
- 52c11f9: importance weights from 9 entries to 8. The "babylonian" entry (0.14, which had taken the sum to 1.14) is removed; the sum is 1.0 again. New table shared_weight: Jyotish and Babylonian share the Jyotish weight.
- b458b5b: no version number moved. The shared birth-chart fidelity changed from (f_j^2 + f_b^2) / (f_j + f_b) to 1 - (1 - f_j)(1 - f_b) (clarity.json +5/-5).
- d090b0b: no version number moved. Heliacal events now come from Swiss Ephemeris swehel; babylonian.json +1/-1 (still 9 rules).
- 52c11f9 also changed, with no version number moved: familiar.json (+26/-6), skybox.json (+25/-5), scene.schema.json (+20/-4), the Babylonian rules (+4/-4), the exam runner app.py (+4/-1), the descent gather (+8/-24), the insights engine (+1/-6).

### 2026-12-10 · 0b51afb · PR #5
- Insights rules: 175 to 184. New babylonian.json with 9 rules.
- Rule tables (tables.json): 34 to 46.

### 2026-12-10 · 6b9ff51 · PR #5
- No version number moved: exam runner app.py (+30/-15), pipeline.py (+58/-6), birthtime.py (+9) and config.py (+8). server_version stays "examrunner/1". Date-only and no-time births now run the Babylonian engine (commit message).

### 2026-12-10 · d87ca39 · PR #5
- No version number moved: familiar.json (+290/-26; still "1"), skybox.json (+467/-2), scene.schema.json (+75/-11; schema_version still "1"), clarity.json (+35/-2), tree.json (+1/-1), ci.yml (+2), pages.yml (+1/-1). This is the Babylonian sky mode and the Babylonian familiar tier.

### 2026-12-10 · 0f4929d (branch claude/gifted-fermat-uluzjd)
- Chart sphere cache: none to FORMAT 1 (new sphere.py computes and caches each subject's sphere).
- Dockerfile: a new astrolog build stage, FROM python:3.12-slim.
- No version number moved: style.json (+112/-64; still "0.1.0"), scene.schema.json (+456/-2), skybox.json (+20), the exam runner app.py (+32/-3).

### 2026-12-10 · bbd5b2c · PR #5
- Profile key registry: 258 to 280 axes (Babylonian namespace at Chokhmah); modules 14 to 15.
- Importance weights: 8 to 9 entries. New "babylonian" at 0.14; the sum goes from 1.0 to 1.14 (removed again in 52c11f9).
- No version number moved: profile.schema.json (+265; schema_version still "1"), tree.json (+49/-5), the descent gather (+32/-9).

### 2026-12-10 · 79fc406 · PR #5 (merged in by 1552d0c)
- No version number moved: code-review fixes in the descent gather (+68/-15), the profile export (+32/-4) and ingest (+19/-1), and the exam runner app.py (+57/-24).

### 2026-12-10 · f0a1c75 and 8ace530 · PR #2
- New vendored engine: Astrolog 7.80 with Swiss Ephemeris SE_VERSION "2.10.03". f0a1c75 put it in vendor/astrofait; 8ace530 moved it to modules/astrofait.

### 2026-12-10 · de03297 · PR #2
- Profile store migrations: 1 to 2. New 0002_query.sql (axis levels as rows, store metadata, population index, views).
- Exam runner store migrations: none to 2. New 0001_init.sql and 0002_query.sql.
- New export format: profile bundle "matrixconformity-bundle", VERSION 1.
- New backup format: "matrixconformity-backup", version 1.
- Test pin: runner migrations [1, 2].

### 2026-12-10 · fca16d2 · PR #2
- Insights rules: 174 to 175 (borderline.json 32 to 33).
- Profile key registry: 246 to 258 axes.
- API: 23 to 26 routes (new GET /api/me/scene, GET /healthz, POST /api/auth/owner).
- New runtime pin: server/Dockerfile FROM python:3.12-slim (the file is new).
- No version number moved: thresholds.json (+66/-79; still 42), profile.schema.json (+94/-4), the borderline rules (+47/-26), the anima_animus rules (+4/-4; still 15), the data rules (+1/-1; still 7), the qcae rules (+1/-1; still 18), the exam runner app.py (+143/-11). The scorers, the insights, consistency, descent and write-up engines and the profile export gained structured logging (mclog); the profile ingest changed by +16/-1.

### 2026-12-10 · 78c52ae · PR #2
- Insights thresholds: 40 to 42.
- New GeoNames import schema: SCHEMA_VERSION "1".
- New runtime pin: tzdata==2026.6 in server/requirements.txt.
- New pages workflow (.github/workflows/pages.yml) pins Python 3.12.
- New scorer string: the PAS supplement (modules/pas/supplement.py, new file) writes instrument_version "modules/instruments/borderline_pas.json (draft); scoring proposed". The resolver's scene output carries schema_version "1".
- No version number moved: scene.schema.json (+47/-2), profile.schema.json (+18), pasq_key.json (+125/-10; still "probed").

### 2026-12-10 · f810407 · PR #2
- New exam runner: __version__ "1", server_version "examrunner/1", export format "matrixconformity-export/1", 23 routes.
- New runtime pins in server/requirements.txt: PyJWT 2.15.0, cryptography 50.0.1, jsonschema 4.26.0, timezonefinder 8.2.5.
- PASQ key status: "proposed" to "probed" (pasq_key.json +1660/-578).
- No version number moved: motion.json (+24/-24; still "0.2.0"), style.json (+1/-1; still "0.1.0").

### 2026-12-10 · 66624ac · PR #2
- Profile key registry: 237 to 246 axes; modules 12 to 14; families 11 to 23; aliases 5 to 8. Version stays 1.
- Tree of Life: ratified decisions 3 to 7; new ruling.worlds with 6 entries. Sefirot (10) and paths (22) unchanged.
- New: descent gather version "1"; write-up engine version "1".
- No version number moved: profile migration 0001_init.sql was edited in place (+2/-1: a comment on module.route and a new axis_alias.pre_ruling column). Also edited: clarity.json (+31/-11), familiar.json (+8/-7), forms.json (+1), metals.json (+2), motion.json (+13/-9), skybox.json (+30/-28), style.json (+2/-1), profile.schema.json (+10/-2), tree.json (+144/-6), the insights engine (+28/-6), the writing rules (+24/-24), the borderline rules (+4/-4; still 32), the data rules (+2/-2; still 7), the borderline instrument and its exam definition (+10/-10, +9/-9).

### 2026-12-10 · 19cd2e2 · PR #2
- New exam definitions: 9 files, format exam-definition/1, and the exam schema with the same fixed format.
- New profile key registry: version 1, 237 axes, 12 modules, 12 stations, 11 families, 5 aliases.
- New profile store migration 0001_init.sql (profile migrations: none to 1).
- New scorer versions: Borderline VERSION "1" (coordinate id "borderline.coordinate.default.v1"); RAADS-R VERSION "1"; QCAE INSTRUMENT_VERSION "Reniers et al. 2011; EMERGE item order (docs/modules/qcae.md)"; Anima/Animus writes the Jungian "0.1-draft"; PAS instrument_version "NL29; <chart>" (Wechsler) and "Primitive/Basic (<status> key <key_id>)" (PASQ); SOI-R instrument_version "SOI-R <form> (Penke & Asendorpf 2008)"; profile snapshots written with schema_version "1".
- New PASQ keys: pasq_key.json status "proposed"; pasq_key_provisional.json key_id "pasq-provisional-2026-12-10".
- Test pin: test_scoring.py holds the Anima/Animus bank at 68 items, 62 of them self items.
- No version number moved: overlaps.json (+140/-21; still 98), items.json (+2/-2; still 243), tree.json (+279/-36), skybox.json (+56/-10), profile.schema.json (+29/-3), the Jungian and Borderline instruments (jungian.json +21/-29, borderline_pas.json +34/-62).

### 2026-12-10 · 8bdc49d and ea030a1 · PR #2
- No version number moved. 8bdc49d rebuilt the consistency registry (items.json +24/-24; still 243 items, 98 overlap groups). ea030a1 applied code-review fixes (consistency checker +8/-3, insights engine +6; an unexpected profile value now blocks its own rule instead of aborting the run).

### 2026-12-10 · 28b7e85 · PR #2
- New consistency registry: 243 items, 8 exams, 98 overlap groups. Checker VERSION "1".
- New insights engine: __version__ "1.0.0", result version "1", 174 rules in 10 files (anima_animus 15, borderline 32, cross 30, data 7, jyotish 12, pas 29, qcae 18, raadsr 9, soir 10, writing 12), 40 thresholds, 34 tables.
- New tree.json: arrangement "ari", 10 sefirot plus Da'at, 22 paths, 3 ratified decisions. The file notes that it supersedes the Kircher/Golden Dawn arrangement (arrangement_audited).
- New visualizer maps and schemas: familiar "1", forms "0.1 (proposal)", motion "0.2.0", style "0.1.0"; clarity, metals and skybox have no version. profile.schema.json and scene.schema.json fix schema_version at "1".
- New importance weights (8 modules, sum 1.0): anima_animus 0.14, borderline 0.14, journal 0.08, jyotish 0.14, pas 0.18, qcae 0.11, raadsr 0.11, soir 0.10.
- New instruments: jungian.json version "0.1-draft" (62 items, 6 adopted); borderline_pas.json (no version field, dated 2026-12-10, draft, 73 items).
- New CI pin: Python 3.12 (ci.yml).
- UI prototype sample (data.js): summary rules 174; insight_rule_count 176.

### 2026-12-10 · ca4086f, dc39c60 and 19265db · PR #1 (merge a387a1a, dated 2026-12-09) and PR #2
- New symbol lexicons (ca4086f, PR #1): alchemy 87, media 62, rosenkreutz_dante_descartes 103 entries. No version field.
- New intake module: __version__ "1.0.0". The same change exists twice, as dc39c60 (PR #1's branch) and 19265db (the branch that became PR #2). Many early commits exist in such pairs with identical messages.

### 2026-12-09 · af78f36
- First commit. Nothing versioned.

Pull requests #3 (90858e6, a Borderline wording change in docs/modules/borderline.md) and #4 (c2597d3, the default owner passphrase) moved no versioned thing.

## Not yet on main

Pull request #8 (draft). Fourteen commits, 5ccca03 to 9aea7ce, all on 2026-12-12. Only three changed a versioned thing.

### 2026-12-13 · the essence change, group 2
Group 2 of docs/design/essence.md's build plan (the chart engines: `jyotish` at Chokhmah, `babylonian` at Hod), on top of e2133a0, with X13, X17, X18 and T16 of docs/OPEN-ITEMS.md (decided by delegation). No version number or format name moved: the reading functions stay `VERSION` "1", the snapshot schema_version "2", the export "matrixconformity-export/2", registry/items.json "profile-items/1" (`python3 -m exams build` wrote nothing), the registry version 1. What moved:
- Jyotish take (modules/profile/uprofile/ingest.py `jyotish`), new takes only: the observation records `readings_version` "1". No longer stored (worked out when the vessel is opened, equal to what the engine gave): `jyotish.lagna`, `jyotish.moon_sign`, `jyotish.janma_nakshatra`, `jyotish.positions.KetuMean`, `jyotish.frame.asc_azimuth`, `jyotish.frame.ecliptic_tilt`, `jyotish.saturn.sade_sati_cycles`, and, by X17, the six dated readings `jyotish.mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase`, `dhaiya`, `pratyantardasha_window` (13 fewer values a take). Still stored: the positions, `jyotish.frame.ramc`, `mc`, `obliquity`, `jyotish.ayanamsa_deg`, the three period lists and Saturn's transits. By X18, a take that points to the birth observation keeps no copy of the birth input in `extra` (`birth_local`, `birth_utc`, `lat`, `lon`); a take without the pointer keeps it, and the readings fall back to it.
- Babylonian take (`babylonian`), new takes only: `readings_version` "1". No longer stored: `babylonian.sun_sign`, `moon_sign`, `moon_sign_uncertain`, `eclipse.kind`, `eclipse.land`, `eclipse.jupiter_present`, `calendar.day_uncertain`, `moon.waxing`, `frame.known`, `frame.lat` (10 fewer values a take; 9 for a date-only reading, which has no `frame.lat`). `babylonian.omens` stays stored (X13). `extra` keeps the `tradition`, `calendar` and `zodiac` provenance; by X18 it keeps `birth` (the birth input) only for a take without the pointer to the birth observation. `babylonian.frame.lat` is now read at each opening from Keter's latitude through the take's pointer. Tree-council-4 (TC4-9, as corrected by C4-6) lists that pointer's delivery to Hod as off the paths until decision 4 is applied; decision 4 was decided by delegation (T9 of docs/OPEN-ITEMS.md, status "to apply"), and applying it labels the delivery Bet 4 then Ayin 20, as for the journal. Applying T9 is not part of group 2.
- Because the observation and the values are part of a take's content hash, the same engine document ingested again makes a new take beside one stored before; nothing stored is rewritten.
- New constants `BIRTH_INPUT` in modules/jyotish/jyotish.py (`birth_local`, `birth_utc`, `lat`, `lon`) and modules/babylonian/engine.py (`birth`): the engine fields that make the birth-input copy in `extra`. Both chart ingests filter them out of `extra` when the take has a pointer (X18).
- Opening (modules/descent/passage.py): `DROP_REMOVED` gains `jyotish` and `babylonian` (3 to 5 modules; neither holds a removed key). `stored_part` takes a `view`, where the take's pointers are followed (the ingest builds it from the store's subject takes), keeps a row marked `kept_stored` as it keeps `not_made` (none is marked since X17), and checks a reading it leaves out against the take as it will be stored, so that one kept reading cannot hide another. New `as_scored(snapshot, modules)`: a done group's new take in a raw snapshot shown with its readings for its own date; server/examrunner/pipeline.py calls it before `score_borderline`, so the Borderline feeds' record does not move (until M2, group 6).
- Profile key registry (axes.json; version stays 1; 361 axes): X13 moves `babylonian.omens` from held "passage" to "stored" and removes its `passages` row, the one marked `not_made`. Held counts 103 / 174 / 84 to 104 / 173 / 84; `passages` 174 to 173 rows. The row field `kept_stored` (a reading its function makes but a new take stores as well) is defined in the `about` text; the six dated Jyotish rows that carried it while X17 waited do not carry it, and a new take no longer stores them. The test fixture uprofile/tests/fixtures/derived_keys_table.json follows (`babylonian.omens` ESSENCE).
- `python3 -m uprofile series` answers a worked-out key as `query --history` does (each take opened); before, it printed only stored value rows.
- Readers moved: modules/visualizer/resolver/sky.py rule 51 reads the Moon's waxing from the gather only; it no longer works it out from the elongation when a take has no illumination (the illumination is still drawn from it). modules/visualizer/resolver/familiar.py `babylonian_unit` takes the sign of the Babylonian Moon or Sun unit from the gathered `babylonian.moon_sign` or `sun_sign`; it reads the sign from the longitude only when the gather has none. The uncertain-range handling (`lon_range`, the first sign of the range) stays in the familiar. maps/familiar.json is not changed (the scene's `maps` hashes stay).
- Comparison (tools/compare): new scenarios `babylonian_place` (date and place, no time; check 1) and `birth_entered_again` (birth data entered three times: date only, in full, then corrected; check 5, with the export read back). allowed.json 22 to 29 entries, the 7 new ones marked "group 2": the Jyotish and the Babylonian readings move from the take's values to the export's `readings` block (equal values; section 10); an earlier chart take's pointer to the birth observation (section 10's list, X10; the 0a entry covered only the main take); and four `removed` entries, all in the export only and each key named: an earlier Jyotish take's 13 readings (X17; 26 paths set aside), an earlier Babylonian take's 10 readings (X17; 38 paths), a Jyotish take's six dated readings for its own date (X17; 26 paths) and the birth input fields of a chart take that has the pointer (X18; Jyotish `birth_local`, `birth_utc`, `lat`, `lon`, Babylonian `birth`; 120 paths). Against 747e637: 30 tasks, 723 outputs, 0 with differences (PASS).
- Decided by delegation (X17 and X18, statement 21, in line with statement 20 item 2 and the precedent of X14; both were waiting for the owner when group 2 was first built): X17, chart readings may leave the export when they belong to an earlier take or to the take's own date; they are worked out again, equal, when the export is read back. `passage.as_scored` still gives the Borderline scorer the take's-date values at a finish; a server test fails if that call is removed. Today the Jyotish feeds are recorded only and their values are not stored, so the Borderline record cannot move either way; the call matters once a later group's feed modules lose their stored readings. X18, a chart take that points to the birth observation keeps no copy of the birth input.
- Tests changed to the new truth (none removed, none skipped): descent `test_removed_keys_dropped_only_for_the_groups_done` (five modules); uprofile `test_jyotish_engine_output`, `test_engine_output` and `test_beside_a_jyotish_reading` read the readings from the opened view and assert they are not stored; uprofile `test_registry` (173 rows; 104 / 173 / 84; the omens row gone); server `test_babylonian` `test_date_only` and `test_full_birth_after_date_only_complements`, and `test_insights_review` `test_review`, find `babylonian.sun_sign`, `jyotish.lagna` and the mean Ketu in the export's readings block or the gather, not among the take's values. Server `test_e2e` `test_flow` asserts the take's values do not hold `jyotish.mahadasha` and the export's `readings` block does (X17). Server `test_passage`: a chart take's pointer is followed in the export, and a chart's readings are checked against the values the engine's document gave (captured at the ingest); `EssenceIsEnough.test_full_battery_with_birth_data_and_about_you` counts the readings still stored, which was above 100 and is 99 now that a new Jyotish take stores none of its six dated readings (the 99 are PAS 18, QCAE 10, RAADS-R 6, SOI-R 8, Anima / Animus 32, AACS 1, Borderline 24), so its floor is 90. New tests: descent `GroupTwoStoresTheEssence` (7, among them the six dated readings, a take stored without them opening to the old build's values on its own date and later, and `as_scored` giving the Borderline scorer the take's-date values at a finish), uprofile `test_a_chart_take_that_points_to_the_birth_observation` and `test_an_export_read_back_gives_the_dated_readings_back_equal`, server `test_chart_takes_store_the_essence` (a chart take keeps no birth copy and stores none of the readings), resolver `test_babylonian_unit_reads_the_gathered_sign`.
- Documents: docs/modules/jyotish.md, babylonian.md and profile.md (held counts, `series`, X17 and X18); docs/design/essence.md (1.1, 1.3, 1.4, 2.3, 4.1, 4.2, 9, 10, Appendix A, the group 2 row and as-built note, "Left to the owner" for T16); derived-keys.md (T16: the six birth keys kept stored; X13: the omens ESSENCE); tools/compare/README.md.
- Undo: X13, the owner's words "keep the omen inputs and work the omens out" (the row back, held "passage", the omen inputs kept as essence). X17, "chart readings stay in the export": the readings block also lists earlier takes' readings and each take's own-date values (or the chart ingests store the six dated readings and the others again, with `kept_stored` on the six rows), and the four X17 and X18 `removed` entries of allowed.json that name them go. X18, "chart takes keep the birth copy": delete the `BIRTH_INPUT` filter in both chart ingests and remove its `removed` entry. The familiar, put back `jy.sign_of` as the unit's sign. Group 2, take the two modules out of `DROP_REMOVED` and the `_chart_essence` call out of the two chart ingests, then remove the group 2 entries of allowed.json. Takes stored in between keep what they stored; their readings are still worked out when they are opened.

### 2026-12-13 · the essence change, group 1
Group 1 of docs/design/essence.md's build plan (Da'at and Hod: consistency, journal, chat intake), on top of 7679554, with T11 of docs/OPEN-ITEMS.md (decided by delegation: the journal entries are Hod's essence). No version number or format name moved: the reading functions stay `VERSION` "1", the snapshot schema_version "2", the export "matrixconformity-export/2", registry/items.json "profile-items/1", the registry version 1. What moved:
- Combined consistency take (server/examrunner/pipeline.py `store_consistency`), new takes only: stores `consistency.comparisons`, `consistency.divergences` and `consistency.asked_once` (the owner's question Q4 keeps them stored), with its observation and `extra`. No longer stored: `consistency.count`, `consistency.unexplained`, the 9 `consistency.score.*` keys (worked out from the take when the vessel is opened, equal to what was stored), `consistency.severity` and `consistency.compared` (removed: nothing reads them). Up to 13 fewer values per combined take. The session records (role "record") are unchanged and stay out of the snapshot.
- Journal take (modules/profile/uprofile/ingest.py `journal`): with `entries` in the stats document (new option `python3 -m intake stats --journal --entries`), each entry is stored as answer rows (instrument `journal`, codes `<n>.<field>`, up to 9 fields an entry) and no `journal.*` value; without `entries`, only `journal.entries_count`, `journal.words` and `journal.span_days` are stored (the other 16 counts were stored before). `intake stats --journal` without `--entries` prints exactly what it printed before; its counts now come from `intake/readings.py` `journal_counts`, the code the opening uses.
- Chat intake take (`intake_manifest`): `intake.span_days` no longer stored (7 to 6 values); it is worked out from `intake.first_day` and `intake.last_day` on opening.
- Opening (modules/descent/passage.py): `DROP_REMOVED` gains `consistency`, `journal` and `intake`, so their `removed` keys leave every take when it is opened, old ones included. New `stored_part` (what a new take of a done group stores) and `as_stored` (a done group's worked-out whole numbers are given as the store reads them back: 1.0 as 1). `consistency.readings.work_out` gives `consistency.score.total` as None when nothing was compared (the passage keeps a None only for a take that records its `readings_version`).
- Profile key registry (axes.json; version stays 1; 361 axes): T11 moves 15 `journal.*` entries from held "stored": `journal.entries_count` and `journal.words` to "passage", 13 to "removed" (`quoted_words`, `median_words`, `max_words`, `first`, `last`, `active_days`, `max_gap_days`, `titled`, `time_inferred`, `with_quotes`, `by_year`, `sources`, `conversations`). Held counts 118 / 172 / 71 to 103 / 174 / 84. `passages` 172 to 174 rows; `journal.span_days` is made from the entries' epochs (from `journal.first` and `journal.last` in a take stored before). The test fixture uprofile/tests/fixtures/derived_keys_table.json follows (15 verdicts).
- registry/items.json (made by `python3 -m exams build`): new row kind `entry`, 9 rows (the journal entry's fields, with the readings made from each); counts gain `"entry": 9`; still 459 item, 6 observer, 7 pointer rows.
- Comparison (tools/compare/allowed.json): 12 to 17 entries, each marked "group 1": the group's 8 removed keys leave the gather, the opened takes and the export's profile (3 entries, section 6 and 10); Da'at's counts and scores move from the combined take's values to the export's `readings` block (equal values); an earlier combined take's counts and scores leave its values in the export (the readings block lists current readings only; reported as a design point). Against 747e637: all six checks, 599 outputs, 0 with differences.
- Tests changed to the new truth (none removed, none skipped): descent `test_no_removed_key_is_dropped_yet` became `test_removed_keys_dropped_only_for_the_groups_done`; descent `test_journal_and_intake` works the journal out from entries; uprofile `test_journal_stats_mapped_to_profile` and `test_intake_manifest` (what is stored); uprofile `test_registry` counts (174 rows; 103 / 174 / 84); server `test_data_chain` reads Da'at's scores from the opened view; server `test_passage` checks Da'at's worked-out readings against the scorer's own combination of the session records. New tests: descent `GroupOneStoresTheEssence` (7), intake `test_entries_are_the_journal_essence_in_the_profile`.
- Documents: docs/modules/consistency.md, intake.md (9.7), profile.md, insights.md (key table); docs/design/essence.md (1.1, 1.3, 1.5, 4.1, the council table, Appendix A, the build plan's group 1 note, "Left to the owner" item 6) and derived-keys.md (writing counts, 15 table rows) for T11.
- Undo: T11, the owner's words "ratify TC3-5" (the journal counts held "stored" again, the 15 verdicts back, the entry rows out); group 1, take the three modules out of `DROP_REMOVED` and the `stored_part` calls out of `store_consistency`, `journal` and `intake_manifest`, then remove the group 1 entries of allowed.json. Takes stored in between keep what they stored; their readings are still worked out when they are opened.
- After the two verifiers (same day). Journal and chat intake takes now record `readings_version` "1" in their observation (the version of intake/readings.py; TC3-18), as the exam runner's takes do; the export shows it under X10's existing entry. Because the observation is part of a take's content hash, the same stats document or manifest ingested again now makes a new take beside one stored before; nothing stored is rewritten.
- `as_stored` acts only on a take that records `readings_version` (a take a done group may have stored without its readings). A reading filled into a take that records none comes back as the function returns it, as before group 1 (`journal.span_days` 310.0 stays a float). The decoding is now one function, uprofile/registry.py `number_as_read`, which `Axis.decode` and the passage both call.
- New `descent.passage.disagreements(snapshot)`: every reading a take of a done group stores although its function gives back another value.
- Comparison tool (tools/compare): a new output `kept` beside every `readings` output (and `readback_kept`, and one per sample profile), listing `disagreements`; empty in the old build. A new step `writing` (the journal fixture through the tree's intake store and `intake stats --journal`, with `--entries` where the tree has it, and a chat manifest, through the profile store's ingest). A new scenario `journal_and_chat` (checks 1, 2 and 5, with the export read back), and the `old_store` scenario's old build now also writes a journal and a chat take. Outputs compared: 599 to 678 (27 to 28 tasks). allowed.json: 17 to 22 entries, all marked "group 1": the 13 journal counts T11 removed leave the gather, the opened takes and the export's profile (3 entries, naming T11); the journal's readings and the chat intake's span move from the take's values to the export's `readings` block (2 entries, equal values). The entry for an earlier combined take's counts and scores now says it is not on section 10's list and waits for the owner. Against 747e637: all six checks, 28 tasks, 678 outputs, 0 with differences.
- Station names left code text: descent/passage.py's comment, intake/readings.py's docstring and the items.json `about` text (made again by `python3 -m exams build`) name modules, not spheres.
- Tests: new descent `test_a_reading_filled_into_an_old_take_keeps_the_functions_form`, `test_an_old_journal_take_keeps_its_three_readings_and_drops_the_counts_nothing_reads`, `test_a_reading_its_function_does_not_give_back_is_kept_and_listed`; new uprofile `test_journal_and_intake_takes_record_the_reading_version`. Server `test_passage` now checks Da'at's worked-out readings against the combined consistency the finish itself made (Pipeline.store_consistency's result), which must also equal the combination made again from the session records.
- Documents: essence.md section 1.5 (T11's two departures), 2.3 (Hod 15 worked out, 3 read at Da'at; totals 174 and 58), 3.1 (Hod's functions), 4.1 (a removed key read in an old take), 10 (the wording of "the 10 removed keys"), the group 1 row (21 removed, 15 worked out) and key list (the 13), and the as-built note; derived-keys.md rows `journal.first`, `last`, `span_days` and the writing counts' source.

### 2026-12-13 · polar lines and explorer, finished
- Polar data files (modules/polar/data/, written by modules/polar/build_data.py from docs/design/polar-spec.json): lines.json "lines-2" to "lines-3". made_at of the 15 cross-sphere lines "Da'at" to "Yesod gather" (pooled at the Yesod gather, not stored; resolution T1; the pooling code is not built yet); new fields `namespace` and `channel` on all 21 (`polar`, Tav for the 15; anima_animus Tav, soir Tzadi, raadsr Nun for the 6; X4) and `made_at_note`; FACE's poles "My other side brings out my best / worst" to "My feminine or masculine side brings out my best / worst" (P-24). key-2, frame-1 and views-1 did not move.
- rule.json stays "rule-1": the OPEN test vector's sd 0.7987 to 0.799, half_width 0.5535 to 0.5537, confidence 0.4465 to 0.4463 (the exact figures). No position changes.
- docs/design/polar-spec.json: versions gain lines "lines-3" and views "views-1" (key-2, frame-1, rule-1 unchanged); axes[].made_at "Da'at (cross-sphere)" to "Yesod (pooled at the gather, not stored)" for the 15, and the home module and channel for the 6, with new `namespace` and `channel`; new block `where_made`; the export schema gains lines_version, views_version, each take's `soir_form` and the key items' `formats_by_form`; starmap.shape gains lines_version and views_version, its as_of and orientation recorded as decided (P-18). The spec was key-1 (365 placed, 100 left out) at 52c868b and key-2 (358 placed, 107 left out) at 3e158b4.
- Explorer export, format still "matrixconformity-polar-table/1": each take gains `soir_form`; a SOI-R answer given on the 5-point form keeps `_meta.form`; SOI-R key items gain `formats_by_form` (X2).
- Star-map print (modules/polar/starmap.py and the page's button): gains lines_version and views_version; `orientation_decided` now says the turn is put to the owner (P-18t); a previous print of the same or a later week is refused.
- Scorer (modules/polar/score.py and tools/explorer/js/scorer.js): with an as-of time, a row with no time is left out (it counted before). No version number moved.
- Generated population (modules/polar/synth.py): RAADS-R cover prior diagnoses is now answered by about three in five of those who took RAADS-R, from its own random stream; no other answer moved. Defaults stay 313 people, seed 786.
- Explorer bundled sample: tools/explorer/sample/sample.js, 12 generated people, seed 313 (`cd modules && python3 -m polar synth -n 12 --seed 313 --behind none -o <outside the repository> --js ../tools/explorer/sample/sample.js`), about 1.2 MB; now in the repository. The full 313-person sample is no longer expected there; the browser tests write it into a temporary folder.
- Command line (modules/polar/cli.py): `-o` and `--js` create a missing folder (also `starmap -o`); the `.js` file's first line now says "the same data as the JSON export the same command wrote" (it said "the JSON file beside it"). sample.js was remade; only that line moved.
- Tests: polar 69 to 81 (none skipped; two used to skip without the sample); explorer: new test_compact_sample.py (6 tests) and compact_flow.js; test_table.py's made_at expectation "Da'at" to "Yesod gather".

### 2026-12-13 · the Babylonian reading moves to Hod (fourth tree council)
Decided by delegation (statement 21): `docs/audit/tree-council-4/resolution.md`, "The changes to make", applied on top of 7a9d3e2. No version number or format name moved. What moved:
- Tree of Life (modules/structure/tree.json; no version field; still 7 ratified decisions, 13 placement rows): `ruling.namespace_stations.babylonian` chokhmah to hod; the graph node's station hod (`station_as_found` stays chokhmah) and label "Babylonian sky reading (Hod; complements Jyotish)"; the design edge babylonian to tiferet.relay on path 14 replaced by babylonian to yesod.gather on path 22; the edges input to babylonian and about_you to babylonian go from path 11 to "off-path" (with a note; `gd_path` stays 11); path 11 loses its Babylonian feed (`removed_feed` records it); path 14's and path 22's descent notes; the 11 `babylonian` entries of `sefirot[chokhmah].assigned` moved to Hod; Hod's and Yesod's ratified lists gain the Babylonian reading and the AACS (`amended_by`); the Hod and Yesod placement rows; decision 4 gains `amended_by` and `amendment`; finding 2's evidence; finding 10 ("Feeds off the paths") gains `amended_by` and `amendment` with the audit's new count (C4-6; its verdict stays "deviates"); `ruling.proposals.input_routes` gains `babylonian` [4, 20]. The audit: off-path edges 46 to 48 (19 to 21 in tracked documents); routes row `babylonian | hod | 22 10 | Qof Tav`; He's feed `input -> jyotish`.
- Profile key registry (modules/profile/uprofile/registry/axes.json): version stays 1; counts unchanged (361 axes, 16 modules, 12 stations, 172 passages rows). The babylonian module row: station chokhmah to hod, route "14 9 10" to "22 10" (the sync takes both from tree.json; the row is its fallback). Station occupants: Chokhmah "Jyotish"; Hod "the Babylonian sky reading; intake: chat and journal"; Yesod "Anima / Animus, the AACS, and the Yesod gather". No axis or passages row keeps a station any more, so none changed. A store reports station Hod and route "22 10" for every Babylonian take, old or new, at its next open.
- registry/items.json (format stays "profile-items/1"; still 459 item, 6 observer, 7 pointer rows): the Babylonian chart pointer's `via` "path 11, He (keter to chokhmah)" to "off the paths: no channel joins keter and hod; proposed label under decision 4: path 4, Bet, then path 20, Ayin". modules/exams/build.py writes that wording when no channel joins the two stations.
- Clarity map (modules/visualizer/maps/clarity.json; no version field; importance weights unchanged): `tables.body.row_stand_in` `{"jyotish": ["babylonian"]}` to `{"jyotish": ["babylonian"], "journal": ["babylonian"]}`; the basis texts of `shared_weight`, `left_leg` and `head_right`. Its content hash in each scene's `maps` entry: 27450d97… to 03e28436….
- Descent golden file modules/descent/tests/fixtures/gathered_routes.json: the 48 `babylonian.*` keys of `sample_full`, station chokhmah to hod and route [14, 9, 10] to [22, 10] (96 values); nothing else. modules/descent/tests/test_descent.py: the same station and route in 4 assertions and the class docstring; the test `test_relayed_with_its_route_and_extra` is renamed `test_gathered_with_its_route_and_extra`, and the docstring of `test_complements_a_jyotish_reading` now says both namespaces are gathered (jyotish.* by the relay, babylonian.* with the lower stations). No assertion was dropped.
- Prototype (ui/prototype/js/app.js): the tree view labels Hod "Babylonian sky; chat + journal" (was "Chat + journal"); its ring is unchanged. Comments only, no behaviour: modules/visualizer/resolver/fidelity.py (where the two charts sit; what `row_stand_in` does) and modules/descent/gather.py (how each chart is gathered; the lower stations' list) (D1 to D3).
- The four committed scenes (modules/visualizer/renderer/scenes/; schema_version stays "1"): the clarity.json hash in all four; in `sample_babylonian_only` and `sample_babylonian_place` also `clarity.zone.*`, `clarity.body_plan` (the left leg melts last) and the Babylonian inputs' station, route and letters in the explain view (131 explain entries change in each of the two: the 16 `clarity.zone.*`, `clarity.body_plan`, and 114 entries that take a Babylonian input, `sky.graha.*`, `sky.frame.*`, `sky.moon.*`, `sky.mode`, `sky.equinox_marker.lon`, `sky.stars.seed`, `sky.band.sign_opacity` and `familiar.unit`, whose values do not change). `sample_full` is rebuilt with `--armillary visualizer/astrofait/sphere.sample.json`.
- Not moved: `clarity.total`, every module value, every insight text, the write-up, the gather's, insights' and write-up's versions. The insights JSON's `routes` map changes for Babylonian keys (32 values in `sample_full`, 28 in each Babylonian-only sample).
- Comparison (tools/compare): against ee50738 it failed by this move's differences only (checks 2, 3, 4 and 5; 172 of 599 outputs). The same move was then applied to the old build, as commit 747e637 on branch claude/pre-reduction-build (ee50738 is the build before the move), and OLD_COMMIT in tools/compare/compare.py now names 747e637. Against it the comparison passes: all six checks, 599 outputs, 0 with differences. allowed.json is unchanged (12 entries): the move belongs to no Build plan group. Four text-only edits made after verification are not on 747e637: finding 10's amendment in tree.json, the rewrapped comment in fidelity.py, and the test's new name and docstring in test_descent.py. None changes an output.
- Documents (no version): G1 to G15 of the list; also a dated note under item 4 of the resolution's "What a person will see differently" (the explain entries above), and docs/design/essence.md section 1.4 (the birth pointer is opened into Hod's vessel for the Babylonian reading, Chokhmah's for Jyotish).
- Undo (the owner's words "Babylonian back to Chokhmah"): reverse every item above in tree.json, axes.json and clarity.json (or revert the commit that holds this block), and set back the Hod label in app.js and the comments in fidelity.py and gather.py; then from modules/ run `python3 -m exams build`, `python3 -m descent.tests.test_descent --write-golden` with test_descent.py's station, route and wording set back (the test name too), and the four scene commands of docs/visualizer/resolver.md. Set OLD_COMMIT in tools/compare/compare.py back to ee50738 too.

### 2026-12-13 · the essence change, working copy, not yet committed
- New tools/compare/ (the before-and-after comparison of docs/design/essence.md section 10; an internal tool, in no test suite): `python3 tools/compare/compare.py` from the repository root runs the old build and the working tree through the same steps with a fixed clock and prints PASS or FAIL. The old build was 9aea7ce when the tool was made, then ee50738 (see the entry for 83d51b6 below). It is now 747e637 on branch claude/pre-reduction-build: ee50738 is the build before the Babylonian reading moved to Hod, and 747e637 is that build with the move (tools/compare/compare.py, OLD_COMMIT). Allowed differences: tools/compare/allowed.json, at first snapshot ids and times only (the counts as later steps added entries are below). No version, format or count moved.
- Step 0a, first half (the passage and the reading functions; no output moved: the comparison passes against ee50738 on all six checks, 599 outputs, with no new allowed difference):
  - New modules/descent/passage.py: the `Essence` object (module, take, answers, answer_sets, values, extra, history), `open_take`, `open_snapshot`, `resolve_pointer`. The gather's as-of view opens every take it keeps through it (the main take and each earlier one, once per descent).
  - New readings.py in qcae, raadsr, soir, aacs, pas, anima_animus, borderline, consistency, jyotish, babylonian and intake (intake serves `journal` and `intake`): each with `VERSION` "1". A take may record the version it was scored under in the observation field `readings_version`; no take records it yet.
  - Profile key registry (modules/profile/uprofile/registry/axes.json): 360 to 361 axes (`consistency.score.paibor` named; it was registered before only through the family `consistency.score.*`). Every entry gains `held`: 118 stored, 172 passage, 71 removed. New list `passages`: 172 rows. Registry version stays 1; families stay 22.
  - New generated file modules/profile/uprofile/registry/items.json, format "profile-items/1": 459 item rows, 6 observer rows, 7 pointer rows (the 465 item definitions of modules/exams/defs). `python -m exams build` writes it; `--check` now covers it too.
  - The Jyotish as-of reader moved from modules/descent/asof.py to modules/jyotish/readings.py; descent/asof.py re-exports its names. The gather's own version stays "1"; the Borderline scorer stays "1".
- Step 0a, second half (insights, write-up and scene unchanged: the comparison passes against ee50738 on all six checks, 599 outputs; the export's differences are listed in tools/compare/allowed.json, each marked "0a"):
  - Profile snapshot (modules/profile/uprofile/export.py, modules/visualizer/schema/profile.schema.json): schema_version "1" to "2". Each take, the earlier ones too, carries its `answers` ({instrument: {item: answer}}); each earlier take carries its own `extra`; a module carries its `answer_sets` (role "responses" observations). Readers accept "1" and "2". The ingest reads all three back in; a snapshot of version 1 reads in as before.
  - Runner data export (server/examrunner/app.py): format "matrixconformity-export/1" to "matrixconformity-export/2". New block `readings`: every reading of the export's gather that is worked out at a passage, with value, home, station, passage, route and `worked_out`. `exam_sessions` unchanged.
  - Da'at's session records: each finished session's consistency check is stored in the profile as an observation of the new role "record" (module consistency, id `consistency-record-<session>`; an explanation adds `consistency-record-<session>-x<n>-<tag>`), holding its comparisons, divergences and ask-once record. The finish, the explanations and the follow-up prompts read them there; a session finished before records were kept is read from the runner's copy. The combined consistency take is still stored (until group 1), now without `extra.filled_responses`; so is the runner's copy. New Store methods `append_record` and `records`.
  - Chart takes: the Jyotish and Babylonian takes record `birth_observation`, the id of the subject.birth observation the engines ran on; `Pipeline.birth_subject` returns that id (it returned the take's time).
  - Query tool (`python3 -m uprofile query`): new option `--as-of`; `--current`, `--history`, `--population` and `--pivot` answer the 172 worked-out keys by opening the vessels.
  - Prototype (ui/prototype/build_data.py): data.js gains `gathered` (each sample's gather, earlier takes and readings block) when it is next generated; js/data.js was not regenerated (see task.md).
  - Comparison (tools/compare/allowed.json): 2 to 9 allowed differences.
- Step 0b (every observation stores its answers; insights, write-up and scene unchanged: the comparison passes against ee50738 on all six checks, 599 outputs; the export's new differences are listed in tools/compare/allowed.json, each marked "0b"):
  - Answer rows per person, new: PAS up to 146 (on its takes; `pasqc` and `pasqbs` without a PAS take on an answer set), Anima / Animus 62 (and each observer's 6 on an answer set), Borderline 64 (40 item answers, PAI-BOR's 24 as given), RAADS-R 80 (new takes; the side block's `items` stays beside them for now). Perspective under arousal without a QCAE take: a new answer set. The readings are still stored beside the answers.
  - New observation fields on the takes the pipeline stores: `readings_version` "1" (TC3-18; also on the Anima / Animus scorer's output), `carried_over` (a group the session lacked and where it came from), `unanswered` (carry-over items shown and not answered). New answer sets (role "responses"): `qcae-<session>-set`, `pas-<session>-set`. No registry key, item row, schema or format version moved.
  - Answers filled from "About you" (the Anima / Animus routing), the RAADS-R cover's gender and age, and merged items are stored as pointers, not copies.
  - Anima / Animus scorer output (no version field): gains `answers` and, with observers, `answer_sets`.
  - Profile store: `Store.records` gives each observation's `answers`; the ingest links an answer set handed in with a take to it. Exam runner: the carry-over is read from the profile, from the runner's copy only for a session finished before step 0b.
  - Comparison (tools/compare/allowed.json): 9 to 12 allowed differences.
- Fixes after two reviews of steps 0a and 0b (insights, write-up and scene unchanged; see task.md for the comparison's result):
  - Comparison: new rule kind `changed` (tools/compare/jsondiff.py: one exact old value to one exact new value at a path). The export format and snapshot schema_version entries use it, so only "matrixconformity-export/1" to "/2" and "1" to "2" are set aside; before, any value was. Still 12 entries. Each 0a and 0b entry now says it goes beyond section 10's list (section 9 plans it; the owner has not ruled), and the two carry-over entries say they are a builder's departure from section 5, rule 4.
  - Profile key registry (axes.json): the 172 `passages` rows no longer keep a copy of their station and passage, and the 92 axes that kept a copy of their module's station no longer do; both are worked out from tree.json, with the same values as before. The `babylonian.omens` row gains `not_made` (its function does not make it yet, so it stays stored). The three PAS compensation rows name modules/exams/defs/pasqb.json in `made_from`. Version stays 1; 361 axes; held 118 stored, 172 passage, 71 removed.
  - registry/items.json (format stays "profile-items/1"; still 459 item, 6 observer, 7 pointer rows): the RAADS-R cover's age now points to `subject.birth.date` (with `overlap_from` jyotish.birth_date), as the pipeline points; the cover's gender gains `else_points_to` `subject.gender_identity`.
  - Jyotish engine (modules/jyotish/jyotish.py, no version field): it picks the running periods and Saturn's phase from its day-rounded lists by the rule the passage uses (`readings.containing_engine`, `saturn_phase`). Same output on 90 runs of the three recorded charts at midnight as-of dates; it differs only for an as-of with a time of day after a bound on that day, or a bound exactly at midnight UTC.
  - Ingest: an earlier take first read from an export of format 1 (values only) and read again from format 2 (with its side block and answers) is kept as stored, as "unchanged"; before, it was refused.
  - Exam runner: an explanation no longer writes the runner's copy (`exam_session.consistency`); it is kept in the profile as a session record, as before.
  - Borderline readings: the scorer's settings are read again when the parameters or the rulings file change (before, once per process).

### 2026-12-13 · the Pole Sphere explorer, working copy, not yet committed
- New tools/explorer/ (the owner's internal explorer; docs/modules/polar.md, "The explorer"): a static page in plain JavaScript and WebGL2, no version field of its own. It reads export format "matrixconformity-polar-table/1" with the data-file versions inside it: lines "lines-2", key "key-2", rule "rule-1", frame "frame-1", views "views-1". It writes the weekly star-map print in the spec's starmap shape (print_id YYYY-Www, as of Monday 12:13 UTC, hold radius 0.12).
- Commands: open tools/explorer/index.html from disk (bundled sample), or serve tools/explorer/ and open index.html?data=URL; tests `python3 -m unittest discover -s tools/explorer/tests -v` (from the repository root).
- modules/polar/synth.py: a retake could ask for more exams than the person had (it failed for 5,000 people); no version number moved, and the 313-person sample with seed 786 comes out byte for byte the same.

### 2026-12-13 · 83d51b6 · the scene of a full battery
- modules/visualizer/resolver/form.py: the scene no longer fails for a profile holding the full battery (a symbol that lost a merge was read again). No version number moved. The same fix is on the recovery branch claude/pre-reduction-build (ee50738, which is 9aea7ce plus this fix), so the old build can be tested end to end; tools/compare/ now takes ee50738 as the old build.

### 2026-12-13 · the number register
- New number register modules/symbols/numbers.json: version 2 (version 1 was the first draft, corrected the same day after a second agent checked it): 44 numbers, 90 meanings. Reading copy docs/symbols/numbers.md. New modules/symbols/abjad.py (the letter table and the sum of a word or phrase) with modules/symbols/tests/test_abjad.py, which recomputes every abjad sum in the register.
- New modules/symbols/number_candidates.json: 97 free numbers found in the code, 23 of them changing nothing a person sees and nothing measured.
- Profile store benchmark (modules/profile/uprofile/cli.py, `bench --subjects`): default 1000 to 313, the one neutral number with an apt register number. No version number moved.

### 2026-12-12 · working copy, not yet committed
- New module modules/polar/ (the polar scorer; docs/modules/polar.md). Data files: lines.json "lines-2" (lines-1 plus made_at and spheres), key.json "key-2", rule.json "rule-1", frame.json "frame-1", views.json "views-1" (the PAS's own axes, outside the frame). 465 definitions, 358 on one of the 21 lines, 107 left out.
- New export format "matrixconformity-polar-table/1" (the spec's table_contract), written by `python3 -m polar table` and `python3 -m polar synth`; sample tools/explorer/sample/population.json and sample.js (313 generated people, seed 786).
- Commands, run from modules/: `python3 -m polar check`, `python3 -m polar score FILE`, `python3 -m polar table (--runner-db DB [--profile-db DB] | --export FILE... | --synth N)`, `python3 -m polar synth [-n 313] [--seed 786]`.

### 2026-12-12 21:57 · 52c868b
- New docs/design/polar-spec.json: versions key "key-1", frame "frame-1", rule "rule-1"; 21 two-pole lines (15 across spheres, 6 within one sphere). Its own counts block says 465 definitions, 365 placed, 100 left out.

### 2026-12-12 21:22 · 46f85e9
- Profile key registry: 288 to 360 axes; families 23 to 22. Version stays 1; modules stay 16.
- Insights rules: 182 to 190. borderline.json 33 to 36, cross.json 30 to 34, qcae.json 18 to 19. Rule tables 46 to 48.
- No version number moved: tree.json (+25/-57; still 10 sefirot, 22 paths, 7 decisions), profile.schema.json (+123/-17), clarity.json (+3/-55), familiar.json (+3/-5), forms.json (+2/-12), motion.json (+7/-7), skybox.json (+60/-67), alchemy.json (+1/-7; still 87 entries), the Borderline params (+2/-66), the Borderline scorer (+48/-46; VERSION still "1"), the RAADS-R scorer (+6/-5; still "1"), the QCAE scoring (+10/-11), the consistency checker (+15/-6; still "1"), the descent gather (+12/-30; still "1"), the insights engine (+24/-16), the Anima/Animus scorer (+28/-17), the data rules (+3/-3; still 7). The commit message says the 13 copied feed values were removed, Borderline reads its own keys, and the scorers stop storing intermediate values that nothing reads.

### 2026-12-12 19:48 · 4b72496
- Importance weights: aacs 0.0 to 0.04; the others scaled by 0.96: anima_animus 0.14 to 0.134, borderline 0.14 to 0.134, jyotish 0.14 to 0.134, pas 0.18 to 0.173, qcae 0.11 to 0.106, raadsr 0.11 to 0.106, soir 0.10 to 0.096, journal 0.08 to 0.077. The sum is 1.0.
- Test pin: test_resolver.py now requires the nine modules (all but babylonian) to sum to 1.0 and aacs to equal 0.04; it also pins new clarity figures (for example total 0.755 to 0.725).
- scene.schema.json +1/-1; no version number moved.

No other branch-only commit touched a versioned thing. 9aea7ce changed docs/VISION.md only. The UI prototype sample (data.js) still says summary rules 182 and insight_rule_count 184, while the registry holds 190.
