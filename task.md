# Babylonian sky backup — checklist (see implementation_plan.md)

- [x] Phase 0 research reports and plan (`docs/research/babylonian-sky/`)
- [x] Phase 1 (heliacal: swehel.cpp, `swe_heliacal_ut`, D2) engine and driver (`modules/babylonian/`, swehel.cpp, stub, tests, CI)
- [x] Phase 2 profile, structure, descent (schema, axes, ingest, export, tree, gather, fidelity, samples)
- [x] Phase 3 server and UI (pipeline, put_birth date-only, tests, live.js)
- [x] Phase 4 visualizer (jy.py, sky, familiar, renderer)
- [x] Phase 5 armillary (sphere.py, armillary.html tradition mode, dw2json.py, render.sh)
- [x] Phase 6 insights and write-up
- [x] Phase 7 docs and TODO

## Tasks: real-time sky and armillary landmark

- [x] A. Renderer: real Sun position, day/golden/night blend, armillary mesh from sphere data, fog cap and height-graded haze, night halo in the fog, bloom, motes, ground texture, regionAt, observer/clock/fit options
- [x] B. Resolver/server/AstroFAIT: per-chart sphere on the server (built, cached), `scene.armillary`, `scene.sky.observer`, `style.time_of_day`, `style.armillary`, schema, scenes, tests, docs
- [x] C. App: Soul view and hero on the WebGL renderer, observer from device (no prompt), regionAt taps, 2D fallback in the same palette
- [x] Integration: armillary keys in map and schema, gzip on server responses, scenes re-resolved, day/golden/night screenshots, resolver 32 OK, server 85 OK (1 skipped)
- [ ] Retake `desktop-01-welcome.png` / `phone-01-welcome.png` (hero now runs the renderer)
- [ ] Docker image build (not verifiable here)

---

# Tasks: daily practice (third plan in `implementation_plan.md`)

Approved by the owner on 2026-12-12 with the recommended decisions P1–P11. The owner's direction
is in `docs/VISION.md`. `[ ]` to do, `[/]` in progress, `[x]` done.

## Build (approved phases)
- [x] Phase 1: answer changes, saving, resume (server) — Sonnet (25 new tests; server suite 139 OK, 3 skipped)
- [x] Phase 2a: Back / Next, outbox, resume, phone shell and test screen (`live.js`, `live.html`, `aero.css`) — Opus (14 headless checks OK)
- [x] Phase 2b: renderer and armillary on phones (`soul.js`, `renderer.js`, `embed.js`, `armillary.html`) — Sonnet
- [x] Phase 2c: the static prototype brought to match (`index.html`, `app.js`), `docs/ui/frutiger-aero.md` — Sonnet (240 page states checked, 0 failures)
- [x] Phase 2c, remainder: the plan's 2c items in the live app (`live.js`, `live.html`, `aero.css`, `soul.js`, `renderer.js`) — Sonnet
- [x] Integration: server suite 139 OK (3 skipped) and browser checks OK; committed and pushed
- [ ] Phases 3–19: revised to the vision, awaiting the owner's approval (`implementation_plan.md`, third plan)

## Vision (owner's second statement)
- [x] The owner's words on file: `docs/VISION.md`
- [x] Chakra mirror marked as to do: `TODO.md` §7
- [x] Architectural requirements: `docs/research/product/architecture.md` — Opus
- [x] Loop council (three Opus councillors, mobile monetization): `docs/audit/loop-council/`
- [x] Council resolution (`docs/audit/loop-council/resolution.md`), and the plan revised from the UX findings, the council and the owner's five statements — Opus

## Instrument gaps (owner's tenth statement)
- [x] AACS: the article's text supplied by the owner and recorded (`docs/research/aacs/`); the six slots serve the TMF in the scorer and were left as they are; proposed wordings for an AACS form in `proposed-form.md`
- [ ] AACS: the owner's choice of A (TMF with attribution), B (an AACS-form block) or C (both) — `TODO.md` §3
- [x] PAI-BOR: 24 items from the owner's codebooks, takeable exam, feature network fed (`docs/research/pai-bor/source.md`)
- [x] SOI-R norm tables reproduced (`modules/soir/norms.json`); the four norm insights run; the cut is proposed
- [ ] The project's own matrix (late stage; `TODO.md` §7)

## Instrument council (owner's eleventh, twelfth and thirteenth statements)

Resolution: `docs/audit/instrument-council/resolution.md`.

- [x] SOI-R norms read as a position with no cut-off: `T.soir_norm` deleted, the four norm rules replaced by SOIR-NORM-POSITION (words only); row from identity, else sex at birth, else both sexes pooled; nearest age group outside a table; z and the row stored on the SOI-R observation (`extra.norm`)
- [x] Demographics asked once: account columns (migration 0004), `PUT /api/me/demographics`, `subject.sex_at_birth` and `subject.gender_identity`, `profile_fill` on the Anima / Animus routing items and the RAADS-R cover items, write-back of in-session answers, "About you" selects in the live UI
- [x] AACS as a new module beside the TMF (`modules/aacs`, exam `aacs`, `aacs.continuum`, insight AACS-SIDE, `docs/modules/aacs.md`); the `aacs` → `tmf_` remap removed; a separate reading from the TMF, both asked
- [x] AACS questions checked against the BPD questions (`modules/aacs/tests/test_non_redundancy.py`); the AACS does not feed the Borderline composite
- [x] Docs and open lists updated (`TODO.md`, `docs/design/open-points.md`, `implementation_plan.md`)
- [x] Code review findings fixed, each with a regression test

## Data chain, resolver A (server, exams, consistency, borderline, pas, aacs, Jyotish re-dating)

From `docs/audit/data-chain/review.md`; owner's direction: one source per fact, no back-pollution, data
moving forward through the stations. Each fix has a regression test that fails on the tree before it.

- [x] 1. Borderline re-score keeps the DSM, ICD-11 and Bollas parts (earlier item blocks, per block)
- [x] 2. Consistency is the subject's: `consistency.check.combine` over every finished session; an explanation no longer re-dates a session's take
- [x] 3. Jyotish running periods re-read for the gather's date whenever the take's own as-of differs (`descent/asof.py`, `gather.as_of_view`); sub-periods laid out from the mahadasha when the lists do not cover the date
- [x] 4. Earlier answers only from finished sessions, visible answers, latest complete set per group
- [x] 5. A failing consistency check records `not_scored.consistency`; the scorers run on the raw answers; the session reaches `scored`
- [x] 7. Sex at birth and gender identity: `subject.*` the one store; `/api/me` reads it; no session write-back; account columns moved once and cleared
- [x] 8. Birth data: `subject.birth.*` written first (atomic with the stale-key nulls); a refusal is 503 and changes nothing; every reader reads the profile; both readings cleared when not computed
- [x] 9. Sequence rows carry order, prefill and the display frame; scorers' adapters and `present` read them
- [x] 11. `PROFILE_RESPONSES` removed; injection from the session's `profile_fill` rows (`from` derived from the registry at build)
- [x] 14. `pasqbs` pole stored with the answer (`answer.shown`, migration 0005) and read by the PAS scorer
- [x] Follow-up: a short AACS take is reported in `not_scored`
- [x] Follow-up: no account copy of the demographics left to repair
- [x] Follow-up: `PUT /api/me/birth` refuses a future birth date (and a future UTC instant)
- [x] `docs/modules/server.md` updated
- [x] Resolver B: `insights.profile.window()` to read the gathered (re-dated) Jyotish values; SOI-R `LEGACY_KEYS` and the clarity coverage to read `subject.*`, not `anima_animus.input.*` (done in resolver B's section below)

## Data chain, resolver B (SOI-R, insights, visualizer, structure, profile, QCAE, RAADS-R, docs, workflow graphic)

- [x] 6. SOI-R norm position computed once, at the take (`soir.observe` → `extra.norm`, or `extra.norm_refused`); the gather carries it with the SOI-R `measure` (`descent/gather.py` `MEASURE_EXTRA`); the insights read it and no longer recompute row, age or z
- [x] 10. One fidelity formula: `visualizer.resolver.resolve.gather()` runs the symbol binding and Da'at once; the resolver, the insights (`profile.Snapshot`) and the write-up (`writeup/source.py`) read the same `clarity.*`, gates and `symbol.active`; `insights.key_fidelity` reads `clarity.<module>`; `descent gather` makes the same gather by default; `borderline.flags.self_harm_positive` passes a closed gate (owner's decision of 2026-12-10)
- [x] 12. Ranges, item counts and cut points read from the scorers: `qcae/scoring.py` (`ITEM_COUNT`, `score_range`), `raadsr/key.py` (`CUT`, `ITEMS_IN`, `score_range`), `soir/scoring.py` (`facet_range`); insights `RANGES`, thresholds (`value_from`), clarity tables (`resolve.scorer_tables`), `form.py` and `norm.py` no longer hold copies; one age helper (`soir.norms.age_at` → `consistency.check.age_on`); `form.grain_frequency` now doubles at the cut, as the scorer counts it
- [x] 13. AACS: `tree.json` graph node, edges and design edge; `about_you` (`subject.*`) node at Keter; `audit.py` checks every station's namespaces are drawn; Da'at vessel (`fidelity.MODULES`, `clarity.json`, scene schema; importance weight 0.04, set on 2026-12-12 on the owner's instruction, VISION statement 14); `forms.json` polarity text corrected; `docs/ARCHITECTURE.md`, `docs/modules/aacs.md`
- [x] 3 (B's side). `insights.profile.window()` reads the gathered running period and the dates from `descent.asof.period_lists`, the gather's own lists
- [x] 7 (B's side). SOI-R norms read only `subject.*` (`LEGACY_KEYS` removed); Da'at's Anima / Animus coverage reads `subject.sex_at_birth` and `subject.gender_identity`; `sample_full.json` carries a `subject` block
- [x] Workflow graphic `docs/system-map.html`: About you (asked once) → answers store → exam definitions → scorers (AACS, PAI-BOR, SOI-R norm at the take) → profile (`subject.*`) → letters and Da'at once → relay → gather → resolver, insights, write-up → renderer; the fidelity box no longer drawn above the profile; headless check clean at 1280 and 390 px
- [x] Docs: `docs/ARCHITECTURE.md`, `docs/modules/insights.md`, `soi-r.md`, `soir-scorer.md`, `writeup.md`, `raadsr-scorer.md`, `aacs.md`; a dated note in `docs/audit/tree-of-life.md`
- [x] Owner: the AACS importance weight in `clarity.total`: 0.04, set on 2026-12-12 on the owner's instruction (VISION statement 14)

## No values outside the registry; Tiferet separated (owner's fifteenth to seventeenth and nineteenth statements)

- [x] Every reading a scorer or engine kept in a take's `extra` is a registered key in its home module's namespace: `axes.json` (with `meaning` and `station` on the new rows), `profile.schema.json`, the module documents' Profile dimensions (the insights' key list), the insights `RANGES` and the resolver's key ranges (read from the defining module); 288 → 360 axes
- [x] Jyotish and Babylonian: one `profile_keys` per engine; the ingest stores the readings as values and keeps provenance in `extra`; nothing in the gather is named `extra` (`jyotish.frame.*`, `jyotish.periods.*`, `jyotish.saturn.*`, `babylonian.calendar.*`, …); the as-of reader, insights timing, skybox, familiar and motion read the keys; the observer and the star seed read `subject.birth.*`
- [x] SOI-R norm as `soir.norm.*` keys (`MEASURE_EXTRA` removed; the insights read the keys); QCAE PT-arousal stability written as a value; consistency comparisons as `consistency.comparisons`; AACS answers filed as response rows
- [x] Station-correct readings (statement 16): `pas.contact_instability`, `pas.repression`, `pas.episodic`, `pas.regression`, `pas.stress` (Binah), `raadsr.autistic_overlap` (Gevurah), `qcae.contagion_vs_perspective` (Chesed), computed by their home modules (`*/signals.py`); Borderline reads the keys
- [x] Copied feeds dropped: the 13 `borderline.feeds.*.value` keys; the feed switches kept as the run's record
- [x] Tiferet (statement 17): Borderline's readings from its own answers only (`dsm.4` without the SOI-R blend; AMPD empathy and intimacy from their items only; plain deficits); the coordinate the one mixing point over the descending feeds (weights unchanged); SOI-R and Anima / Animus feeds removed (feeds, switches, tree edges and path feeds, audit expectations); `borderline.sexual_avoidance` and `borderline.states.autistic_overlap` out of the namespace; fidelity from Borderline's own items; re-scored only for PAS, QCAE, RAADS-R, Jyotish
- [x] Reduced (statement 19), not stored: Borderline components and core deficits, Anima / Animus integration value and components, routing summaries and type ties, PAS NL working and deviations, RAADS-R cut flags, QCAE PT spread, SOI-R gap restatements and norm SDs, Jyotish MC altitude / azimuth, nonagesimal, dasha balance, Babylonian elongation, watch, Moon's star, day range, month flag
- [x] Read-forward: `modules/descent/legacy.py` lifts an older take's `extra` to keys at read time and ignores the copied and moved keys; tests in descent, insights (SOI-R), consistency and profile
- [x] Insight rules (proposed, words only, continuous strength): BL-CORE-EMOTION, BL-CORE-INTERPERSONAL, BL-CORE-IDENTITY, QCAE-PT-UNDER-AROUSAL, X-DESIRE-AHEAD-CLOSENESS, X-BEHAVIOR-AHEAD-IMPULSE, X-POLARITY-GAP-CLOSENESS, X-FIRST-STAGE-IDENTITY; SOIR-NORM-POSITION reads the keys
- [x] Goldens through the repo's paths: descent `--write-golden`; the four scenes with `visualizer.resolver resolve`; samples brought to the current form (Borderline block, `subject.birth.*`)
- [x] Docs: module documents, scorer documents, `ARCHITECTURE.md`, `system-map.html`, a dated note in `docs/audit/tree-of-life.md`
- [ ] Owner: the derived values inside a module that remain (D in the report's table), for the reduction pass
- [ ] `ui/prototype/js/data.js` not regenerated (prototype snapshot, stale before this change)

## 2026-12-13 · the essence change (owner's nineteenth and twentieth statements; docs/design/essence.md, Build plan)

- [x] The old build kept on `claude/pre-reduction-build` (9aea7ce) and extracted for the comparison
- [x] The before-and-after comparison, built before any code change: `tools/compare/` (one command, `python3 tools/compare/compare.py`; checks 1 to 6 of section 10, each selectable; a fixed clock and fixed random ids; the allowed differences in `allowed.json`, snapshot ids and times only)
- [x] It passes on the working tree as it stands, and fails on a throwaway altered copy (every check showed differences)
- [ ] The observer sequence goes through the store, not the server: the server has no way for an observer to answer yet
- [ ] After the full battery, `GET /api/me/scene` answers 500 in both builds (a KeyError in `visualizer/resolver/form.py` `merge_and_converge`); the comparison records the error and carries the scene end to end on a partial battery. Not fixed: it is not part of this change
- [ ] Step 0a, step 0b, groups 1 to 6 (each proven with the comparison before its readings stop being stored)
- [ ] Check 7 (only if the owner adds the purity test) and check 8 (cost, once after group 6)

## 2026-12-13 · the essence change, step 0a first half (the passage and the reading functions)

- [x] `modules/descent/passage.py`: `Essence`, `open_take`, `open_snapshot`, `resolve_pointer`. A module's readings are found through the registry's `passages` rows. What a module needs (side-block answers, earlier takes, every answer set, a dated re-read) is declared in its own `readings.py`, so the passage names no station
- [x] `readings.py` with `HOME`, `VERSION` "1", `READINGS` and `work_out` in qcae, raadsr, soir, aacs, pas, anima_animus, borderline, consistency, jyotish, babylonian and intake (journal and intake). Each shares its scorer's code: one implementation
- [x] RAADS-R through `key.py` and `signals.py`. Borderline through the scorer's own-answer parts; the scorer now imports `feeds.py` only inside the coordinate's run, so the readings never load it. Da'at through `check.combine` and `check.scores`. Jyotish through the as-of period readers (moved into `jyotish/readings.py`) and `frame()`. PAS by replaying its scorer
- [x] `as_of_view` opens every kept take through `open_take`, keeps each take's own side block, and picks the current take among role `take` only. The as-of reader loop is gone from the gather
- [x] One opening per descent: `resolve.gather()` and `resolve.resolve()` pass the view `daat_phase()` opened into `descend()`
- [x] Registry: `held` on all 361 entries (from the audit's table); `passages` (172 rows; each row's station and channel worked out from `tree.json` by `registry.passage_of`); `consistency.score.paibor` named; `registry/items.json` generated by `python -m exams build`
- [x] Tests: each `work_out` equals what its scorer stored for every `passage` key (unit takes; the full battery through the server with two answer patterns and with items skipped; PAS across sessions). Old takes keep their stored readings. `held` and `passages` agree with the audit's table
- [x] The comparison passes (all six checks, no new allowed difference); every suite passes
- [ ] Step 0a, second half: the chart takes' pointer to the birth observation; Da'at's session records in the profile, with the runner's copy no longer read; answers, answer sets and `extra` in the export and the ingest; the query tool through `open_snapshot`
- [ ] `babylonian.omens` cannot be worked out from what a take keeps (the omen rules read heliacal events, the Moon's latitude speed and the watch). It stays stored until those are kept as essence

## 2026-12-13 · the essence change, step 0a second half (records, pointer, export, query, prototype)

- [x] Da'at's session records: each finished session's check is stored in the profile (role "record", `consistency-record-<session>`), with its comparisons, divergences and ask-once record and no copy of the answers. The finish combines the records (`consistency.readings.combined`, today's `check.combine`); an explanation appends a record of its session; the follow-up prompts read the session's latest record. The runner's copy is written as history and read only for a session finished before records were kept
- [x] `consistency.readings.work_out` combines session records when the essence carries them, an old combined take first
- [x] The combined consistency take and the runner's copy no longer keep `extra.filled_responses` (TC3-12)
- [x] Chart takes record `birth_observation` (the subject.birth observation the engines ran on); `birth_subject` returns its id; `babylonian.frame.lat` and the Jyotish frame angles read the latitude through it when worked out
- [x] Snapshot schema "2" and export format "matrixconformity-export/2": answers on every take, each earlier take's `extra`, answer sets; the export's `readings` block. The ingest reads them back; a version 1 snapshot reads in as before
- [x] Query tool: `--current`, `--history`, `--population`, `--pivot` answer worked-out keys through `open_snapshot`, with `--as-of`
- [x] Prototype: `build_data.py` builds `gathered` (the gather, earlier takes, readings block); `app.js` reads it, the stored takes as fallback
- [x] Tests: Da'at's records through the app (stored, read without the runner's copy, combined across sessions, an old session from its copy); the birth pointer (unit and through the app); export format 2; answers and answer sets out and back in; records kept out of the snapshot; the query tool on an answers-only take; the prototype's data
- [x] The comparison passes (all six checks; seven allowed differences marked "0a", all in the export); every suite passes
- [ ] `runner.earlier_answers` stays: the Borderline, PAI-BOR and perspective-under-arousal answers it carries over are not in the profile until step 0b. Remove it in 0b, reading the carry-over from the profile
- [x] Decided by delegation (X18): a chart take that points to the birth observation keeps no copy of the birth input in its side block (Jyotish `lat`, `lon`, `birth_local`, `birth_utc`; Babylonian `birth`); done with group 2 (group 2 section below). Undo: "chart takes keep the birth copy"
- [ ] `ui/prototype/js/data.js` not regenerated: `build_data.py` would also bring in every change since f5665c1 (the insights' output and the samples). Run `python3 -B ui/prototype/build_data.py` when that refresh is wanted
- [ ] Session records are not in the snapshot or the export yet: group 1 (when the combined take stops being stored) puts them where the gather can read them
- [ ] A module that has answer sets and no take or key observation gets no block in the snapshot (nothing writes such sets before step 0b)
- [x] The scene answering 500 after the full battery (item above) was fixed by 83d51b6

## 2026-12-13 · the essence change, step 0b (every observation stores its answers)

- [x] PAS: its answers as answer rows on its takes (PASQ and PASQB on the PASQ take, the Wechsler scores on the Wechsler take, `pasqc` and `pasqbs` on the session's last take); supplements without a PAS take on an answer set (`pas-<session>-set`, with the poles they were worded from), beside the key observations as before
- [x] Anima / Animus: routing and self form (`anima_animus`, `type_modes`); the scorer's output carries its answers and each observer's on an answer set (`rater` observer), which the ingest links to the take
- [x] Borderline: the 40 item answers under their own items (not the definitions' `profile_key`), PAI-BOR's 24 as given
- [x] RAADS-R: the 80 answers as answer rows on new takes; old takes are read from `extra.items`
- [x] Perspective under arousal without a QCAE take: an answer set (`qcae-<session>-set`)
- [x] Answers given once ("About you" into the Anima / Animus routing; the RAADS-R cover's gender and age; merged items) stored as pointers, resolved at the opening (TC3-11)
- [x] A group carried over from an earlier session is named on the take (`carried_over`, with the observation it came from) and read from there at the opening; `unanswered` records the carry-over items a session left unanswered
- [x] The carry-over is read from the profile; the runner's copy only for a session finished before step 0b
- [x] Guards: AACS asks the reading function (5 of 6); `clear_chart` tests values or answers
- [x] Every take the pipeline stores records `readings_version`; a take that records it gets back its None readings too
- [x] PAS replay: key observations are never removed (one a take covered shows again under a later take that lacks its key); an earlier take is replayed to the end of its own session and gives its own entry
- [x] Jyotish: running periods worked out on the take's own as-of date are chosen as the engine chose them (a period ending that day still runs); other dates as before
- [x] Tests: a stripped profile (every `passage` key out of every take and key observation, RAADS-R's side-block copy out) opens to exactly the stored values, through the app, for the full battery with "About you", partial and other answers, QCAE retakes, AACS 5 of 6, the PAS sequences, Borderline carry-over and re-score, perspective under arousal from an answer set, observers, explanations, as-of dates and an export read back; carry-over from the profile and from the runner's copy; the filing; the engine's own date on every boundary
- [x] The comparison passes (all six checks; three allowed differences marked "0b", all in the export); every suite passes
- [ ] `runner.earlier_answers` stays, now with the profile read first: a store written before step 0b keeps those answers only in the runner (section 6 forbids copying them into the profile)
- [ ] RAADS-R items derived through an ask-once overlap from another exam (only with consistency decisions that make them ask-once) get no answer row: a pointer would give the other exam's answer, not the mapped RAADS-R option. They are read from `extra.items`, which stays on new takes for now
- [ ] QCAE still keeps a carried-over perspective-under-arousal group in its side block (dropping it changes the export); the opening reads the group from the observation `carried_over` names
- [ ] A carried-over group that came from a session finished before step 0b has no observation to name (`from` null); its readings are exact only while stored
- [ ] Chart takes do not record `readings_version` yet
- [ ] `babylonian.omens` still cannot be worked out (step 0a)

## 2026-12-13 · the essence change, fixes after two reviews of steps 0a and 0b

- [x] The ingest takes in the new export of a profile whose old export it already holds: an earlier take stored from its values alone is kept as stored ("unchanged"), not refused (test: `test_new_export_read_into_a_store_that_holds_the_old_export`)
- [x] An explanation no longer writes the runner's copy of the check; it goes into the profile as a session record (tests: `DaatSessionRecords`)
- [x] The comparison's format rules set aside only "matrixconformity-export/1" to "/2" and schema_version "1" to "2" (new rule kind `changed`, with a test in `tools/compare/test_jsondiff.py`)
- [x] Every 0a and 0b entry of `tools/compare/allowed.json` says it is not allowed by section 10's list; the two carry-over entries say they are a builder's departure (see the open points below)
- [x] `tools/compare/README.md`: `--after` must be a whole tree, `docs/` included (scorers read `docs/audit/decisions-council/rulings.json`)
- [x] The registry keeps no copy of a station: the `passages` rows and the axes work theirs out from `tree.json`. Moving a module changes `tree.json`; then `python -m exams build` remakes `registry/items.json` (its chart pointers name a path). Test: a module moved in a copy of the tree moves every axis; the test reads Malkhut's inlet from `ruling.malkhut_inlet`
- [x] `babylonian.omens`: its passages row says `not_made`, so group 2 does not stop storing it; the tests read the mark instead of naming the key
- [x] The PAS compensation rows name `modules/exams/defs/pasqb.json` in `made_from` (the replay files PASQB answers by its order codes and show_if)
- [x] `registry/items.json` points the RAADS-R cover's age and gender where the pipeline points (test in `EssenceIsEnough`); `server.md` says the cover's own fields stay in the side block as a copy
- [x] The Jyotish engine picks its running periods and Saturn's phase by the passage's rule, so the two cannot disagree (test: an as-of with a time of day; the 90-run old/new comparison gave no difference at midnight dates)
- [x] Borderline's readings read the scorer's settings again when the parameters or rulings file change (test: `borderline/tests/test_readings.py`)
- [x] Documents corrected: CHANGELOG (the old build is ee50738), consistency.md (where the combined take and the runner's copy are kept), profile.md (no station copy; "a hand edit is replaced at the next build"), server.md (the cover)
- [x] The comparison passes against ee50738 (all six checks, 27 tasks, 599 outputs, 0 with differences; 12 allowed entries); every suite passes, the server's included (185 tests)
- [x] Decided by delegation (X10 of `docs/OPEN-ITEMS.md`): section 10's list of allowed differences gains the export changes section 9 plans (format 2, schema_version 2, the `readings` block, answers and answer sets, earlier takes' side blocks, the birth pointer, `filled_responses` removed, `readings_version`). Undo: "export stays format 1"
- [x] Decided by delegation (X11): `carried_over` and `unanswered` stay as built; the carry-over rule runs once, at the finish. Section 5, rule 4 says so now. Undo: "run the carry-over rule at every opening"
- [x] Decided by delegation (X12): `runner.earlier_answers` and the runner's copy of the check are read only for sessions finished before steps 0a and 0b; old data stays as written (section 6). The Build plan says so now. Undo: "copy old sessions into the profile"
- [x] Decided by delegation (X13): `babylonian.omens` is held "stored" (section 1.4's test: the engine makes it from more than is stored). Group 2 marks it in the registry. Undo: "keep the omen inputs and work the omens out" (done with group 2)
- [ ] New takes keep two copies: RAADS-R's 80 answers as rows and in `extra.items`; QCAE's carried-over perspective-under-arousal rows in its side block. Group 3 left both stored: dropping them waits for the owner (see group 3's checklist)
- [x] New chart takes that have `birth_observation` keep no copy of the birth input in their side blocks (X18, decided by delegation, done with group 2); a take without the pointer keeps the copy, and the readings fall back to it
- [ ] PAS `work_out` reads the PASQB definitions at open time (named in `made_from` now). Pure would need the take to record its shown items or order codes
- [x] Decided as X25 (2026-12-20): the record rides with Q4. Borderline's readings use the rulings file as it is now, not the version a take was scored under (TC3-18). Recording the rulings' identity on the take rides with Q4 (decided as X25, 2026-12-20: not built now)
- [ ] Tree records for the later step: the gather contract has no step for opening each take; "NO EXTRA" is no longer exact (side-block answers and `extra.lat` / `extra.birth.lat` enter); no edge for Da'at's session records written to and read from the profile, nor for the carry-over read from the profile; the about_you → raadsr edge (the cover's gender now points first to the Anima / Animus take)
- [x] CHANGELOG "Versions now", row 31, still says 360 axes; the working copy has 361 (row 31 says 361 since the merge of polar-finish, with the rest of the table checked against the merged tree)

## 2026-12-13 · the Babylonian reading moves to Hod (fourth tree council)

Decided by delegation (statement 21; `docs/audit/tree-council-4/resolution.md`, "The changes to make").
Undo on the owner's word "Babylonian back to Chokhmah": reverse each item below (see CHANGELOG).

- [x] `tree.json`: T1 to T13 (station, graph node, design edge on Qof, the two birth edges off the paths, He's feed, Chet's and Qof's descent notes, assigned lists, placements, decision 4's amendment with no item 8, finding 2's evidence, input route `babylonian` [4, 20])
- [x] Registry `axes.json`: R1 (module row: Hod, "22 10") and R3 (the three station occupants). R2 and R4 had no target: no axis and no `passages` row keeps a station or passage any more (both are worked out from `tree.json`)
- [x] `registry/items.json` made again by `python3 -m exams build`: the Babylonian chart pointer's `via` now says it reaches Hod off the paths, with decision 4's proposed label (path 4, Bet, then path 20, Ayin). `modules/exams/build.py` writes that when no channel joins the two stations
- [x] `clarity.json`: C1 to C4 (`row_stand_in` gains `journal`; three basis texts)
- [x] Comments: D1 (`fidelity.py`), D2 (`gather.py`), D3 (the prototype's Hod label)
- [x] Tests and golden files: `test_descent.py` (route (22, 10) and station "hod" in 4 assertions; the class docstring; `test_relayed_with_its_route_and_extra` renamed `test_gathered_with_its_route_and_extra`, and the docstring of `test_complements_a_jyotish_reading` says both namespaces are gathered, not relayed); `gathered_routes.json` rewritten (the 48 Babylonian keys of `sample_full`, station and route); the four scenes rebuilt (`sample_full` with `--armillary`)
- [x] Documents G1 to G15; G16 and G17 left as they are
- [x] After verification: `tree.json` finding 10 ("Feeds off the paths") gains `amended_by` and `amendment` with the audit's count, 48 off-path edges, 21 tracked (C4-6); `essence.md` section 1.4 opens the birth pointer into Hod's vessel for the Babylonian reading; a dated note under item 4 of the resolution's "What a person will see differently" (131 explain entries change in each Babylonian-only scene, 114 of them stamp only); the `fidelity.py` comment rewrapped; the CHANGELOG block names the prototype's Hod label and the comment edits. These are text only and are not on the old build's commit
- [ ] The write-up check in suite lists: `python3 -m writeup.cli check` runs nothing (`modules/writeup/cli.py` has no `__main__` guard); `python3 -m writeup check` is the one that checks (72 templates, 0 problems). Older than this move
- [x] Every suite passes; the audit prints 48 off-path edges (21 in tracked documents) and `babylonian | hod | 22 10 | Qof Tav`
- [x] The four samples, before and after: only the differences the resolution lists ("What a person will see differently"); `clarity.total`, every value, every insight text and the write-up unchanged
- [x] The same move is on the old build: commit 747e637 on branch `claude/pre-reduction-build` (ee50738 is the build before the move), and the comparison now runs against 747e637. It passes: all six checks, 599 outputs, 0 with differences; `tools/compare/allowed.json` is not changed (12 entries)
- [x] Built 2026-12-20 as X24 (the M2 section below): M2 (`server/examrunner/pipeline.py` `score_borderline`) opens `["jyotish", "pas", "qcae", "raadsr", "borderline"]` (read from tree.json and the registry), without `babylonian`, which now sits at Hod below Tiferet (C4-10; `essence.md` section 2.2 and the Build plan say so)
- [ ] When owner-delegation T9 (decision 4's labels) is applied: label the two Babylonian birth edges Bet then Ayin [4, 20], like the intake's. When T24 (the `journal` row renamed `hod`) is applied: `row_stand_in` becomes `{"jyotish": ["babylonian"], "hod": ["babylonian"]}` (C4-2)

## 2026-12-13 · polar lines and explorer, finished

- [x] FACE's poles renamed (P-24); made_at of the 15 cross-sphere lines is the Yesod gather (T1), the 6 name their home module and channel (X4); lines-3
- [x] SOI-R form carried per answer and per take, read by the scorer and the page (X2, the polar side)
- [x] Star-map print records lines and views versions, refuses a previous print of the same week, and says the turn is put to the owner (P-18t)
- [x] Explorer: controls do nothing before a file is open; narrow windows (below 900 px) keep the scene; PAS poles by name
- [x] Compact bundled sample (12 people, seed 313) committed; browser tests write the full 313 into a temporary folder; no test skips for a missing sample
- [x] OPEN test vector holds the exact figures (sd 0.799, band 0.5537, confidence 0.4463); rule.json kept rule-1 (rule-2 is the owner's choice)
- [x] Scorer and page: with an as-of time, a row with no time is left out
- [x] Generator: prior diagnoses answered by about 3 in 5 who took RAADS-R, from its own stream; no other answer moved
- [x] synth and starmap -o create a missing folder; the sample's first line no longer names a JSON file beside it
- [x] polar-axes.md, polar.md, polar-spec.json and implementation_plan.md: their parts of T1, T5, T6, T7, T10, X2, X3, X4 and E, and of P-01 to P-26 where those name these files
- [x] For the owner: the sample at 12 people (1.21 MB) or 9 (0.98 MB): settled by the owner's words, 12 (P-49 of `docs/OPEN-ITEMS.md`; statement 24: "1.2 is fine. I dont care.")
- [ ] For the owner: rule-1 or rule-2 after the OPEN correction
- [ ] POOL at the Yesod gather (T1), the six lines in their home modules (X4), real people's gathered positions (T7): later
- [ ] Outside this area: docs/design/polar-scripts (fmap.py, build_spec.py), polar-key-review.md, essence.md, PRD.md, axes.md, export.py (X2)

## 2026-12-13 · the essence change, group 1

Group 1 of `docs/design/essence.md`'s build plan: Da'at and Hod (consistency, journal, chat intake), with T11 of
`docs/OPEN-ITEMS.md` (decided by delegation: the journal entries are Hod's essence). Undo for T11: "ratify TC3-5".

- [x] Proven before the scorer stopped: the 9 consistency readings a session makes are equal through the server (direct and stripped; `proof_stats`: count, unexplained, score.total, qcae, raadsr, soir, pasq, anima_animus, paibor, no difference, nothing lost); `consistency.score.jyotish` and `.aacs`, which no session makes today, and the two spans, by unit tests
- [x] The combined consistency take stores only `consistency.comparisons`, `divergences` and `asked_once` (Q4 keeps them stored); count, unexplained and the 9 scores are worked out on opening; severity and compared are not stored
- [x] `descent/passage.py`: `DROP_REMOVED` = consistency, journal, intake; `stored_part` reads the `passage` and `removed` sets from the registry and drops a reading only when the home function gives it back equal; `as_stored` gives a done group's whole numbers as the store reads them back
- [x] T11: `intake stats --journal --entries`; the journal take keeps its entries as answer rows and no count; `journal.entries_count`, `journal.words`, `journal.span_days` worked out from them (`intake/readings.py` `journal_counts`, the one implementation, used by the CLI too); 13 journal counts removed; registry held 103 / 174 / 84, 174 passages rows; `registry/items.json` entry rows (9)
- [x] The chat intake no longer stores `intake.span_days`
- [x] Golden file `gathered_routes.json` made again with `--write-golden`: no change (`sample_full` holds no removed key of group 1)
- [x] Readers: none of the group's values was computed by a reader outside its home module; the prototype already reads the gathered value; the server test of Da'at's scores reads the opened view
- [x] Comparison against 747e637 passes (all six checks, 599 outputs, 0 with differences) with 5 entries marked "group 1" in `tools/compare/allowed.json`; every suite passes
- [x] Da'at's session records do not reach the gather. The build plan says the combined take stops being stored and the gather combines the records; that would change the export's and the gather's consistency block and its earlier takes, which section 10 does not list, and Q4 keeps Da'at's comparisons stored meanwhile. For the owner: keep the combined take (as built), or put the records in the snapshot and stop storing it (an export change to allow first). Decided by delegation (X15 of `docs/OPEN-ITEMS.md`): the combined take stays stored, as built, until the owner answers Q4. Undo: "stop storing the combined take"
- [x] An earlier combined take's counts and scores are no longer in the export (only the current ones are, in the `readings` block); they are worked out again when the export is read back. This is not on section 10's list: its entry in `tools/compare/allowed.json` says so and is kept meanwhile, so the comparison shows every other difference. For the owner: allow it (section 10 names it), or the `readings` block lists earlier takes' readings too, and the entry goes. Decided by delegation (X14): allowed; section 10's list names it and its entry in `allowed.json` cites X14. Undo: "the export lists earlier takes' readings"
- [x] T11 for the chat intake: its five counts stay stored. The manifest the store reads carries counts and chunk files, not the messages; filing the messages as entries needs an export that carries them. For the owner: add such an export, or the chat counts stay the essence until then. Decided by delegation (X16): the chat counts stay its stored answers until an export exists that carries the messages
- [ ] T11 for the journal, the default path: `intake stats --journal` without `--entries` (the default) still feeds the profile, and the take then stores `journal.entries_count`, `words` and `span_days` as their only source. For the owner: whether `--entries` becomes the default for a document meant for the profile. Decided by delegation (X16): `--entries` becomes the default for a journal document meant for the profile; a later build step does it. Undo: "journal entries stay opt-in"
- [x] Journal and chat takes stored by the ingest record `readings_version` (after the verifiers)
- [x] After the verifiers: `as_stored` acts only on a take that records `readings_version`, through one shared decoding (uprofile/registry.py `number_as_read`); a reading filled into an older take comes back as before (310.0 stays a float)
- [x] After the verifiers: the comparison can see a reading function that drifts (`passage.disagreements`, the `kept` outputs; tried by changing `consistency.readings.work_out` to give one more count: the comparison failed on the `kept` outputs) and Hod's writing (scenario `journal_and_chat`, and a journal and a chat take in `old_store`; tried by giving `span_days_dates` one day more and `journal_counts` one more word: the comparison failed)
- [x] After the verifiers: allowed entries for the 13 journal counts T11 removed (gather, opened takes, export, naming T11) and for the journal's and the chat intake's readings moving to the export's `readings` block
- [x] After the verifiers: essence.md figures since T11 (2.3, 3.1, the group 1 row and key list), section 10's wording, 4.1 on a removed key read in an old take; derived-keys.md rows for `journal.first`, `last`, `span_days`
- [x] After the verifiers: the server's Battery check compares Da'at's readings with the combined consistency the finish itself made
- [x] After the verifiers: the comparison against 747e637 passes (all six checks, 28 tasks, 678 outputs, 0 with differences) with 22 entries in `tools/compare/allowed.json`, 10 of them marked "group 1"
- [x] Old journal takes now open with 3 counts (`journal.entries_count`, `words`, `span_days`, as stored) instead of 19; the other 16 are held "removed" (section 6 and T11). Nothing stored changes. For the owner to know (recorded for the owner under X16 of `docs/OPEN-ITEMS.md`)

## 2026-12-13 · the essence change, group 2

Group 2 of `docs/design/essence.md`'s build plan: the chart engines (`jyotish` at Chokhmah, `babylonian` at Hod), with
X13, X17, X18 and T16 of `docs/OPEN-ITEMS.md` (decided by delegation). Undo for X13: "keep the omen inputs and work the omens
out"; for X17: "chart readings stay in the export"; for X18: "chart takes keep the birth copy"; for T16: "mark the six worked out".

- [x] Proven before the ingest stopped storing them: the 23 readings the functions make are equal through the server (direct and stripped; `proof_stats`: each 3 direct and 7 stripped equal, none differing or lost); the descent unit tests open every engine chart (3 Jyotish charts; 3 Babylonian charts at each of the 3 input levels) and get every reading back equal; the comparison passed before the change
- [x] A new chart take records `readings_version` and stores no reading its function gives back equal (`passage.stored_part`, called by the profile store's chart ingest; `DROP_REMOVED` gains `jyotish` and `babylonian`, which have no removed key)
- [x] The ingest follows the chart take's pointer to the birth observation in the store, so the frame angles and `babylonian.frame.lat` are checked as the opening will make them
- [x] Decided by delegation (X18): a chart take that points to the birth observation keeps no copy of the birth input in its side block. Both chart ingests filter the engines' `BIRTH_INPUT` out of `extra` when the take has a pointer; one `removed` entry in `tools/compare/allowed.json` names exactly those fields (120 paths set aside), marked "group 2" and citing X18; essence.md section 10 and the group 2 as-built note say so. Takes without a pointer keep the copy and the fallback reader stays. Undo: "chart takes keep the birth copy"
- [x] X13: `babylonian.omens` held "stored", its `passages` row (the one marked `not_made`) removed; registry held 104 / 173 / 84, 173 passages rows; `derived_keys_table.json`, essence.md 1.1, 1.3, 1.4, 2.3, 4.1, 4.2 and Appendix A, derived-keys.md follow
- [x] T16: the six birth keys kept stored as Keter's givens; derived-keys.md ("Where possible is doubtful" and the six table rows) and essence.md (1.3, "Left to the owner") say so. No code change: they were already held "stored"
- [x] Readers: the sky map's rule 51 reads the Babylonian Moon's waxing from the gather; it no longer works it out itself. The familiar's `babylonian_unit` (resolver/familiar.py, map `familiar`) takes the unit's sign from the gathered `babylonian.moon_sign` or `sun_sign`; it reads the sign from the longitude only when the gather has none, and it keeps the uncertain-range handling (`lon_range`, the first sign of the range), which no reading holds. The insights' Babylonian eclipse picks already read the gathered `babylonian.eclipse.kind` and look up only that eclipse's details (type, day, time, visibility) in the stored list, which no reading holds; the insights' period windows already read the gathered running periods and take the dates from `jyotish.readings.period_lists`; the Jyotish sky's own waxing (rule 23) is not a registry key. No other reader in groups.json's list for group 2 was found computing a group 2 value itself
- [x] `python3 -m uprofile series` answers a worked-out key as `query --history` does
- [x] The Borderline feeds read the store's snapshot at a finish: `passage.as_scored` gives a done group's new take its readings for the take's own date, so the coordinate's record does not move (until M2, which group 6 did not build)
- [x] Golden file `gathered_routes.json` made again with `--write-golden`: no change (the chart engines hold no removed key); `python3 -m exams build` wrote nothing
- [x] Comparison against 747e637, with 7 entries marked "group 2" in `tools/compare/allowed.json` (29 in all) and two new scenarios, `babylonian_place` and `birth_entered_again`: PASS, 30 tasks, 723 outputs, 0 with differences. Paths set aside by the group 2 entries: the Jyotish readings move 286; the Babylonian readings move 240; an earlier chart take's pointer 6; X17 earlier Jyotish take's readings 26; X17 earlier Babylonian take's readings 38; X17 the Jyotish take's six dated readings for its own date 26; X18 the birth input 120. Every suite passes (server: 187 tests, 3 skipped)
- [x] Decided by delegation (X17): an earlier chart take's readings leave the export and move nowhere. After a birth correction the earlier Jyotish take's 7 readings (and its 6 dated ones) and each earlier Babylonian take's 9 or 10 readings are no longer among that take's values in the export's `profile` and `profile_loose`; the `readings` block lists only the current gather's readings (section 9). They are worked out again, equal, when the export is read back (scenario `birth_entered_again`, its `readback_*` outputs equal the old build's). One `removed` entry per chart module under `history/*/values`, each key named, citing X17. Undo: "chart readings stay in the export"
- [ ] `babylonian.frame.lat` is read at each opening from Keter's latitude through the take's pointer. TC4-9 (as corrected by C4-6) lists that delivery to Hod as off the paths until decision 4 is applied; decision 4 is decided by delegation (T9, "to apply": Bet 4 then Ayin 20, as for the journal). Whoever applies T9 labels it; not part of group 2
- [x] Decided by delegation (X17): the six dated Jyotish readings (`jyotish.mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase`, `dhaiya`, `pratyantardasha_window`) are worked out, equal, and new takes no longer store them; the six `kept_stored` marks are off the registry. The take's-date value leaves the export (comparison, `e2e`: "Jupiter" on 2026-12-01 was among the take's values, "Saturn" on 2026-12-13 is in the readings block): one `removed` entry, citing X17. `passage.as_scored` gives the Borderline scorer the take's-date values at a finish (descent test `test_the_feeds_see_the_running_periods_as_scored`), a server test fails if that call is removed. Today the Jyotish feeds are recorded only and their values are not stored, so the Borderline record cannot move either way; the call matters once a later group's feed modules lose their stored readings. A test proves a take stored without them opens to the values the old build stored, on its own date and at later dates, and that an export read back gives them equal. `EssenceIsEnough`'s floor is 90 (was above 100; the count is now 99, six fewer than with the dated readings stored). Undo: "chart readings stay in the export"

## 2026-12-19 · the essence change, group 3

Group 3 of `docs/design/essence.md`'s build plan: the questionnaires (`qcae` at Chesed, `raadsr` at Gevurah, `soir` at
Netzach, `aacs` at Yesod), with T8 (the SOI-R norm position, decided by delegation) and the new X19 of `docs/OPEN-ITEMS.md` (decided by delegation
on 2026-12-19). Undo for T8: "store it at the take"; for X19: "readings stay in the export".

- [x] Proven before the scorer stopped storing them: all 32 readings (25 the plan counted, and the seven SOI-R norm keys of T8) come back equal through the server, direct and stripped (`proof_stats`: each 2 to 3 direct and 5 to 13 stripped equal, none differing or lost); `soir.norm.refused` is not met by any server session and is proven by the descent unit tests (a birth date after the take). The comparison passed before the change (30 tasks, 723 outputs, 0 differences)
- [x] A new QCAE, RAADS-R, SOI-R or AACS take records `readings_version` and stores no reading its function gives back equal (`Pipeline.essence_only`, which calls `passage.stored_part` after `_finish`); `DROP_REMOVED` gains the four modules. A QCAE, RAADS-R and AACS take stores no value, and neither does a SOI-R take. `qcae.total`, `soir.norm.z.global` and `soir.norm.mean.global` (held "removed") are dropped from every take when it is opened
- [x] T8: the SOI-R take records `about_you_from` (the observation each of `subject.birth.date`, `subject.gender_identity` and `subject.sex_at_birth` was given in, by `about_you_pointer`); `descent.passage.take_answers` follows the pointers and `work_out` in modules/soir/readings.py makes `soir.norm.sex`, `group`, `age_outside_table`, `refused`, `z.behavior`, `z.attitude`, `z.desire` and `mean.*`. The seven keys are held "passage" (registry 97 / 180 / 84; 180 `passages` rows; `derived_keys_table.json` follows). A take stored before keeps its norm keys; one whose pointers cannot be followed keeps them stored. `registry/items.json` gains the pointer row (`python3 -m exams build`, then `--check`)
- [x] The two second copies the groundwork left for this group (RAADS-R's `extra.items` and QCAE's carried `extra.ptarousal_responses`) stay stored: no resolution allows dropping them (X18 covers the chart takes' birth input only), so the drop that was built was taken out again after verification. Settled on 2026-12-20: statement 28 answers it, and X21 (decided by delegation) builds the drop (section "2026-12-20 · second copies removed, part one" below).
- [x] The Borderline scorer at a finish is given the QCAE and RAADS-R readings as their scorers made them (`passage.as_scored`, called by the pipeline); the server test `test_the_borderline_scorer_is_given_the_feed_readings_as_scored` fails when that call is removed (checked: with the call replaced by the raw snapshot the test fails, and passes again with it)
- [x] Readers: none of those listed in groups.json computed a group 3 value itself. The insights engine's SOI-R norm functions (`_soir_norm`) read the gathered `soir.norm.*` keys, `resolver/form.py`'s cut-point test compares a gathered score with the table's cut, the maps and `motion.py` read `ctx.gv`, `query.py` already opens each take. A test shows a take that stores pointers and no norm gives the same SOI-R insight. `borderline/feeds.py` `computed()` was not reduced: it is the fallback for an old take read raw at a finish (until group 6's M2 hands Tiferet an opened document)
- [x] Golden file `gathered_routes.json` made again with `--write-golden`: only `qcae.total` left (its route and its value)
- [x] Comparison against 747e637, with 12 entries marked "group 3" in `tools/compare/allowed.json` (41 in all): PASS, 30 tasks, 723 outputs, 0 with differences. Paths set aside: removed keys leave the gather 72, the opened takes 75, the export's profile 68; QCAE readings move 250, RAADS-R 132, SOI-R 238, AACS 22; X19 earlier QCAE take 116, RAADS-R 36, SOI-R 28, AACS 8; `about_you_from` 18
- [x] X19 (recorded 2026-12-19 in `docs/OPEN-ITEMS.md` after X18 and in `resolutions.json`) is decided by delegation (2026-12-19; reported to the owner that day, who replied "continue with orchestration"): a take's worked-out readings may leave the export's stored values where they belonged to an earlier take, for groups 4 to 6 as for 3. 140 points, 113 resolved (15 by the owner's words, 98 by delegation). Group 3's four export entries cite X14, X17 and X19. Undo: "readings stay in the export".
- [x] After the two verifiers' review (2026-12-20): the scorer is handed the stored PAS block with only the two Wechsler readings added from the replay, and a replay that cannot run leaves the stored block (test: an old take, a PASQB-only session, then supplement sessions); the Borderline scorer is tested as given PAS's Wechsler readings; `_append_keys` lost an argument it never used; the `_lift` text and the PAS side-copy mechanism are explained. X22 (i) decided it (2026-12-20, by delegation, applied with group 5; undo word 'keep the key readings stored'): `removed` in section 10 covers a removed key's provenance, key metadata and superseded values.
- [x] Tests: see CHANGELOG "2026-12-19 · the essence change, group 3" for the ones changed to the new truth and the new ones. `EssenceIsEnough` counts 74 readings still stored (PAS 18, Anima / Animus 32, Borderline 24); its floor is 73
- [ ] Still waiting for the owner, not touched: Q4 (the values made where spheres meet: the Borderline coordinate and its feed switches, Da'at's comparisons and disagreement records, `symbol.active`, `insights.active`), Q5 (no check or refusal of section 4.4); Q6 is settled by statement 28 (2026-12-20; see X21). Not mine: pooling at the Yesod gather and the one-sphere polar lines (groups 7 and 8)

## 2026-12-20 · the essence change, group 4

Group 4 of `docs/design/essence.md`'s build plan: Anima / Animus (`anima_animus` at Yesod), with X19 of `docs/OPEN-ITEMS.md`
(decided by delegation on 2026-12-19) and T30 (documents only). Undo for the group: take `anima_animus` out of `DROP_REMOVED` and remove the "group 4" entries of `tools/compare/allowed.json`; for X19: "readings stay in the export".

- [x] Records corrected first: X19 is decided by delegation, not proposed (`docs/OPEN-ITEMS.md`, `resolutions.json` X19's own lines, `essence.md` section 10, `docs/modules/profile.md`, CHANGELOG, task.md, `allowed.json`'s header and group 3 texts). Q6 gains a dated line for the two second copies inside takes.
- [x] Proven before the scorer stopped storing them: all 34 readings come back equal (`proof_stats`: 34 keys equal in the stripped sequences, 31 also in the direct check; none differ or are lost; `figure.step.3`, `polarity.observer` and `polarity.gap` are not exercised by the battery's direct check and rest on the stripped sequences, the observer-rating sequence and the descent unit tests).
- [x] A new Anima / Animus take stores its answers (pointers for the two "About you" answers), the four routing answers nothing works out, its provenance and `readings_version`, and none of the 34 readings or the 13 removed keys. `DROP_REMOVED` gains `anima_animus` (no change to the pipeline: `essence_only` is generic).
- [x] Golden file `gathered_routes.json` made again with `--write-golden`: only the two `input.*` keys left (route and value). `python3 -m exams build` wrote nothing; `--check` clean.
- [x] Reader moved: `visualizer/resolver/motion.py` reads the gathered polarity gap only (the fallback `abs(self - observer)` is gone). No other reader worked out a group 4 value.
- [x] Comparison against 747e637, with 5 entries marked "group 4" in `tools/compare/allowed.json` (46 in all): PASS, 30 tasks, 723 outputs, 0 with differences. Paths set aside: removed keys leave the gather 317, the opened takes 341, the export's profile 336; readings move 614; X19 earlier takes' readings 192.
- [x] The Borderline scorer is given nothing of Anima / Animus in the code (not in `BORDERLINE_SOURCES`; feeds removed by statements 16 and 17). The brief said it feeds the scorer; the code was taken as the fact. A server test shows the Borderline result is the same with the readings given back. It cannot fail if `as_scored` is removed, because the scorer reads none of these values; it fails if the scorer ever starts to.
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, group 4". `EssenceIsEnough` counts 42 readings still stored (PAS 18, Borderline 24); its floor is 41.
- [x] T30 applied (documents only; the ruling's `status` field in `decisions-council/rulings.json` is left "proposed" because the scorer copies it into each take's `extra.config`, so a new field carries the note). Resolutions that name this group and were not applied: T9 (labels in `tree.json` for five modules' input routes, `audit.py`, a decisions document; it is a tree record change, not group 4's storage change, and the earlier groups left it), T28, T31, T33 (project-wide markings in about 15 documents; no output effect; one separate records step), X4 (the one-sphere polar lines belong to groups 7 and 8), O34 and O42 (documents about the exam list and the AACS, not Anima / Animus).
- [ ] Still waiting for the owner, not touched: Q4 (the values made where spheres meet), Q5 (no check or refusal of section 4.4), Q9 (the observer form: nothing built; the observer keys no take can hold yet stay as the registry has them).
- [x] Review fixes, 2026-12-20: `resolver/fidelity.py` `a_self_observer` now reads the gathered `anima_animus.polarity.gap` (gap / span, absolute) and no longer takes self minus observer again (new resolver test); `ui/prototype/js/app.js` `polarityWords` takes the direction from the sign of the gap; `anima-animus-scorer.md` wording of old takes corrected ("only the 13 removed keys leave it; nothing stored is rewritten"); O41's two Anima / Animus defaults (tie order, confidence) marked taken in `anima-animus-scorer.md` (the rest of O41 is other groups' documents and stays "to apply").
- [x] Statement 28 (docs/VISION.md, "Deduplicate - ssot") answers Q6; its removal was its own step: built on 2026-12-20, part one (section "2026-12-20 · second copies removed, part one" below).
- [x] Group 5 (PAS) built on 2026-12-20: see the section "2026-12-20 · the essence change, group 5" below.

## 2026-12-20 · the essence change, group 5

Group 5 of the build plan (PAS: `pas` at Binah), with X19 and X21 of `docs/OPEN-ITEMS.md` (both decided by delegation). Undo for the group: take `pas` out of `DROP_REMOVED`, hand `score_pas` the stored block again (`self._block(subject, "pas")`), and remove the "group 5" entries of `tools/compare/allowed.json`; for X21 on PAS: "keep the second copies".

- [x] Proof first: all 21 PAS readings equal (server battery direct check, the stripped sequences, the comparison); the removed keys have no reader.
- [x] A new PAS take stores no removed key (take or key observation) and no `pas.digit_symbol` or `pas.normal_level`; `DROP_REMOVED` gains `pas`.
- [x] Answered by group 5b: `EssenceIsEnough` counts 0 (below). What the 19 kept readings leave behind for `EssenceIsEnough` (`server/tests/test_passage.py`): it counted 40 readings still stored (PAS 16, Borderline 24; floor 39). The reading of X22 (ii) is the line below.
- [x] The scorer's profile block is made again from the stored takes (`Pipeline._pas_prior`), and a session is stored with less only when the replay gives what the scorer made (`passage.session_exact`, `pipeline.not_exact` in the log otherwise).
- [x] A PAS take's side block repeats no symbol the take holds (X21): `SIDE_BLOCK_COPIES`, `passage.drop_side_copies`. Left, with reasons: `supplement.pasqbs.state.*.compensation`, `supplement.pasqbs.primitive_poles`, `pending_symbols`, counts, `proposed`, `key`.
- [x] Reader: the motion map's own regression figure (its stand-in; see Q27) is kept (taking it out changes the scene's `explain` list for a PASQ-only profile). A test pins what it reads. No other reader computed a group 5 value.
- [x] Comparison against 747e637, 7 entries marked "group 5" in `tools/compare/allowed.json` (56 in all): PASS, 30 tasks, 723 outputs, 0 with differences.
- [x] Registry counts unchanged (93 stored, 184 passage, 84 removed); the 19 kept PAS rows carry `kept_stored` with the reason, so the registry names what a new take keeps (no list in code); golden file unchanged; `exams build --check` stale: [].
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, group 5".
- [x] X22 (decided 2026-12-20, by delegation): (i) a removed key leaves with its records (applied, confirms the group 5 entries); (ii) the 19 readings leave the store in a follow-up step, group 5b, built with what group 6 learns about key observations, which may set aside the export's key metadata and superseded values and the gather's provenance record by named entries citing X22, with every value on screen and every reading in the readings block equal. Part (ii) applied 2026-12-20: see "2026-12-20 · the essence change, group 5b" below. Undo word: 'keep the key readings stored'.
- [ ] Q27 for you: the motion map's own regression figure when PAS gives none (a profile with PASQ only, no Contact reading): mean over the dimensions of primitive strength times the larger of compensation and modification. PAS's own regression is a different formula. (a) keep it as the map's variable (built); (b) remove it (the scene's explain list for PASQ-only profiles changes); (c) make it a named PAS reading in the registry. Recommendation (a), with the name in documents changed from 'PAS regression' to say it is the map's stand-in. What holds meanwhile: (a).
- [ ] Not done, for a later step: `supplement.pasqbs.state.*.compensation` and `supplement.pasqbs.primitive_poles` stay in the side block (the first is the reading the state was read against, which can come from an earlier take).

## 2026-12-20 · group 5 joined with the readings table

Two lines of work that started from ae96a5e became one tree: storage group 5 (PAS, d3a97a9, committed locally) and the readings table (X20, e5ceb1c, the pushed development branch), merged with `git merge --no-commit --no-ff e5ceb1c`, left uncommitted for the orchestrator. Records decided by the orchestrator under the owner's delegation (statement 21): X22 (part (i) applied, part (ii) to apply) and the new question Q27 (X23 in the machine copy). Undo for the merge: the two lines stay recoverable at d3a97a9 and e5ceb1c; X22: "keep the key readings stored".

- [x] Merge: conflicts in `server/tests/test_exam_flow.py` (`test_pasqb_scoring_ignores_hidden_twin`: the scorer's own call is the only one counted, by a spy set inside `score_pas`; the session check's replay and the readings refresh both run outside it, so the refresh is no longer mocked and the test still fails if the hidden twin were scored) and `task.md` (both sections kept). Auto-merged: `server/examrunner/pipeline.py` (group 5's `_pas_prior`, session check and `essence_only` branch beside `ProfileStore.refresh_readings`), CHANGELOG.md, docs/OPEN-ITEMS.md, resolutions.json, docs/modules/profile.md and server.md.
- [x] After the verifiers' review: `Branching.test_pasqb_scoring_ignores_hidden_twin_that_comes_later` added (the old hidden-twin test passed even with both guards removed, because the shown twin overwrote the hidden one in the scorer's answers; the new one fails with both removed); X22 wording in this file and in `profile.md` 3.10 corrected; suites rerun (server 239 on SQLite and PostgreSQL, comparison PASS).
- [x] The readings table after group 5, on SQLite and PostgreSQL: `v_now` equals the opened view for people with every kind of PAS take (`server/tests/test_readings_table.py` `PasKinds`: PASQ, PASQB, Wechsler, supplements only, an old take then new sessions, a session the replay does not reproduce, and one person with all of them). The 16 removed PAS keys are absent, `pas.digit_symbol` and `pas.normal_level` appear as worked out, and each of the 19 kept readings appears once with the value the opened view shows. A `kept_stored` reading is labelled `worked out` in the view's `held` column (section 3.10).
- [x] An existing store: built as before group 5 it is marked stale by the registry change, and `rebuild-readings --stale` brings it in line (the test, and the 313-person copy: 2,336 removed PAS cells gone, 7.2 s).
- [x] Counts moved: on the 313-person population `v_now` holds 63,013 cells (34,337 worked out, 28,676 stored; was 65,349 with 31,012 stored), `w_stored` 28,676 (was 31,012); section 3.10's checked paragraph and Question 13 (PAS primitive level) rerun on SQLite and PostgreSQL, same four rows.
- [x] Registry text: the 19 `kept_stored` reasons and the `about` text cite X22 instead of the owner's decision to come (the registry sync digest changes with it, so every store is marked for `rebuild-readings --stale`; no output changes).
- [x] Records: X22 and Q27 (X23 in the machine copy) added; header counts from the file: 144 points, 117 resolved (16 by your words, 101 by delegation), 27 asked (23 questions with Q27), fourteen X points (X10 to X23); `resolutions.json` edited as text, loads, 144 objects. `docs/design/essence.md` section 10 cites X22 (i) and (ii) in place of "open for the owner". The motion map's figure is called the map's stand-in in documents; its code is untouched.
- [x] Comparison against 747e637: PASS, 30 tasks, 723 outputs, 0 with differences; no entry added to `tools/compare/allowed.json` (56 in all).
- [x] Tests: see CHANGELOG "2026-12-20 · group 5 joined with the readings table".
- [x] X22 (ii), group 5b: applied after group 6 (below). Waiting for the owner: Q27 (and the earlier open questions).

## 2026-12-20 · the essence change, group 6

Group 6 of the build plan (Borderline: `borderline` at Tiferet), with X19 and X22 of `docs/OPEN-ITEMS.md` (both decided by delegation). Undo for the group: take `borderline` out of `DROP_REMOVED`, make the Borderline step of `Pipeline._run` store `_finish(mod, ...)` without `essence_only`, and remove the "group 6" entries of `tools/compare/allowed.json`.

- [x] Proof first: the 44 readings a Borderline take can make are equal (server battery direct check, the new battery with the PAI-BOR, the stripped sequences, the descent unit tests, the comparison). 11 of the 55 have no producer and are never exercised: `borderline.ampd.negative_affectivity`, `ampd.antagonism`, `cptsd.affect_dysregulation`, `cptsd.negative_self_concept`, `cptsd.disturbed_relationships` and the six `states.*`.
- [x] A new Borderline take stores its answers, bookkeeping, `readings_version`, the coordinate and the nine feed switches, and no removed key and none of the 44 readings; `DROP_REMOVED` gains `borderline` (12 modules). The coordinate and the switches stay stored (Q4). Nothing is marked `kept_stored`.
- [x] Counts against the plan (31 removed, 55 worked out): 31 left the store; 44 of the 55 left it; 11 have no producer; 0 stay stored for a reason except a take whose carried-over answers cannot be followed (it keeps the readings made from them).
- [x] Readers: none to move (every reader of the 55 keys reads the gathered value). `feeds.computed()` was kept for a fixed feed and for a take that lacks a home key (the recipe said fixed only; the code needed the rest); M2 and the narrowing came after (below). The scorer's feeds came from `passage.as_scored`, as before M2.
- [x] Golden file made again (`--write-golden`): 14 entries gone, all removed Borderline keys.
- [x] Registry: no count moved (93 stored, 184 passage, 84 removed); `exams build --check` stale: [].
- [x] Comparison against 747e637: 48 entries marked "group 6" in `tools/compare/allowed.json` (104 in all; the 44 move entries each name one key): PASS, 30 tasks, 723 outputs, 0 with differences. No entry for key metadata, superseded values or provenance: a Borderline take has none (X22 (i)); X22 (ii) is not exercised by Borderline.
- [x] The readings table: `uprofile/readings.py` unchanged; `BorderlineKinds` (SQLite and PostgreSQL) and the 313-person copy show `v_now` equal to the opened view, no removed Borderline key shown, each reading once; a store built before group 6 is brought in line by `rebuild-readings --stale` (313 due, 59,803 rows, none due after). `docs/modules/profile.md` 3.10 has the counts.
- [x] Borderline's feeds equal for a PAS take stored before and after group 5 (a server test; it fails if `passage.as_scored` is removed).
- [x] `EssenceIsEnough` (`server/tests/test_passage.py`) counted 16 readings still stored, all PAS (it was 40; floor 15). Group 5b took it to 0.
- [x] Records: `docs/design/essence.md` ("Group 6, as built", section 10), `docs/modules/borderline.md`, `borderline-scorer.md`, `profile.md`; `docs/OPEN-ITEMS.md` (X19 applied for groups 3 to 6; X22's note) and `docs/audit/owner-delegation/resolutions.json` (X19's status and `to_apply`, X22's notes; 144 objects, it loads).
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, group 6".
- [x] Decided by delegation on 2026-12-20, after group 6 (the three points group 6 put "for the owner, via the orchestrator"): M2 is built (X24; see "2026-12-20 · the essence change, M2" below); the coordinate's record of the feed takes' ids and the reading versions, and the rulings file's identity (TC3-18), is not built now and rides with Q4 (X25). Until Q4 is answered nothing is recorded and every output is identical; a change to the rulings file changes what a new take opens to.
- [x] Group 5b (X22 (ii), PAS's 19 readings) was built after this group: see "2026-12-20 · the essence change, group 5b" below. Still not built, as instructed: the checks and refusals of section 4.4 (Q5), anything about how the other values made where spheres meet are stored (Q4), pooling (group 7 and 8), the motion map's stand-in (Q27).

## 2026-12-26 · the explorer reads real people's 21 polar positions from their gather (T7, the rest of T5, X2, X30)

T7, the explorer and print of T5, X2 and X30 of `docs/OPEN-ITEMS.md` (X30 decided by delegation on 2026-12-26; undo word 'place on what arrived alone'). Nothing a take stores moves.

- [x] X30: `shown` in a pooled position counts every item the person can be shown on the line (`pool.py`, `home.pooled`, the gather passes the withheld shares); proof on a copy of the 313-person store with every gate open: the whole pooled record equals `score.py`'s in all 4,371 lines, 0 differences.
- [x] The old counts in `w_pooled` are brought in line: the stale test rests on the registry digest, so the text of the 15 pooled axes and of the 40 shares in `axes.json` was corrected; 313 of 313 subjects due and rebuilt on the copy; no migration.
- [x] T7: each take of a real person in the explorer's file carries `gathered` (21 positions from the person's own descent, Da'at's gates); the page shows the gathered position of the take in force at the date (slider, trails, person panel, CSV); `score.py` and the page's scorer stay for generated people and the check at load.
- [x] T5: the person panel words the mark "built without X"; the print carries `built_without` on each star.
- [x] X2: a SOI-R take's form (9-point or 5-point) is read from the profile's take and set on its answers (`table.py`); `uprofile/export.py` needed no change.
- [x] Stale wording: `build_data.py` note, `lines.json` (the note only), `test_data.py`, `panels.js`.
- [x] Comparison: `allowed.json` unchanged (142 entries); PASS, 0 differences.
- [x] Records: essence.md, polar-axes.md, polar.md, profile.md, OPEN-ITEMS.md and resolutions.json (X30 added; T1, T5, T7, X2 applied; 151 objects), CHANGELOG.
- [ ] Not done: `docs/design/polar-spec.json` (`table_contract` and the `starmap` shape do not list `gathered` or `built_without`); the sphere point, ghosts and PAS view of a real person still follow the page's own score, not a closed gate; the person-from-profile-store path of `table.from_runner_db` is slow on a large store (the existing `_profile_about` query took 3.4 s a person on the 313 copy).

## 2026-12-26 · the essence change, group 8

The pooling (T1 and T5 of `docs/OPEN-ITEMS.md`, decided by delegation; X26 to X29 decided by delegation on 2026-12-21): the 15 positions that draw on several spheres are pooled at the Yesod gather and stored by no take. Undo: T1 word 'no pooling', T5 word 'no mark' or 'wait until every sphere is open', X27 word 'no share without a take'; the CHANGELOG block lists what comes out.

- [x] Proof first, on a copy of the 313-person store and in tests: every pooled position and number answered equals `score.py` on the same answers; the whole record where every asking sphere has a share; the gather equals the opened view with every gate open; the figures are in the CHANGELOG block.
- [x] New takes store nothing new and nothing less: a pooled key is never stored. `DROP_REMOVED` unchanged (12 modules); the 15 pooled keys reach no scorer, Da'at's `has_data`, scene, insight or write-up.
- [x] POOL: `modules/descent/pool.py` (`pool`, `of_modules`), called by `yesod_gather` after the gates; the key is a key of the namespace `polar` at Yesod, route Tav alone, read from tree.json and the registry.
- [x] Registry: held `pooled` (15 axes, 422 in all), the `pooled` list, `registry.pooled()`, the module `polar`; tree.json (`namespace_stations.polar`, `pooled_namespaces`, the POOL step in `gather_contract`); `audit.py` knows a pooled namespace.
- [x] T5: placed if the shares that arrived meet the rule; `missing_sphere` names the sphere that asks and sent no share. The explorer and the print do not carry it (T7).
- [x] X27 built: PAS supplements given alone count in a PAS share; the 12 `kept_stored` key observations and every other output are unchanged.
- [x] The readings table: migration 4 (`w_pooled`, a `pooled` branch of `v_now`), `rows_for` returns the pooled rows, `query.opened` gives `pooled`; `PolarKinds` and the uprofile tests hold `v_now` equal to the opened view (SQLite and PostgreSQL); `rebuild-readings --stale` brings an earlier store in line.
- [x] Comparison against 747e637: one entry marked "group 8" (142 in all), 15 keys named, none "ignore".
- [x] After the two checks: migration 4 makes the readings tables itself for a PostgreSQL store whose readings were dropped (tested on PostgreSQL); `query.opened` pools only without a module filter; the 15 axes' text no longer names stations; `pool.rows` is cached with `lru_cache`.
- [x] (done in step T7, 2026-12-26) Left for the keeper of modules/polar and T7: the wording "not built yet" in modules/polar/build_data.py (55-60), data/lines.json and tests/test_data.py (77), and the label in tools/explorer/js/panels.js (605).
- [x] (decided by delegation 2026-12-26 as X30, built in step T7) Owner's point: whether a sphere that was simply not taken counts in `shown`: it does; the mark stays.
- [x] Records: `docs/design/essence.md` ("Group 8, as built", counts, section 10), `docs/modules/profile.md` (3.10, question 16), `docs/audit/council/resolution.md` (POOL), polar-axes.md, polar-spec.json, docs/modules/polar.md; OPEN-ITEMS.md and resolutions.json (T1 and T5 applied, X26 to X29 recorded; 150 objects); CHANGELOG.
- [x] Review of step T7: closed-gate test in polar `test_table.py`, browser check `soir_form`, `printMark` replaced by a `built_without` assertion, `NONE` has `shown`, `_profile_snapshot` reuses `passage._uregistry`, polar-spec.json and T5 notes corrected.
- [ ] Left from the review, not changed (new points or costs): the print's direction, colour and confidence from the gather; one rule for the print's take in force between `--runner-db` and a table file; `table.from_runner_db` speed on a large store; the pooled rows' declared `version` "1".
- [ ] Not built, as instructed (the explorer reading real people's 21 positions and the mark, T7 and X2, were built in step T7): the whole review; the motion map's stand-in (Q27); the checks of section 4.4 (Q5); anything about how the other values made where spheres meet are stored (Q4).

## 2026-12-20 · the essence change, group 7

The polar lines (X4 and T1 of `docs/OPEN-ITEMS.md`, both decided by delegation): the 6 one-sphere lines and the 40 shares, worked out by each home module. POOL is group 8. Undo: see the CHANGELOG block; T1 word 'no shares' or 'no pooling', X4 word 'name another place'.

- [x] Proof first: 1,496 one-sphere lines equal `score.py` on the same answers for the 313 people of a copy of the population store; 4,271 pooled lines (shares added) equal in position and number answered, and in every field where every sphere that asks has a share (2,664); `Battery` runs and `PolarKinds` the same through the app; `test_home.py` on 60 generated people. Counts in the CHANGELOG block.
- [x] New takes store nothing new and nothing less: the scorers never made the polar keys. `DROP_REMOVED` unchanged (12 modules).
- [x] `modules/polar/home.py` (the library the home modules call), `score.item_entries` (the one place an answer is read into an item score); `score.py` and `table.py` give what they gave (polar suite: the 81 tests unchanged, plus 11 in `test_home.py`).
- [x] Home modules: `qcae`, `raadsr`, `soir`, `borderline`, `anima_animus` and `pas` readings.py work the polar readings out; `anima_animus` also reads the latest AACS take's answers (`SIBLING_ANSWERS`), because 5 of MF's 11 questions are AACS answers.
- [x] Registry: 46 axes and 46 passages rows (407 axes; held 93 stored, 230 passage, 84 removed), each row with `polar: {line, as}`; the sync digest changed, so every store is due for `rebuild-readings --stale`; `exams build --check` clean.
- [x] Reader moved: Da'at's `has_data` leaves the polar keys out (a partly answered questionnaire has polar readings and no other, and would have opened its gate). No other reader asks whether a sphere has values.
- [x] Comparison against 747e637: 12 entries marked "group 7" (141 in all), every key named, none "ignore": PASS, 31 tasks, 734 outputs, 0 with differences. No scene, insight or write-up output moves.
- [x] The readings table: `PolarKinds` (SQLite and PostgreSQL), the 313-person copy (SQLite and PostgreSQL), `rebuild-readings --stale` brings an earlier store in line; docs/modules/profile.md 3.10 and question 11 (answered for the six lines, with the SQL).
- [x] Cost: in the CHANGELOG block.
- [x] Records: `docs/design/essence.md` ("Group 7, as built"), polar-axes.md (g), polar-spec.json, docs/modules/polar.md, profile.md, pas.md, qcae.md, raads-r.md, soi-r.md, anima-animus.md, aacs.md, borderline.md; OPEN-ITEMS.md and resolutions.json (X4 applied; T1 'shares built (group 7); POOL to apply (group 8)'; 146 objects).
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, group 7".
- [ ] For group 8 (the pooling): see "for_next" in the CHANGELOG block: the share's shape, the names, where each is worked out, what the sum must reproduce, and the closed-gate case (a missing share leaves `shown` smaller).
- [ ] Not built, as instructed: POOL and the pooled namespace `polar` at Yesod (group 8), the explorer reading real people from their gather (T7), the motion map's stand-in (Q27), the checks of section 4.4 (Q5), anything about how the other values made where spheres meet are stored (Q4).

## 2026-12-20 · the essence change, group 5b

PAS's 19 kept readings leave the take (X22 (ii), decided by delegation; X19 for an earlier take's values). Undo: see the CHANGELOG block; X22 word 'keep the key readings stored'.

- [x] Proof first: all 21 PAS readings equal (server battery direct check, the stripped sequences, the scorer-prior test, the descent unit tests, the comparison); the proof counts per key are in the CHANGELOG block.
- [x] A new PAS take stores its answers, bookkeeping and `readings_version`, and none of its 21 readings and none of the key observations a take would have given; the 19 kept marks are off the 7 rows no session stores and stay on 12 rows (reasons rewritten). `DROP_REMOVED` unchanged (12 modules).
- [x] What stays stored: a session that gives the supplements and no PAS take stores 12 of the 19 as key observations (the block's anchor and its observation); without them the PAS block, the scene, the insights, the write-up and the coordinate change. Reported key by key in the CHANGELOG block and OPEN-ITEMS X22.
- [x] `Pipeline._pas_prior` gives the scorer what it was given before for old takes, group 5 takes and new takes (a server test compares it with the fold of the entries made, and fails with the earlier version).
- [x] Readers moved: the exam runner's pole (`App._exam_profile_values`), the scorer's prior, and the gather's covering of an older key observation by a later take (`passage.dated_readings`).
- [x] Comparison: 25 entries marked "group 5b" (129 in all), each key named: PASS, 30 tasks, 723 outputs, 0 with differences.
- [x] The readings table: `PasKinds` (SQLite and PostgreSQL) and a copy of the 313 people show `v_now` equal to the opened view; a store built as group 5 stored it is brought in line by `rebuild-readings --stale` (313 due, none due after, counts unchanged).
- [x] `EssenceIsEnough` counts 0 readings still stored (it was 16, floor 15); its assertion is the exact 0.
- [x] Records: `docs/design/essence.md` (1.1, 4.2, section 10, "Group 5, as built" note, "Group 5b, as built"), `docs/modules/pas.md`, `pas-scorer.md`, `profile.md` (the PAS paragraph of 3.10, the counts), `docs/OPEN-ITEMS.md` (X22 applied, what stayed), `docs/audit/owner-delegation/resolutions.json` (X22).
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, group 5b".
- [x] Review of group 5b (2026-12-20): the two whole-object `removed` entries are exact (`whole` in jsondiff.py); scenario `pas_pasq_shares` shows the primitive's '+' threshold and pole cut (31 tasks, 734 outputs, 0 differences); the 12 `kept_stored` readings could not be narrowed to a profile with no take (tried; four server tests failed), so they stay; stale words and docstrings corrected. See CHANGELOG "2026-12-20 · the essence change, group 5b".
- [ ] For the next group builders: group 7 (one-sphere polar lines) and group 8 (pooling at the Yesod gather) are not built. A PAS reading is read from the gather or the opened view, never from a take's stored values; a session that gives the supplements alone still stores 12 PAS key observations (`kept_stored`).

## 2026-12-20 · the essence change, M2

Tiferet's intake at a finish (essence.md section 2.2), X24 (decided by delegation, undo 'leave Tiferet's intake as it is') and X25 (the coordinate's record of what it read rides with Q4; undo 'record what the coordinate read now').

- [x] X24: the Borderline scorer at a finish is handed `passage.open_snapshot` at the finish date for `passage.reaching("borderline")` (jyotish, pas, qcae, raadsr and borderline, read from tree.json and the registry; no list in code). SOI-R, Anima / Animus and Da'at are not in it.
- [x] Comparison: no allowed entry was needed. The C25 difference (the `jyotish.dasha` feed record) cannot show because the take stores only the nine feed switches. PASS, 0 differences.
- [x] `feeds.computed()` narrowed to a signal with a feed that is not on: kept (the comparison and every suite stay as they were). Four Borderline scorer tests hand the scorer the opened sample instead of the raw one: `test_coordinate_renormalises_when_ampd_drops_out`, `test_council_features_component_needs_paibor`, `test_switching_a_feed_changes_the_coordinate`, `test_council_ruling_used`.
- [x] X25: nothing is recorded; the one sentence is in Q4's text (OPEN-ITEMS.md and resolutions.json T4). `essence.md` "Group 6, as built", CHANGELOG and task.md say M2, the coordinate's record and the rulings file's identity are decided as X24 and X25.
- [x] Header counts of OPEN-ITEMS.md: 146 points, 119 resolved (16 by the owner's words, 103 by delegation), 27 asked in 23 questions plus Q24 to Q26; resolutions.json loads with 146 objects.
- [x] Tests: see CHANGELOG "2026-12-20 · the essence change, M2".
- [ ] Not built, as instructed: the checks and refusals of section 4.4 (Q5), anything about how the other values made where spheres meet are stored (Q4, which now also decides whether the coordinate's record is added), pooling (groups 7 and 8), the motion map's stand-in (Q27).

## 2026-12-13 · the hosting step (Vercel, a container host, Supabase; `docs/DEPLOY.md`)

The proof of concept made ready for the owner to put on the web themselves. Nothing was deployed and no
account was used.

- [x] PostgreSQL 16.15 run locally (`tools/local_pg.sh`, with TLS); `EndToEndPostgres.test_flow` and the profile store's PostgreSQL tests pass for the first time
- [x] Every server and profile test run with its stores on PostgreSQL (`UPROFILE_TEST_PG_ALL=1`), and on SQLite (server suite: 204 tests, OK, 3 skipped on PostgreSQL (the SQLite backup test and 2 that need a built Astrolog), 10 skipped on SQLite (8 PostgreSQL-only, the same 2); profile suite: 93 tests, OK, 3 skipped on PostgreSQL (the SQLite file itself), 2 on SQLite (PostgreSQL-only))
- [x] Faults found on PostgreSQL and fixed: a dropped connection failed every later request until a restart (the adapter reconnects outside a transaction); repeated statements were prepared on the server, which the transaction pooler does not support (`prepare_threshold=None`); every profile-store open re-wrote the key registry, 418 statements (skipped when unchanged, 6); tests written for SQLite only (IntegrityError, `EXPLAIN`, `json_remove`, `sqlite3` reopen, URLs with `?sslmode`)
- [x] `sslmode=require` tried against a local server that admits the user only over TLS; the session pooler, transaction pooler and direct URL forms parsed by libpq (no Supabase pooler connected to)
- [x] The server behind a host: `PORT` (with `MC_PORT` first and 8750 by default; `run.sh` pins 8750), `MC_PUBLIC_URL`, no cookies (bearer token), `MC_TRUST_PROXY`, `/healthz`, `no-store` on the two redirects; `tests/test_hosting.py`
- [x] Vercel side: `vercel.json`, `tools/build_site.sh` (GitHub Pages uses it too), the `/api` route to `MC_API_ORIGIN`; the routes pass `@vercel/routing-utils` 6.6.2's schema and normalisation
- [x] Local stand-in for Vercel (`tools/vercel_standin.py`) and the headless browser run through it (`tests/test_vercel_layout.py`): guest sign-in, birth data, one SOI-R exam, insights, write-up and download, soul (WebGL, six shaders), export; no score on screen; on SQLite and on PostgreSQL
- [x] `server/Dockerfile` builds the Jyotish and Babylonian drivers and Astrolog, installs psycopg, serves on `PORT`; built here with Docker 29.9.3 (`GEONAMES=0`), run with `PORT=9000` on PostgreSQL over TLS: healthy, the browser run passed against it with real charts, and it reconnected after its database connection was ended
- [x] `docs/DEPLOY.md`: 12 steps, a settings table, the owner's choices, the container-host comparison, what was and was not checked
- [x] Records: CHANGELOG.md, docs/modules/server.md (§2, §8, §11, §12), docs/modules/profile.md, docs/PRD.md (PRD-TEST-5, PRD-HOST-1, PRD-HOST-2), docs/design/open-points.md, docs/LIVE.md §7, implementation_plan.md phase 3, TODO.md §6; CI steps in ci.yml (YAML parses; not run on GitHub)
- [x] Findings of the two reviews of this step fixed (second round): `DB.q` (runner store) now rolls back when a statement fails, so one failed read no longer leaves the PostgreSQL connection aborted until a restart (a fault from before this step); `registry.sync`'s skip no longer skips the pivot-view check, and `SYNC_VERSION` forces a sync after a change to the sync code; `docs/DEPLOY.md` steps 3, 4 and 6 and the notes on pausing, memory, guests and the Data API corrected (step 4 and step 6 were checked by running them)
- [ ] Deploying: the owner's, from `docs/DEPLOY.md` (host, region, guest sign-in in public and the Supabase plan are the owner's choices)
- [x] The profile store opened a new database connection for each use (`server/examrunner/pipeline.py`, `ProfileStore.open`: birth data 3, a finish 9, the export 4), each paying the handshake across the network. Closed on 2026-12-20: see the section "the hosting step joins the development branch" below (a finish is 11 uses now)
- [ ] Not checked: Vercel's rewrite in reality (query string, `Host`, `X-Forwarded-For`, time and body limits, whether `x-vercel-enable-rewrite-caching` works in `routes`); the image with GeoNames built in; container start time on a host; Supabase's pause and the health checks; prices of Fly.io, Render, Railway and Vercel's container runtime; the new CI steps on GitHub
- [ ] The finish guard and the owner rate limit live in the server's memory, so the host must run exactly one instance; moving them into the database is the step before running more than one (or Vercel's container runtime)

## 2026-12-20 · the hosting step joins the development branch

- [x] `hosting-step` (f1100f0) merged into the development branch with `git merge --no-ff --no-commit`; four conflicts (CHANGELOG.md, task.md, profile tests `helpers.py` and `test_store.py`) resolved keeping both sides; left uncommitted for the orchestrator
- [x] Registry sync hash: shown that a store synced at the old axes.json (1a444c1) is synced again at the current one (hash differs; rows equal a fresh store), on SQLite and on PostgreSQL; the only differences are the `held` field of 8 axes, `passages` and the `about` text, which the sync does not write; new test `test_a_store_synced_at_an_older_registry_is_synced_again_at_a_changed_one`
- [x] Review fixes: DEPLOY.md and server.md say 418 statements again; DEPLOY.md 'Not checked' says the image was not built from the merged code; server.md section 12 says the PostgreSQL registry sync is checked at server start only; CHANGELOG 'Versions now' row 31 counts corrected (97 / 180 / 84) and row 51 added for the sync hash; docs/PRD.md edit inherited from the hosting branch is named in the CHANGELOG block (owner-side question open: keep or revert)
- [x] Code of groups 2 to 4 that catches a database exception: none added (read the diff); hosting tests that count statements: none needed a new count
- [x] Comparison against 747e637: PASS, 30 tasks, 723 outputs, 0 with differences, after the merge and again after the connection change; allowed.json unchanged
- [x] Every suite of the list on SQLite passes (server 214 tests, 13 skipped); on a local PostgreSQL 16.15: server suite with every test on PostgreSQL 214 tests OK (3 skipped), profile suite 96 OK (3 skipped), `test_hosting`, `test_pg_hosting`, `test_vercel_layout` OK
- [x] docs/DEPLOY.md read against the merged code: the region row, the measurement paragraph and the suite counts corrected; docs/modules/server.md section 12 the same
- [x] One profile-store connection per process on PostgreSQL (`ProfileStore.open`): a finish 347 ms before, 96 to 120 ms after, 11 new connections per finish before and none after; SQLite unchanged; three PostgreSQL tests and one SQLite test added
- [ ] Not done: a Docker image was not built; nothing was deployed; the PostgreSQL tests ran against a local server only

## 2026-12-20 · the readings table brought up to the development branch

The readings table (X20, built on fc438b1, committed as 352d864) brought together with the development branch (ae96a5e, "second copies removed, part one", X21), and four open points of X20 settled by delegation (statement 28, "Deduplicate - ssot"). `git merge --no-commit --no-ff ae96a5e`, left uncommitted for the orchestrator. Undo for the step: the CHANGELOG block of the same name says what to put back; for the table, "drop the readings table".

- [x] Merge: two conflicts (CHANGELOG.md, task.md), each kept from both sides; `pipeline.py` (`Pipeline._drop_copies` and `ProfileStore.refresh_readings`), `app.py` (a new finish leaves `exam_session.consistency` NULL; the refresh runs in the `finally`), docs/modules/profile.md and docs/modules/server.md merged by git with nothing lost
- [x] New registry (93 stored, 184 passage, 84 removed): the four Anima / Animus routing answers are worked-out readings in `v_now`, equal to the opened view (new test, and 1,076 cells on the 313-person population); the table's counts, tests and section 3.10 follow; the old-store fixtures are as written and still read as before (`old_store_expected.json` unchanged, nothing regenerated)
- [x] (a) `v_now` restates no rule: the rebuild records the opened view's own choice of stored cells in `w_stored` and `v_now` joins on it; `module.drops_removed` and the EXISTS rule are gone (migration 3 edited in place); every row of `v_now` is as fresh as its subject's last refresh, the value table and `v_current` stay live (section 3.10 says so)
- [x] (b) Bundles leave out `axis.held`, `item.module`, `module.leaves_by` and name schema 2: a bundle written by this tree imports under fc438b1's code (scratch copy from `git archive`; its re-export has the 14 data tables byte-identical) and under this tree
- [x] (c) No timer: the Jyotish running periods are as of each subject's last build (kept as the document says). (d) The refresh stays inside the request
- [x] Fixtures: both old-store files are in rollback-journal mode (no -shm or -wal after reading them); every row of every table hashes the same before and after; the generator leaves them so
- [x] Records: X20 marked applied 2026-12-20 in `docs/OPEN-ITEMS.md` and `resolutions.json` (142 objects), undo word kept, the four choices added; the lines that said the table is built elsewhere are corrected
- [x] Checks: the CHANGELOG block of the same name lists every suite and its count; all passed on SQLite and (uprofile and server) on a local PostgreSQL 16; the comparison against 747e637 is PASS (30 tasks, 723 outputs, 0 with differences); the one-off equality of `v_now` with the opened view over the 313 people (65,349 cells) is clean on SQLite and PostgreSQL
- [x] Review fixes: `rows_for` raises for a stored cell the opened view shows but the store lacks (new test, fails without it; the subject is marked stale); 3.10 says `v_now` keeps the earlier classification after a registry change until `rebuild-readings --stale`; timing table columns corrected; X20 (d) cost worded as measured; 'below' lines corrected; group 5 counts line
- [ ] Not done: the finish-with-and-without timing of the refresh was not re-established (see section 3.10); a hosted Supabase database, real people and 10,000-person scale are not checked; storage group 5 (PAS) is next and is not anticipated here

## 2026-12-20 · the readings table for queries across profiles

X20 of `docs/OPEN-ITEMS.md` (decided by delegation, 2026-12-20, under statement 28): a table of worked-out readings, so plain SQL (psql, the Supabase table editor) can answer questions across many profiles. It is a stored derivative kept only as a rebuildable copy, never a source. Undo word: "drop the readings table" (`python3 -m uprofile --db DB drop-readings`).

- [x] Migration 3 (`0003_readings.sql`): `w_value`, `w_take`, `w_stored`, `w_meta`, `tree_path`, `module_route`; columns `module.leaves_by`, `axis.held`, `item.module`; views `v_reading` and `v_now`. Old stores migrate and read as before (tests on a store from before this step and one from the old build 747e637).
- [x] Filled through the same code as the query command's opened view (`query.opened`, `descent.passage.open_snapshot`); no reading formula written in Python or SQL a second time. The tree and the registry columns are synced from `tree.json` and the registry at every open; none is typed into code.
- [x] Review fixes: `w_meta.versions` carries the registry sync digest (a registry or passage change marks everyone for `--stale`); `import-bundle` warns instead of raising when a rebuild fails; the refresh runs after a finish or birth save even when a later part fails; the route's last step is read from `tree.json`; document questions 5 and 7 lose their LIMITs, question 6 gains the drift query; PostgreSQL finish cost restated.
- [x] Kept fresh: one subject refreshed after a finish, a birth save, an About-you save, an explanation and a CLI ingest; a failing refresh never fails the request and marks the subject stale (tested, including a stale mark that fails too). `rebuild-readings [--subject] [--as-of] [--stale]` and `drop-readings`. The date-dependent readings (Jyotish running periods) are as of `w_meta.as_of`; nothing runs a rebuild on a timer.
- [x] Bundles: the w_ tables, the tree tables and the columns the sync fills at import are left out of `export-bundle`; `import-bundle` makes them again and runs ANALYZE on PostgreSQL.
- [x] The app never reads it: a statement trace through a whole session and the outputs, and a scan of the server and module code, find no select from a w_ table or the two views.
- [x] Equality (SQLite and PostgreSQL): `v_now` equals the opened view and the query command for every subject and every key over 36 subjects built from scorer takes (uprofile) and 34 people driven through the app (server); and, as a one-off, over the 313-person population: no difference (65,349 cells).
- [x] Rebuild twice and drop then rebuild give identical rows; a finish refreshes that subject and no other.
- [x] docs/modules/profile.md section 3.10, with the fifteen questions as SQL (12 answerable, each run on SQLite and PostgreSQL with its time and rows; three not answerable and why).
- [x] Comparison against 747e637: PASS, 30 tasks, 723 outputs, 0 with differences; `allowed.json` unchanged.
- [x] Suites, as the step stood on fc438b1 (the merged tree's are in the section above): every suite of the list ran on SQLite after the last edit and passed (27 commands, 0 non-zero: the four builds, 17 module suites, insights check, writeup check, abjad, uprofile 120 tests with 2 skipped, structure tests, audit, tools/compare tests, headless check with its PNGs put back; server 227 tests, 13 skipped); on a local PostgreSQL 16 with `UPROFILE_TEST_PG_ALL=1` the uprofile suite (120 tests, 4 skipped) and the server suite (227, 4 skipped) pass; the comparison against 747e637 is PASS (30 tasks, 723 outputs, 0 with differences). That PostgreSQL was stopped and its process is gone. One existing test changed (server `test_exam_flow` `test_pasqb_scoring_ignores_hidden_twin`: the finish's refresh also calls the PAS scorer through the reading function, so the refresh is patched out of that count).
- [ ] Not in this step: a record of which insight rules fired; the dasha time windows of new takes; polar positions as readings; CSV files; a timer that rebuilds the table daily; a command on the server for the rebuild; the other storage groups (5 and 6) and the removals of statement 28 (each adds its own moved readings, which the table follows without change).

## 2026-12-20 · second copies removed, part one

Statement 28 ("Deduplicate - ssot", `docs/VISION.md`), decided by delegation as X21 of `docs/OPEN-ITEMS.md` (X20, the rebuildable readings table, is recorded with it; it is built, and brought up to this step above). New writes only; every stored row is kept and read as before; nothing stored is deleted. Undo for the step: "keep the second copies" (the CHANGELOG block "2026-12-20 · second copies removed, part one" says what to put back).

- [x] Records first: Q6 moved to "Already settled by your own words" quoting statement 28 (the dated lines under it are gone); X20 and X21 added in the format of X14 to X19; header counts 142 points, 116 resolved (16 by your words, 100 by delegation), twelve X points (X10 to X21); `resolutions.json` edited as text, 142 objects (T15e now class A; X20 and X21 inserted after X19)
- [x] The runner's copy of Da'at's comparisons: a new finish leaves `exam_session.consistency` empty (the column and the fallback read stay; a finish whose session record the profile could not keep still writes it); tests: new finish empty, old row still read, copy kept when the record failed
- [x] RAADS-R `extra.items` and `extra.derived`, QCAE `extra.ptarousal_responses` (carried): left out of a new take when the opening gets the same answers without them (`SECOND_COPIES` and `same_answers` in the readings files, `Pipeline._drop_copies`); the copy stays where that cannot be shown; an old take reads its side block as before (tests)
- [x] The four Anima / Animus routing answers: one home, the answer rows; held "passage" (not "removed": the clarity map, the forms and the symbol dimensions read them); `work_out` makes them from the rows; registry 93 / 184 / 84, 184 `passages` rows; `essence.md`, `derived-keys.md`, the registry test and its fixture, CHANGELOG follow
- [x] Every other side-block field examined (`essence.md`, "Second copies, part one"): all stay, each with its reason (no reading function makes `missing_items`, `missing`, `norm_source`; configuration is a separate question; Da'at's `skipped` and `sources` are Q4's; PAS and Borderline are groups 5 and 6)
- [x] Comparison against 747e637, 3 entries marked "dedupe 1" in `tools/compare/allowed.json` (49 in all): PASS, 30 tasks, 723 outputs, 0 with differences
- [x] Suites: see the CHANGELOG block for the tests changed and added
- [ ] Part two, a later step: the polar table and explorer read the profile's answers; the runner's 12 copied birth columns; each question's text kept once instead of in every session; the export's runner answers (`exam_sessions`) and its second profile block (`profile_loose`)
- [x] Not included: what Da'at keeps in the profile stays stored, and Q4 is still the owner's; the runner's answer rows after a finish stay kept and unread (X21 decided this; deleting them cannot be undone)

## 2026-12-26 · efficiency, step 1: one profile read for each answer, settings files read once, one query for the polar table

Statement 30 (`docs/VISION.md`): the time is the same work done again, not the mathematics. No output, stored value, key, format or migration moves.

- [x] One profile read for each answer: `Runner._profile_once` (one call that writes answers only, one thread, one account; dropped at its end), used in `Runner.answer` and the export's loop; `App._exam_profile_values` takes one snapshot; the frozen question list is parsed once (`Runner._seq`, read-only uses only, read through); `Runner.answer` hands the saved answers to the next question (per answer: answers read 2 to 1, snapshots 4 to 1)
- [x] Settings files read once by the file's stamp: the registry file, the profile schema, the PASQ key files, the schema's allowed symbols, the insights rule and lexicon files, the write-up templates; the sync digest (with `SYNC_VERSION` in the key), the view SQL and the Axis objects remembered for the same inputs; a changed registry file is picked up (`test_registry.SettingsFileRead`)
- [x] `ProfileStore.snapshot` asks a SQLite file for the person before it opens the store
- [x] Polar table: one query for everyone's `subject.*` rows; the view lines' items and pulls made once; the 313-person table is byte-equal old to new (72 MB)
- [x] `descent/passage.py` `_clone` in place of `copy.deepcopy`: the five readings tables equal row by row on the 313-person copy; no shared container in 26,044 copies
- [x] Two clock gaps in tests (`test_wechsler_keeps_its_modification`, `test_a_later_session_is_combined_from_the_records`), 12 runs each, 12 passes
- [x] Comparison against 747e637: PASS, 31 tasks, 734 outputs, 0 with differences; `allowed.json` unchanged (142)
- [x] Whole battery's finish result and the full export byte-equal with a fixed clock, 54a484a against this tree
- [x] Suites: see the CHANGELOG block (the times before and after are there)
- [x] Docs: `docs/modules/profile.md` section 3.11 Speed, `docs/modules/server.md`, `docs/modules/polar.md`
- [ ] Not built: a kept SQLite connection; anything remembered about a person's profile from one request to the next; the decoding of stored answers; a second step changes how the checks are run
