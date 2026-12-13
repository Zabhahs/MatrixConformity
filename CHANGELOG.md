# Changelog

This file records every version change in MatrixConformity: database migrations, version fields, format names, rule and key counts, importance weights and the numbers that tests pin. It is read from git, from the first commit (af78f36, 2026-12-09) to the branch tip (9aea7ce, 2026-12-12). Each line says what changed, from what to what, and in which commit; where a file changed but its version number did not move, the line says "no version number moved".

How it was read: the clone is complete (not shallow, 129 commits). Main is e3d03b6 (the merge of pull request #7, 2026-12-12); that commit is not in the local clone, so I read it from a scratch clone of origin, and its files are identical to ea279a5's. "On main" below means that state. Pull request #8 (draft, head 9aea7ce) holds the 14 commits after ea279a5. Every from-to pair and every count below was taken from the files at the commit named, not from commit messages.

## Versions now

State at the branch tip, 9aea7ce. Where main differs, the cell says so.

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
| 24 | Profile snapshot | modules/visualizer/schema/profile.schema.json; written by the scorers, the profile export and the resolver | schema_version "1" (a fixed value in the schema). One test fixture, modules/insights/tests/fixtures/profile_cross.json, carries "1.0", which the schema's fixed value "1" does not accept | 28b7e85 (schema), 19cd2e2 (scorers) |
| 25 | Scene | modules/visualizer/schema/scene.schema.json, modules/visualizer/resolver/resolve.py | schema_version "1" (fixed); test_resolver.py pins it | 28b7e85 (schema), 78c52ae (resolver) |
| 26 | Profile data bundle | modules/profile/uprofile/bundle.py | format "matrixconformity-bundle", VERSION 1 | de03297 |
| 27 | Runner backup | server/examrunner/__main__.py | format "matrixconformity-backup", version 1 | de03297 |
| 28 | Runner data export | server/examrunner/app.py | format "matrixconformity-export/1" | f810407 |
| 29 | Chart sphere cache | modules/visualizer/astrofait/chart_sphere.py | FORMAT 3 | 45d98ff |
| 30 | API paths | server/examrunner/app.py | no version in any path (all start /api/ or /healthz); 33 routes (main: 33) | f5665c1 |
| 31 | Profile key registry | modules/profile/uprofile/registry/axes.json | version 1; 360 axes (main: 288); 16 modules; 12 stations; 22 families (main: 23); 8 aliases | 46f85e9 |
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
| 43 | Polar spec (branch only) | docs/design/polar-spec.json | versions key-1, frame-1, rule-1, as committed in 52c868b; 21 two-pole lines. The working copy is being edited now and was not read | 52c868b |
| 44 | Vendored AstroFAIT | modules/astrofait/ | Astrolog 7.80 (README: released June 20, 2025); Swiss Ephemeris SE_VERSION "2.10.03" (sweph.h) | f0a1c75 |
| 45 | Runtime pins | .github/workflows/ci.yml, .github/workflows/pages.yml, server/Dockerfile (both stages), server/requirements.txt | Python 3.12; PyJWT 2.15.0, cryptography 50.0.1, jsonschema 4.26.0, timezonefinder 8.2.5, tzdata 2026.6 | 78c52ae (tzdata) |
| 46 | Sample data in the UI prototype | ui/prototype/js/data.js | a copy of one insights run: version "1", summary rules 182, insight_rule_count 184 (the registry now has 190, so this copy is out of date) | f5665c1 |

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

### 2026-12-13 · the essence change, working copy, not yet committed
- New tools/compare/ (the before-and-after comparison of docs/design/essence.md section 10; an internal tool, in no test suite): `python3 tools/compare/compare.py` from the repository root runs the old build (9aea7ce) and the working tree through the same steps with a fixed clock and prints PASS or FAIL. It passes on the working tree as it stands. Allowed differences: tools/compare/allowed.json, with snapshot ids and times only. No version, format or count moved.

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
