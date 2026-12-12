# Data-chain review: one source per fact, one direction of flow

Read-only review of the working tree on 2026-12-12, while another agent was editing it. Every file
below was re-read before citing; line numbers are those of the tree at that time. CONFIRMED means
reproduced (scratch script, no file changed) or unambiguous from the code; PLAUSIBLE means the code
path is real but the trigger was not reproduced.

Chain reviewed: `ui/prototype/js/live.js`, `live.html` → `server/examrunner/app.py` (account, birth,
demographics, finish) → `runner.py` (answers, path, `by_exam`, `consistency_responses`,
`earlier_answers`) → `modules/exams` (build, sequence, defs) and `modules/consistency` (registry,
check) → scorers → `pipeline.py` → `modules/profile/uprofile` (store, export, axes.json) →
`modules/descent` (relay, gather, as-of) → `modules/insights` → `modules/writeup` →
`modules/visualizer/resolver` (fidelity, maps) → scene.

## Findings, most severe first

### 1. A Borderline auto re-score wipes every item-derived Borderline value (high, CONFIRMED)

**Defect.** With `borderline_auto` on (the default, `config.py:75`), any session that scores a module
re-scores Borderline (`pipeline.py:332`). `score_borderline` (`pipeline.py:232-241`) passes the
`dcs` / `icd11bp` / `bollas` answers of *this* session only. It falls back to earlier answers for
PAI-BOR, and nothing else falls back. `borderline.scorer.score` then computes the DSM, ICD-11 and Bollas parts from an empty item set
and stores the result as the new current take.

**Scenario (reproduced end to end through the HTTP app):** session 1 `borderline_pas` gives
`borderline.dsm.1 = 0.125`, `borderline.coordinate = 0.4722`. Session 2 is QCAE only. After it,
`borderline.dsm.1 = None`, `borderline.coordinate = 0.5139`: the coordinate is now built from the
feeds alone. The values `dsm.*`, `dsm.count`, `icd11.pattern.*` and `bollas.*` are all gone from the current take.

**Smallest fix.** Treat the item blocks the same way as PAI-BOR. Use
`runner.earlier_answers(aid, sid, "borderline_pas", "")` filtered to `BORDERLINE_BLOCKS` when the
session has none (app.py:489-490 already does this for `ptarousal.` and `paibor`). Alternatively,
have the re-score read the item-derived parts from the current Borderline take's `extra` and
recompute only the feed-dependent parts. Both keep one source, the answers, and stop a later stage
overwriting an earlier one with less data.

### 2. Consistency is stored per session but read as the subject's current state; a late explanation re-instates an old session (high, CONFIRMED)

**Defect.** Every finished session with any registry item appends a full `consistency` take
(`pipeline.py:287-293`). The export takes the latest take by `observed_at` (`export.py:137`). Da'at
reads `consistency.score.<exam>` and `consistency.divergences` from that one take only
(`fidelity.py:220-282`). So consistency holds one session, the last one, and not the subject. In
addition, `POST /explanations` on an *older* session re-appends that whole session's check with
`observed_at = now` (`pipeline.py:369-376`, `app.py:504-513`). That makes the old session's
consistency current again and hides the newer one. Overlaps whose members were answered in
different sessions are never compared, because `check.run` sees one session's responses.

**Scenario (reproduced):** session A = RAADS-R + Anima/Animus → `consistency.score.{anima_animus,
raadsr,total}`. Session B = QCAE → only `consistency.score.{qcae,total}` remain. The
`a_divergence` K term for RAADS-R and Anima/Animus disappears from fidelity, and their clarity
shifts. Explaining a divergence of A afterwards brings A's scores back and hides B's.

**Smallest fix.** Make each session's check write key observations (`append_keys`) for the
`consistency.score.<exam>` it computed and for its divergences, instead of a whole new take, so
each exam's score is superseded only by a later check of that exam. Store an explanation as a key
observation of `consistency.divergences`, or as an observation that is not a take, never as a
re-dated copy of the session's take.

### 3. Jyotish running periods are frozen at the date birth data was entered (high, CONFIRMED)

**Defect.** `_jyotish` runs the engine with `--asof at[:10]`, the day of entry (`pipeline.py:435`),
and stores `jyotish.mahadasha`, `antardasha`, `pratyantardasha`, `sade_sati_phase` and `dhaiya` as
values. The only re-dating step, `asof.jyotish_at`, runs only when the gather's as-of differs from
the snapshot's (`gather.py:239`). The server always exports the snapshot and gathers at the same
date (`app.py` `_snapshot` → `outputs.gathered`), so the re-dating never runs. Insights has a second, separate
re-dating, `Snapshot.window()` (`insights/profile.py:119-167`), which reads the period lists. A rule
can therefore print a window from the lists next to a lord from the stale value. The
`antardashas_in_current_md` list only covers the mahadasha that was current on the day of entry.

**Scenario (reproduced with `descend`):** a stored mahadasha of Venus whose list says Sun from
2025-06-01. With the snapshot and the gather both dated 2026-12-12, the gather returns `Venus`. With
the snapshot dated 2025-01-01 and the gather 2026-12-12, it returns `Sun`. In the server, every rule and map that reads
`jyotish.mahadasha` (cross.json 11 uses, jyotish.json 33, skybox, metals, motion, forms) shows the
period from the day of entry, indefinitely.

**Smallest fix.** In `as_of_view`, apply a station's reader whenever its take's own reference date
(the engine's `as_of`, carried in the observation) differs from the gather date, not only when the
snapshot's date does. Then have `insights.profile.window()` read the gathered value instead of
re-deriving it, so the re-dating lives in one place.

### 4. `earlier_answers` feeds scorers from unfinished and abandoned sessions, and a single newer answer hides a complete older set (medium, CONFIRMED)

**Defect.** `runner.earlier_answers` (`runner.py:525-536`) reads the raw `answer` table. It filters
neither by session status nor by visibility. It then keeps only the rows of the session with the most recent answer.

**Scenario:** PAI-BOR is completed in finished session A. Session B includes `paibor`; one item is
answered and the session is abandoned (still `open`). Session C (QCAE) finishes and triggers the
Borderline auto re-score. `earlier` now holds session B's single PAI-BOR item, so
`borderline.paibor.total` (all 24 items needed) and the subscales become null, and the features
are built from one item. The same applies to `ptarousal.` answers feeding QCAE.

**Smallest fix.** Restrict the query to `s.status = 'scored'` and to answers that are visible in
their session, and take the latest *complete* set. Better still, let the scorer read the module's
own last take instead of re-reading answers from other sessions.

### 5. One exception in the consistency check aborts every scorer and leaves the session stuck in `finishing` (medium, PLAUSIBLE)

**Defect.** In `Pipeline._run`, only the store append is guarded. `ccheck.run` itself
(`pipeline.py:287`) is not, while each scorer job is (`pipeline.py:308-327`). Any exception there,
for example a scale that cannot normalise an answer, or a registry id in a frozen session sequence
that the current registry lacks (see 9), propagates out of `pipeline.run`. The finish returns 500.
The session stays `finishing`, and every retry repeats the failure. The QCAE, SOI-R, PASQ and
RAADS-R inputs come only from the check's `filled_responses`, so they are lost. Anima/Animus, AACS,
PAS-basic, Wechsler and Borderline, which read raw `ans`, are never reached either.

**Smallest fix.** Wrap the check like a scorer: on failure, record `errors["consistency"]` and build
`filled` from the raw responses (`consistency_responses`), so the scorers still run and the session
reaches `scored`.

### 6. The SOI-R norm position is computed twice, from different inputs (medium, CONFIRMED)

**Defect.** `soir.observe.build` stores `extra.norm`, computed from the profile values at the time
of the take (`observe.py:92-102`, fed by `pipeline.score_soir`'s `_values`). The insights engine
ignores it and recomputes the row and the age from the gathered values at read time
(`engine.py:225-258`). Its age arithmetic is a copy of `norms.age_at`. Nothing in insights,
write-up or the resolver reads `extra.norm`; only the export and the tests do.

**Scenario:** SOI-R is taken before "About you" is answered, so `extra.norm.row.sex = pooled`. Later
the subject saves `gender_identity = man`. The insight now says "people of your sex and age group"
(male row), while the stored observation and the export say pooled. An edit to the birth date
changes the insight's age group but not the stored one.

**Smallest fix.** Pick one: either insights reads `extra.norm` through the gather (the norm becomes
a take-time fact, like the scores), or `observe` stops computing it and norms are a read-time
derivation only. In either case, call `norms.age_at` instead of re-implementing it.

### 7. Sex at birth and gender identity live in three places, with write-back from a session into Keter (medium, CONFIRMED)

**Defect.** The same two facts are stored as:

- columns on `account`, which `_me()` and the UI's "home" routing read (`app.py:147-153`,
  `live.js:78`);
- `subject.*` key observations, which the runner's path and fills, SOI-R norms and insights read;
- `anima_animus.input.*`, which the Anima/Animus scorer writes from `by_exam`'s profile fill
  (`runner.py:502-523`). SOI-R's `LEGACY_KEYS` fallback and the clarity coverage parts read this copy.

`_demographics_from_session` (`app.py:414-433`) copies a session answer up into the account and
`subject.*`, and copies the account down into the profile ("repair"). It has no profile → account
direction, so after a failed account update `_me().demographics` stays false while the runner
treats the field as given. A later PUT `/api/me/demographics` does not update
`anima_animus.input.*` or the anima/animus routing computed from it. Those keep the old answer
until the next anima take.

**Scenario:** an anima session answered `woman` is in progress. "About you" is then saved as
`man`, so the account is no longer null and nothing is written back. The anima take routes from
`woman`, while `subject.gender_identity = man`. SOI-R norms read `man`; anima figure selection read
`woman`.

**Smallest fix.** Keep `subject.*` as the only store. Derive `_me()`'s fields from the profile, and
drop the account columns or treat them as a cache written only from `subject.*`. Have the
Anima/Animus take keep references to the `subject.*` key observations it used (their
`observation_id`) instead of copying the values into `anima_animus.input.*`.

### 8. Birth data lives in the `birth` table and in `subject.birth.*`, written non-atomically; an early failure leaves the old Babylonian reading in place (medium, CONFIRMED path / PLAUSIBLE trigger)

**Defect.** `put_birth` upserts the `birth` table first (`app.py:342`), then calls
`pipeline.birth`, whose first step appends the `subject.birth.*` take (`pipeline.py:407`). If that
append raises (store locked, ingest refusal), `res` has only `chart` and `chart_level`, so
`ran = {"chart", "chart_level"}` (`app.py:355`). Jyotish is cleared, but Babylonian is not
(`app.py:359-361`). The chart sphere reads the `birth` table (`app.py` `_sphere`). SOI-R norms, the
RAADS-R age derivation (`PROFILE_RESPONSES`), insights and the resolver read `subject.birth.*`.

**Scenario:** the date is changed from 1990-01-01 to 1991-05-05 and the subject append fails. The
armillary is drawn for 1991; the Babylonian reading, SOI-R age and RAADS-R age still use 1990.

**Smallest fix.** Write `subject.birth.*` first and the table second (or make the table a cache
rebuilt from the profile). On a failed subject append, clear both chart modules, not only Jyotish.

### 9. Session sequences are frozen at creation, but scoring reads the live exam definitions (medium-low, PLAUSIBLE)

**Defect.** `exam_session.sequence` stores each item's wording, options, `registry` mapping,
`fills` and `profile_fill` as they were at creation (`runner.py` `create`, `sequence.py:36-43`).
Several later steps read the current files instead:

- `present()` reloads `load(q["exam"])` for block titles and `prefill` (`runner.py:318-319`);
- `score_pas` reads item order and `show_if` from the current `pasqb` def (`pipeline.py:169`);
- `score_anima_animus` reads the routing block from the current `anima_animus` def (`pipeline.py:213`);
- the consistency check uses the current registry.

**Scenario:** a definition rebuild that renumbers `pasqb` items or moves an item between anima
blocks maps an in-flight session's answers to the wrong PAS item numbers, or to the wrong scorer
section, without an error. A rename raises `KeyError` (`str(order[i])`) or, in the check, finding 5.

**Smallest fix.** Have the scorers' adapters take order, block and routing membership from the
frozen `sequence` rows, which already carry `block`, `item` and `show_if` (add `order`), so a
session is scored by the definition it was asked with.

### 10. Two fidelity formulas, and insights / write-up gather without Da'at or the letters (medium-low, CONFIRMED)

**Defect.** Da'at computes F_m = C·(0.30R + 0.30K + 0.40Q) in `resolver/fidelity.py`, but only
inside `resolve()`. Insights computes its own "fidelity" per key as
`confidence × items_answered/items_total × retake factor` (`engine.py:979-986`). The server's
insights and write-up call `descend(snapshot)` with `daat=None` and `bind=None`
(`outputs.py:17-19` → `writeup/source.py:10-13`). They therefore get no `clarity.*`, no
`symbol.active`, and every gate open, while the scene gets all three. The two outputs that the
architecture says read through "Malkhut's only inlet" receive different gathers.

**Scenario:** a module with high retakes but a large unexplained divergence ranks high in insights
(rank = strength × insights-fidelity) while it is dimmed in the scene. The ranking and the image
disagree about the same vessel.

**Smallest fix.** Run Da'at (and the binder) once in a function that both `outputs.gathered` and
`resolve` call. Pass its `clarity.*` into `descend`, and have `key_fidelity` read
`clarity.<module>` from the gather.

### 11. The list of answers given once is kept twice (low-medium, CONFIRMED)

**Defect.** `exams/build.py:147-164` (`PROFILE_FILL`) says which items leave the path and which
profile key answers them. `runner.py:25-27` (`PROFILE_RESPONSES`) separately lists which profile
keys are injected into the consistency responses so that the ask-once overlaps can derive the
hidden items. They agree today. If an `answer: false` fill is added to `PROFILE_FILL` without a
matching row in `PROFILE_RESPONSES`, the item disappears from the path and is never derived: a
silent drop.

**Smallest fix.** Generate the injection list from the `profile_fill` entries already present in the
session `sequence` (key, plus the registry id of the item that supplies it), and delete
`PROFILE_RESPONSES`.

### 12. Scale ranges, cut points, item counts and age arithmetic are repeated in scorers, insights and the clarity map (low, CONFIRMED)

**Defect.** The RAADS-R cut points are in `raadsr/key.py` `CUT`, `insights/rules/thresholds.json`
and `maps/clarity.json` `cut_points`. QCAE and RAADS-R ranges are in the scorers,
`insights/engine.py` `RANGES` and `clarity.json` `key_ranges`. The SOI-R item counts are in
`soir/scoring.py` `FACETS`, `engine.py` `SOIR_ITEMS` and `resolver/norm.py` (9 / 3 hard-coded).
`form.py` hard-codes `/ 42.0` and `> 16`. Age in whole years is computed in `consistency/check.py`
`age_on`, `soir/norms.py` `age_at` and `engine.py` `_soir_norm_age`. All of them agree today.

**Scenario:** a ruled change to one cut point or form shifts the scorer's `at_or_above_cut` but not
the insight's threshold or the image's normalisation.

**Smallest fix.** Have the scorer write its range and cut points into the observation (SOI-R
already writes `extra.ranges`, and the measure fields travel through the gather). Have insights and
the resolver read them from `measure`, and import one `age_on`.

### 13. AACS and the `subject.*` inputs are missing from the structure maps and from Da'at (low, CONFIRMED)

**Defect.** `tree.json` puts `aacs` at Yesod only in `ruling.namespace_stations`. Its `graph.nodes`
and `graph.edges` have no `aacs` node and no edge into the profile, and no server, relay or gather
node. `docs/system-map.html` and `docs/ARCHITECTURE.md` do not mention AACS or `subject.*`
demographics. `fidelity.py:14` `MODULES` omits `aacs`, so AACS gets no coverage, consistency,
fidelity or gate. `aacs.continuum` is produced, but besides one insight rule nothing reads it: no
map and no Borderline feed. `maps/forms.json` rule 212 still describes `anima_animus.polarity.self`
as "AACS self rating rescaled", although that key now comes from the TMF items. The code
(`form.py:413-418`) reads it correctly, feminine high → -1, the anima pole.

**Smallest fix.** Add `aacs` (and a `subject` / "About you" input) to `tree.json` `graph`, to
`system-map.html` and to the ARCHITECTURE status table. Add `aacs` to `fidelity.MODULES` and to the
`clarity.json` importance and reliability tables. Correct the forms.json text.

### 14. PASQ-supplement poles are read from the live profile twice, at display and at scoring (low, PLAUSIBLE)

**Defect.** The `pasqbs` wording is filled from `pas.<dim>.primitive` when the item is shown
(`runner.present` `fills`). At finish, `score_pas` reads the poles again from the profile's current
PAS block (`pipeline.py:197-200`). The pole the subject actually saw is not stored with the answer.

**Scenario:** the subject answers `pasqbs` items worded for primitive E. Before this session
finishes, another session's PASQ take changes the primitive to I. The answers are scored as if
worded for I.

**Smallest fix.** Store the resolved `{natural, acquired}` pole with the answer, for example in the
answer row or in `via`, and have `score_pas` read it from there.

## Already-known fixes as seen in the tree

1. *Profile demographics in every session.* `consistency_responses` now injects only for the exams
   that read them, marks the records `profile: true` (`runner.py:539-571`), and `check.run`
   excludes them from `present` and from `items_answered`. Looks right.
2. *`from_exam_form` on `aacs`.* Skipped through `OTHER_MODULES`. Right.
3. *Skipped demographic row.* `by_exam` now treats a skipped row as unanswered and fills from the
   profile. Right.
4. *AACS with fewer than 5 answers.* `score_aacs` now returns None, which prevents the overwrite,
   but the module then appears in neither `scored_modules` nor `not_scored` (`pipeline.py:308-327`).
   The answers are dropped without a trace in the finish response.
5. *"unknown" treated as filled.* `runner.given()` and the write-back's "unknown" handling are
   consistent with each other. See finding 7 for the remaining duplication.
6. *Non-atomic demographics write.* The profile is now written first. There is still no
   profile → account repair, so `_me().demographics` can stay false and the UI re-routes to
   "About you" while the runner treats the field as given (finding 7).
7. *SOI-R norm age.* `nearest_group` handles an age outside the table, and a negative age now
   raises `NormError`, which `observe` turns into no norm and insights into `Undefined`. Right.
   `put_birth` still accepts a birth date in the future, which is how a negative age can arise.

## One source per fact

| Fact | Should live in (one place) | Currently also in |
| --- | --- | --- |
| Sex at birth, gender identity | `subject.*` key observations (profile) | `account` columns (`app.py` `_store_demographics`, `_me`); `anima_animus.input.*` (scorer copy); session answers (`anima_animus` routing items) |
| Birth date, time, place, zone, UTC | `subject.birth.*` (profile) | `birth` table (`app.py:342`, read by `_sphere`, `get_birth`, `_me`); engine `--asof`-stamped copies in the Jyotish / Babylonian takes |
| Age in whole years | one `age_on(birth, ref)` | `consistency/check.py` `age_on`, `soir/norms.py` `age_at`, `insights/engine.py` `_soir_norm_age` |
| SOI-R norm row and z | the SOI-R take (`extra.norm`) or a read-time function, not both | `soir/observe.py:92-102` and `insights/engine.py:225-281` |
| Running dasha / Sade Sati for a date | one as-of reader (`descent/asof.py`) | stored values frozen at birth entry; `insights/profile.py` `window()` |
| Consistency score per exam | per-exam key observations | one per-session take, replaced by every later session and by an explanation |
| Items answered once and their profile keys | `profile_fill` in the exam defs (from `build.py PROFILE_FILL`) | `runner.py PROFILE_RESPONSES` |
| Demographic enums | `anima_animus/routing.py ENUMS` | `axes.json` levels, `profile.schema.json`, exam def options, `live.html` (About you selects), `app.js` `AA` / `route6` literals, `norms.IDENTITY_ROW` |
| Anima / Animus routing | `anima_animus/routing.py` | `ui/prototype/js/app.js route6` (demo) |
| AACS scale 0-10, minimum 5 items | `modules/instruments/aacs.json` | `aacs/scoring.py` `LO`, `HI`, `MIN_ITEMS`; `consistency/scales.py` `aacs11`; `profile.schema.json` description |
| AACS item text | `modules/instruments/aacs.json` | registry `items.json` and `defs/aacs.json` (generated; agree today) |
| RAADS-R cut points | `raadsr/key.py CUT` | `insights/rules/thresholds.json`, `maps/clarity.json cut_points`, `resolver/form.py` (`> 16`) |
| QCAE / RAADS-R ranges | the scorer, recorded on the observation | `insights/engine.py RANGES`, `maps/clarity.json key_ranges`, `resolver/form.py` (`/ 42.0`) |
| SOI-R item counts / range | `soir/scoring.py FACETS`, `extra.ranges` | `insights/engine.py SOIR_ITEMS`, `resolver/norm.py` |
| Fidelity of a module | Da'at (`resolver/fidelity.py`) | `insights/engine.py key_fidelity`; `DEFAULT_CONFIDENCE` vs `axes.json` defaults vs `clarity.json reliability` |
| Exam definition used by a session | the frozen `exam_session.sequence` | live `defs/*.json` read again in `present`, `score_pas`, `score_anima_animus`; live registry in the check |
| Current profile values `{key: value}` | one helper | `app.py _profile_values` and `pipeline.py _values` (same code twice) |
| Module list | `tree.json ruling.namespace_stations` | `fidelity.py MODULES` (no `aacs`), `insights/keys.py NAMESPACES`, `tree.json graph.nodes` (no `aacs`), `system-map.html` |

## Direction of flow

Stage order, with the station each sits on according to `tree.json ruling.namespace_stations` and
`graph.nodes`:

1. Intake: About you, birth data, chat and journal → **Keter** (`subject.*`), **Hod** (`intake.*`, `journal.*`)
2. Answers store and exam path (`runner.py`) → no station (the server's own record)
3. Consistency check → **Da'at** (`consistency.*`)
4. Jyotish, Babylonian → **Chokhmah**
5. PAS → **Binah**; QCAE → **Chesed**; RAADS-R → **Gevurah**
6. Borderline composite and the relay → **Tiferet**
7. SOI-R → **Netzach**
8. Anima / Animus, AACS, and the gather → **Yesod**
9. Profile store → **vessels**; symbol binding → **letters**
10. Fidelity / clarity → **Da'at** (computed only inside the resolver)
11. Insights, write-up, scene → **Malkhut**

Edges found running backward, or skipping a stage:

- Session answers (2) → `account` and `subject.*` (1): `_demographics_from_session`, `app.py:414-433`.
- Profile `subject.*` (1, via the vessels) → copied into `anima_animus.input.*` (8) through `by_exam`.
  This is forward in direction, but it creates a second copy that later edits to `subject.*` do not reach.
- Vessels (9) → exam path (2): `_path` / `present` read `pas.*.primitive` and `subject.*` to decide
  what to ask and how to word it (`fills`, `profile_fill`, `prefill`). The pole shown is not stored (finding 14).
- Malkhut-facing route `POST /explanations` (11) → appends an old session's Da'at take as current (3) (finding 2).
- Tiferet (6) → re-written on every later scorer run from fewer inputs than the take it replaces (finding 1).
- Binah (5) reads its own current take from the vessels (`score_pas` `prior`) and folds those values
  (`pas.formula`, the poles) into the new take: a vessels → scorer loop.
- Malkhut insights (11) re-derives Netzach's norm position (7) by importing `soir.norms` instead of
  consuming the stored `extra.norm` (finding 6). Insights also re-derives Chokhmah's running periods (4)
  instead of the gather doing it once (finding 3).
- Da'at (10) runs after the vessels and only inside Malkhut's resolver. Its output is never stored and
  never reaches insights or the write-up (finding 10). The resolver's binder and Da'at read the raw
  as-of view rather than the gather.
- Answers from other, unfinished sessions (2) feed a scorer of the current session (5, 6) (finding 4).
