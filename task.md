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
