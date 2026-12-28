# Universal Profile store (modules/profile)

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth statement: "should be no values outside" the
> registry). `registry/axes.json` holds 407 axes (361 until 2026-12-20, when the 46 polar readings of group 7 were added; 288 before
> 2026-12-12; 360 until 2026-12-13, when
> `consistency.score.paibor`, registered before only through the family `consistency.score.*`, was named);
> every reading a scorer or engine makes is a
> registered key, and the new rows carry `meaning` (plain words, direction) and `station`. The Jyotish and
> Babylonian ingest store the engines' readings as values through the engines' own `profile_keys`
> (frame, period lists, Saturn's transits, sky detail; positions with their latitude and range) and keep in
> `extra` only provenance; the period lists are values, so new Jyotish takes write no `time_window` rows
> (older takes' rows are still joined back on export). AACS answers join QCAE and SOI-R in `RESPONSE_MAPS`.
> A take stored before keeps its `extra` and is read forward by the gather (`modules/descent/legacy.py`).

The Universal Profile is the vessels of the tree (`docs/audit/council/resolution.md`). This
module stores the scoring from every test as dimensional data in one SQL database, and gives the
profile snapshot (`modules/visualizer/schema/profile.schema.json`) back as of any date. The
insights engine and the visualizer samples read that snapshot. Under the architecture council's
design the Tiferet relay and the Yesod gather read it too
(`docs/audit/architecture-council/resolution.md` §2).

Code: `modules/profile/uprofile/` (Python 3 standard library; `jsonschema` to validate exports).
The package is called `uprofile` because `profile` is a standard-library module. Data:
`uprofile/registry/axes.json` (the axis registry) and `uprofile/migrations/*.sql`.

```sh
cd modules/profile
python3 -m uprofile --db profile.sqlite init
python3 -m uprofile --db profile.sqlite ingest ../visualizer/samples/sample_full.json
python3 -m uprofile --db profile.sqlite ingest --subject A qcae_score.json soir_score.json
python3 -m uprofile --db profile.sqlite ingest --subject A --kind jyotish --observed-at 2026-12-10 \
    --birth-time-uncertainty-min 15 a.json                  # jyotish.py --out
python3 -m uprofile --db profile.sqlite ingest --subject A --writer alex journal_stats.json
python3 -m uprofile --db profile.sqlite export --subject A --as-of 2026-12-10 -o snap.json
cd .. && python3 -m insights run --profile profile/snap.json
```

## 1. Commands

| Command | What it does |
|---|---|
| `init` | Create the store or apply new migrations, then sync the axis registry. Every other command does this too. |
| `ingest FILE…` | Store documents (§4). `--kind` names the kind when detection cannot; `--subject` names the subject when the document does not. Each subject written has its rows of the readings table refreshed afterwards (§3.10). |
| `export` | Write a profile snapshot (§5). `--as-of D`, or `--snapshot UID` to rebuild a saved one; `--save` records it; `--loose` keeps keys and modules the schema does not name; `--pre-ruling-names` writes the old key names (§5.4). Exit 1 when the output does not validate. |
| `axes [--module M] [--format md\|json]` | The axis registry as stored. |
| `series --subject S KEY` | One key's values over time, with the observation each came from. A reading worked out at a passage (held `passage`) is answered as `query --history` answers it: each take opened, so a take that does not store the reading gets it from its home module's `readings.py` (since 2026-12-13, group 2). |
| `subjects` | Subjects, observations per module, saved snapshots. |
| `schema --dialect sqlite\|postgres` | The DDL. |
| `bench SNAPSHOT… [--subjects N]` | The storage comparison of §3.3 on any snapshot. |
| `query [SQL] [--current\|--history KEY\|--answers\|--population KEY\|--pivot M\|--views]` | Read-only SQL, or a named question over the views (§3.5-3.6). `--subject`, `--module`, `--exam`, `--min`, `--max`, `--equals` narrow it; `--format table\|csv\|tsv\|json`. A reading the registry holds as `passage` is answered by opening the vessels (`descent.passage.open_snapshot`), as of `--as-of` (default today). |
| `rebuild-readings [--subject S] [--as-of D] [--stale]` | Work the readings out again into the readings table (§3.10): everyone, one subject, or only whoever is stale, never built, or built under older reading functions. `--as-of` is the date the readings that depend on it are worked out for (default today, UTC). Exit 1 when a subject could not be worked out (it is marked stale). |
| `drop-readings` | Drop the readings table and its two views (§3.10). Nothing else is touched. |
| `export-bundle -o DIR [--runner-db R]` | Every table as JSONL, the registry and checksums (§3.8); with `--runner-db`, the exam runner's store too. The readings table is left out. |
| `import-bundle DIR [--runner-db R]` | Load a bundle into empty stores, SQLite or PostgreSQL (§3.8). It makes the readings table again from the answers and, on PostgreSQL, runs ANALYZE. |
| `verify-bundle DIR` | Check a bundle's checksums and row counts. |
| `backup FILE`, `restore FILE` | Online copy of a SQLite store with SQLite's backup API, and putting one back (§3.7). |

The store is `--db` (default `$UPROFILE_DB`, else `profile.sqlite` in the current directory): a
path for SQLite, or a `postgresql://` URL for PostgreSQL (needs `pip install 'psycopg[binary]'`).

## 2. The axes

Every dimension the system measures is one row of the registry, 280 in all (the twelve `subject.birth.*` keys the exam runner writes included). Source:
`uprofile/registry/axes.json`; full listing: `python3 -m uprofile axes`. Each axis records:

- **type**: `integer`, `number`, `boolean`, `ordinal` (ordered levels), `categorical`,
  `text`, `vector` (fixed-shape object), `list`, `object`, or `any` (whatever the producer
  writes);
- **range**: levels, or min and max. Where the range lives on the observation (SOI-R form,
  polarity and type ranges, Borderline `value_range`), the unit names that field;
- **unit** and **aggregation**: how the value is computed from items or from other keys;
- **retest**: how two takes are compared, following `clarity-and-scene.md` §2.4. `numeric`:
  `max(0, 1 − |Δ| / 0.25)` on values normalised to the range. `ladder`: 1 same level, 0.5 one
  step, 0 further. `equal`: 1 or 0. `sources`: between independent birth-time sources, not
  between dates (Jyotish). `none`: date-dependent, derived or bookkeeping;
- **module** and **station**, and through the module, the **route**;
- **status**: `sourced`, or `proposed` where a name or range had to be assumed here or comes
  from a council ruling the owner has not ratified;
- **source**: the document or code that names it;
- **held** (added 2026-12-13, `docs/design/essence.md` section 4.1): what a sphere keeps of the key.
  `stored`: the essence (answers, first readings of a chart or a page), a value made where spheres meet, or
  bookkeeping (97 keys). `passage`: a reading worked out each time its vessel is opened, by its home module's
  `readings.py` (180 keys). `removed`: nothing reads it; the entry stays so values in old takes still decode
  (84 keys). The audit's counts were 118, 172 and 71; on 2026-12-13 T11 of `docs/OPEN-ITEMS.md` (decided by
  delegation) made the journal entries Hod's essence, so of the 15 journal counts held `stored`, 2 became
  `passage` (`journal.entries_count`, `journal.words`) and 13 `removed`; and X13 (decided by delegation) moved
  `babylonian.omens` from `passage` to `stored` (the omen rules read what a take does not keep); and on 2026-12-19 T8
  (decided by delegation) moved the seven SOI-R norm keys that were `stored` (`soir.norm.sex`, `group`,
  `age_outside_table`, `refused`, `z.behavior`, `z.attitude`, `z.desire`) to `passage`: the take points to the About
  you answers it was scored with. Each group of
  the build plan stops its scorer storing its own `passage` and `removed` keys. Done: group 1 (`consistency`,
  `journal`, `intake`), group 2 (`jyotish`, `babylonian`), group 3 (`qcae`, `raadsr`, `soir`, `aacs`) and group 4
  (`anima_animus`, 2026-12-20): a new take of these stores none of them, and the opening drops their `removed` keys
  from older takes too (the two chart engines have none; group 3 has `qcae.total`, `soir.norm.z.global` and
  `soir.norm.mean.global`; group 4 has 13, the routing answers `sex_at_birth` and `gender_identity`, the stage means,
  the face scores and `polarity.observer_scores`; the registry's counts did not move, 97 / 180 / 84 stored / passage /
  removed). Since X21 (2026-12-20, decided by delegation under statement 28) the four Anima / Animus routing answers
  (`anima_animus.input.sex_now`, `orientation`, `presentation`, `partner_presentation`) are held `passage`: the take's
  answer rows are their one home and `anima_animus.readings.work_out` makes them again; the counts are 93 stored,
  184 passage, 84 removed. Exception: a
  `passages` row marked `kept_stored` is a reading its function makes but a session with no take of the module still stores as a key
  observation, as the scorer made it, for the reason the row gives (since group 5b, 12 PAS rows carry it: a session that gives the
  supplements alone has no take, and its key observations are all the profile's PAS block has; a take stores none of the 21 PAS
  readings, X22 of `docs/OPEN-ITEMS.md`; the 19 rows that carried it from group 5 to group 5b are no longer stored on new takes; the view
  `v_now` labels such a reading `worked out`, §3.10; no Jyotish row carries it since X17, so the
  export no longer lists the dated readings' value on the take's own date). Borderline's scorer, a later group's, still stores its own. For a chart take stored with a
  pointer to the birth observation (`birth_observation`), the ingest follows the pointer in the store to check
  that the readings made from the birth latitude come back equal before it leaves them out. The take's side
  block keeps no copy of the birth input when it has the pointer (X18); a take without the pointer keeps it.

The registry also holds a list `passages`: one row per `passage` key, with its home, what it is made from,
its function (`<module>.readings.work_out`) and that function's version. A row may also carry `not_made` (the function does not make the reading yet; none since X13) or `kept_stored` (see above; the 12 PAS rows since group 5b, none for Jyotish since X17). Each row's station and channel are
worked out from `modules/structure/tree.json` when the registry is loaded (`registry.passage_of`); the rows
keep no copy, and no axis keeps a copy of its module's station. So moving a module to another station changes
`tree.json`; then `python -m exams build` (from `modules/`) makes `registry/items.json` again, because its
chart pointer rows name the path the birth data takes.

`registry/items.json` lists every answer the profile can store: one row per item of every exam definition
(the sphere it is filed under, the instrument and code of its answer row, its answer scale, the readings made
from it), with pointer rows for answers filled from another record and observer rows. It is generated by
`python -m exams build` (from `modules/`); a hand edit is replaced at the next build.

Modules carry the retest interval `T_m`, default confidence, recency half-life and item count of
`clarity-and-scene.md` §2. A test checks them against `modules/visualizer/maps/clarity.json`.

### 2.1 Modules, stations and routes

A module's station and route are read from `modules/structure/tree.json` (`ruling.namespace_stations`,
`ruling.routes`, plus Tav, 10) each time the registry syncs; `axes.json` holds the same values as a fallback.

| Module | Station | Route | Axes | `T_m` days | Default confidence | Half-life days |
|---|---|---|---|---|---|---|
| `subject` | Keter | 4 9 10 | family `subject.*` | | | |
| `jyotish` | Chokhmah | 14 9 10 | 19 | sources | 1 − 0.6 · min(1, u / 120); 0.925 at u = 15 | none |
| `babylonian` | Hod | 22 10 | 22 | | the engine's, by input level: 0.40 date, 0.45 date and place, 0.55 full (ruled by the Babylonian council, `docs/audit/babylonian-council/resolution.md`) | none |
| `pas` | Binah | 16 9 10 | 16 | 180 | 0.80 | 3650 |
| `consistency` | Da'at | 4 9 10 | 14 | | (supplied by the check) | |
| `clarity` | Da'at | 4 9 10 | family `clarity.*` (resolver not built) | | | |
| `qcae` | Chesed | 17 9 10 | 10 | 14 | 0.80 | 1095 |
| `raadsr` | Gevurah | 18 9 10 | 5 | 30 | 0.88 | 3650 |
| `borderline` | Tiferet | 9 10 | 104 | | 0.70 | 730 |
| `soir` | Netzach | 21 10 | 5 | 30 | 0.83 | 730 |
| `journal` | Hod | 22 10 | 19 | 30 | 0.70 | 730 |
| `intake` | Hod | 22 10 | 10 + families | | | |
| `anima_animus` | Yesod | 10 | 40 | 30 | 0.80 | 730 |
| `symbol` | the letters | with the station of the binding's key | 1 | | 1.0 | |
| `insights` | Malkhut | none | 3 | | | |

### 2.2 The registry, condensed

| Keys | Type | Range | Unit / aggregation | Retest |
|---|---|---|---|---|
| `jyotish.lagna`, `.moon_sign` | categorical | 12 signs | engine: sign of the ascendant / Moon | sources |
| `jyotish.janma_nakshatra` | categorical | 27 nakshatras | engine | sources |
| `jyotish.positions.<11 points>` | vector | lon 0-360 | `{lon, sign_pos, nakshatra, pada, retro}` | none |
| `jyotish.mahadasha` | categorical, time window | 9 lords | period holding the engine's as-of; dated list in `time_window` | sources |
| `jyotish.antardasha`, `.pratyantardasha` | categorical, time window | 9 lords | as above | none |
| `jyotish.sade_sati_phase`, `.dhaiya` | categorical, time window | 4 / 3 phases | `saturn_status_now`; Saturn transits in `time_window` | none |
| `babylonian.input_level` | categorical | `date`, `date_place`, `full` | what the engine was given | none |
| `babylonian.sun_sign`, `.moon_sign` | categorical | 12 Babylonian signs | engine: sign in the Babylonian sidereal zodiac (Britton 2010) | none |
| `babylonian.moon_sign_uncertain` | boolean | | the Moon changes sign within the span the birth can fall in | none |
| `babylonian.positions.<7 bodies>` | vector | lon 0-360 | `{lon, sign, akkadian, deg, retro, sign_uncertain}` | none |
| `babylonian.month`, `.day` | categorical, integer | 12 months; 1-30 | reconstructed Babylonian calendar (proposed) | none |
| `babylonian.eclipse.kind`, `.land`, `.jupiter_present` | categorical, boolean | lunar / solar / none; Akkad, Elam, Amurru, Subartu, none | the eclipse within a month of the birth | none |
| `babylonian.visibility.<5 planets>` | categorical | visible, invisible | heliacal status on the birth date | none |
| `babylonian.omens` | list | | omen ids the reading selected | none |
| `pas.{ei,rf,au}.primitive` | ordinal | E+ E I I+ (X tie); R+ R F F+ (Y); A+ A U U+ (Z) | chart reading of the primitive subtest against NL | ladder |
| `pas.{ei,rf,au}.compensation`, `.modification` | ordinal | u+ u o c c+ | chart reading | ladder |
| `pas.digit_symbol` | ordinal | l+ l m h h+ | chart notation (proposed by ruling) | ladder |
| `pas.normal_level` | number | | NL29 unrounded, one decimal (ruling) | numeric |
| `pas.formula` | text | | `'<NL>(<nine readings>)'` (ruling) | equal |
| `pas.{ei,rf,au}.compensation_state` | categorical | none suppressed repressed | draft PASQ-BS (proposed) | equal |
| `pas.contact_stability` | number | 0-1 | draft PASQ-C (proposed) | numeric |
| `qcae.perspective_taking`, `.online_simulation` | integer | 10-40, 9-36 | sum of 1-4 ratings | numeric |
| `qcae.cognitive` | integer | 19-76 | sum of the two | numeric |
| `qcae.emotion_contagion`, `.peripheral_responsivity`, `.proximal_responsivity` | integer | 4-16 | sum | numeric |
| `qcae.affective`, `.total` | integer | 12-48, 31-124 | sums | numeric |
| `qcae.split` | number | −1 to 1 | (cog − 19) / 57 − (aff − 12) / 36 (ruling) | numeric |
| `qcae.perspective_taking_stability` | number | 0-1 | draft PT-arousal block (proposed) | numeric |
| `raadsr.social_relatedness`, `.circumscribed_interests`, `.language`, `.sensory_motor`, `.total` | integer | 0-117, 0-42, 0-21, 0-60, 0-240 | sum of 0-3 codes, normative items reversed | numeric |
| `soir.behavior`, `.attitude`, `.desire`, `.global` | number | 1-9 (5-point form 1-5) | mean of coded items (ruling: average, 9-point) | numeric |
| `soir.desire_behavior_gap` | number | ±8 | behavior − desire (proposed) | numeric |
| `anima_animus.input.*` (6) | categorical; presentation and partner_presentation integer 1-7 or `unknown` | as the module document | answer | equal / numeric |
| `anima_animus.figure.step.1-6` | categorical | anima, animus, null | routing step's answer | equal |
| `anima_animus.figure.operative`, `.basis`, `.divergent`, `.divergent_steps` | categorical, integer 1-7, boolean, list | | routing | equal |
| `anima_animus.{anima,animus}.stage.1-4` | number | 0-1, sums to 1 | share of the stage spread | numeric |
| `anima_animus.{anima,animus}.face` | categorical | positive, negative | face items | equal |
| `anima_animus.polarity.self`, `.observer`, `.gap` | number | `observation.polarity_range` | TMF / observer form | numeric |
| `anima_animus.type.<8 modes>` | number | `observation.type_range` | SL-TDI mode score | numeric |
| `anima_animus.type.dominant`, `.auxiliary`, `.inferior` | categorical | 8 modes | rank of mode scores | equal |
| `borderline.coordinate`, `.dsm.1-9` | number | `value_range`, else 0-1 | composite; criterion severity | numeric |
| `borderline.dsm.count` | integer | 0-9 | criteria at or above 0.5 | numeric |
| `borderline.ampd.*` (7), `.states.*` (7), `.bollas.*` (9 + `total`) | number | 0-1 | ruling members (proposed) | numeric |
| `borderline.icd11.severity`, `.pattern.1-9`, `.pattern.count`, `.pattern.score` | number, integer | 0-1, 0-9 | ruling (proposed) | numeric |
| `borderline.cptsd.{ptsd, affect_dysregulation, negative_self_concept, disturbed_relationships, impairment}` | number | 0-1 | ITQ names (ruling, proposed) | numeric |
| `borderline.features.1-24` | number | 0-1 | Southward & Cheavens features | numeric |
| `borderline.paibor.total`, `.affective_instability`, `.identity_problems`, `.negative_relationships`, `.self_harm` | number | 0-72, 0-18 | PAI-BOR raw sums after reversing the RS items (`docs/research/pai-bor/source.md`) | numeric |
| `borderline.sexual_avoidance` | number | `value_range` | gap feed, behaviour below desire | numeric |
| `borderline.flags.self_harm_positive` | boolean | | the Borderline scorer's flag | none |
| `borderline.feeds.<13 feeds>.state`, `.value` | categorical (on, fixed, off), any | | the feed's state and the value it passed | equal, none |
| `journal.*` (19) | integer, number, text, object, list | | `intake stats --journal`, producer names (`journal.words`, `journal.entries_count`, …) | none |
| `consistency.divergences`, `.asked_once` | list | | `consistency check` | none |
| `consistency.count`, `.unexplained`, `.compared` | integer | ≥ 0 | | none |
| `consistency.severity`, `.score.total`, `.score.<exam>` | number | 0-1 | | none |
| `intake.messages`, `.coverage`, `.chunks_total`, `.actors`, `.first_day`, `.last_day`, `.span_days`, `.reactions`, `.subject`, `.subject_share`; families `intake.{lang,affect,rel,evidence,content}.*` | as architecture council §5.4 | | chat intake manifest and analysis | none |
| `symbol.active` | list | | `{id, via, status}` | none |
| `insights.active`, `.unlock`, `.blocked` | list | | Malkhut's own record | none |

**Families.** A key the registry does not list, under a known module, is registered when it is
first stored: from its family when one matches (`borderline.states.*`, `intake.lang.*`,
`journal.*`, `subject.*`, `clarity.*`, the thematic groups' readings under each module's `groups` …, status `proposed`), else with a type read from the value (status
`unregistered`). Ingest prints a warning for each. A namespace that is not a module is refused.

**Aliases.** Old names map to the registry's key on ingest. The decisions council's
`key_renames` (`docs/audit/decisions-council/rulings.json`) are applied this way:
`journal.word_count` → `journal.words`, `journal.entry_count` → `journal.entries_count`,
`borderline.cptsd.affect_regulation` → `affect_dysregulation`, `relationship_difficulty` →
`disturbed_relationships`, `borderline.icd11.borderline_pattern` → `pattern.score`, and the
three short Bollas slugs. `consistency.checked_modules` is not an axis: the ruling has the reader
derive it; a snapshot that carries it still stores it through the `consistency.*` family.

## 3. Storage

### 3.1 Tables

```
station(code, name, occupant)
module(code, station, route, doc, retest_interval_days, default_confidence, half_life_days, items_total,
       leaves_by)                                              (leaves_by: migration 3)
axis(id, key, module, station, value_type, levels, min_value, max_value, unit, aggregation,
     retest, time_window, status, source, held)                (held: migration 3)
axis_alias(alias, axis_id, pre_ruling, source)
axis_level(axis_id, idx, label)                                WITHOUT ROWID   (migration 2)
subject(id, uid, synthetic, created_at)
instrument(id, name, version)
observation(id, uid, subject_id, module, role, instrument_id, observed_at, confidence, retake_count,
            rater, source, items_answered, items_total, meta, extra, origin, content_hash, ingested_at)
value(observation_id, axis_id, num, txt, jsn)                  WITHOUT ROWID
item(id, instrument, code, module)                             (module: migration 3)
response(observation_id, item_id, num, txt, answered_at)       WITHOUT ROWID
time_window(observation_id, kind, seq, label, start_date, end_date)   WITHOUT ROWID
snapshot(id, uid, subject_id, as_of, previous_uid, meta, created_at)
snapshot_member(snapshot_id, observation_id)                   WITHOUT ROWID
schema_migration(version, name, applied_at)
store_meta(key, value)                                         (migration 2: the pivot views' hash)
tree_path(n, letter, translit, class, sphere_a, sphere_b)      (migration 3: the 22 paths, synced from tree.json)
module_route(module, step, path)                               WITHOUT ROWID   (migration 3: synced from tree.json)
w_value(observation_id, axis_id, num, txt, jsn, is_current)    WITHOUT ROWID   (migration 3: the readings table, §3.10)
w_take(observation_id, is_current)                             WITHOUT ROWID   (migration 3)
w_stored(observation_id, axis_id)                              WITHOUT ROWID   (migration 3: the stored cells v_now shows)
w_meta(subject_id, built_at, as_of, versions, stale, stale_note)   WITHOUT ROWID   (migration 3)
```

- **Observation** is one administration of an instrument or one engine run (`role` `take`), a
  key observed apart from its module's take, such as the observer's polarity rating (`key`),
  answers not yet scored (`responses`), or one of Da'at's session records (`record`, added
  2026-12-13: a finished session's consistency check, with its comparisons, divergences and ask-once
  record; `docs/design/essence.md` section 5). A record never becomes a take and the snapshot does not
  show it; `Store.records()` reads it. Provenance is stored once here, not on every value:
  instrument and version, rater, source, confidence, retake count, items answered and total.
  Module fields (`test_form`, `aggregation`, `polarity_range`, `birth_time_uncertainty_min` …)
  are kept in `meta`; module output that is not a key in `extra`.
- **Value** is one narrow row per observation and axis. The axis's type puts the value in one
  column: numbers and booleans in `num`; ordinal and categorical values as their level index in
  `num`; strings in `txt`; objects and lists as JSON in `jsn`. A value outside an axis's levels
  (a new symbol, `unknown` on an integer axis) goes to `txt`, so nothing is refused for its
  type. A row with all three columns null is a stored null, which differs from an absent key
  (`anima_animus.figure.step.1` null means the step gave no answer).
- **Response** keeps item answers apart from scores. Sources: a scorer's `responses` field,
  the consistency answer format (`--kind responses`), and the flat item maps the QCAE and SOI-R
  scorers put in `extra` (`responses`, `ptarousal_responses`, `item_codes`), which move to this
  table and are put back in `extra` on export. RAADS-R's per-item records carried scoring
  details and stayed in `extra`; a take the exam runner writes since 2026-12-20 (X21) has them as answer rows only,
  and a QCAE take that carried the six perspective-under-arousal answers over from an earlier observation has no
  `ptarousal_responses` in `extra`. Takes stored before keep their side blocks.
- **Time window** holds the Jyotish engine's dated lists (`mahadashas`,
  `antardashas_in_current_md`, `pratyantardashas_in_current_ad`, `saturn_transits`,
  `sade_sati_cycles`), so a query can ask who is in which period on a date. Export puts them
  back in `extra` in the engine's shape.
- **Snapshot** records an exported or ingested snapshot and pins the observations it holds.

**The exported snapshot, schema_version 2** (2026-12-13, `docs/design/essence.md` section 9). Each take
carries its `answers` (`{instrument: {item: answer}}`, its response rows); each earlier take in `history`
also carries its own `extra`; a module carries its `answer_sets`, its `responses` observations (answers given
in a session where it has no take, and observers' answers). The ingest reads all of them back in, so an export
read into an empty store gives the same snapshot. Readers accept version 1 too. A chart take's observation
records `birth_observation`: the id of the `subject.birth` take its engine ran on. An SOI-R take's observation
records `about_you_from`, `{profile key: the id of the observation the answer was given in}` for the birth date and
the two answers its norm row's sex is read from (T8, group 3). A new take of a module whose group is done leaves
its readings out of its values; in the export an earlier take's readings no longer appear among its values (X14, X17;
X19, decided by delegation on 2026-12-19, covers groups 3 to 6), and the `readings` block gives the current ones.

**Answer sets and answer rows** (step 0b, 2026-12-13). An answer set handed in with a take and linked to
nothing else (a scorer's observers) is linked to that take on ingest: its observation gets `take` (the take's
id) and, when it has none, the id `<take>-set-<n>`. `Store.records(subject, module, role)` gives every
observation of one role with its `answers` (its response rows), for takes and answer sets whether or not the
module has a block in the snapshot. An answer held by pointer is stored as its JSON text and read back as the
object. `uprofile.registry.items()` and `item_rows()` read `registry/items.json`.

The registry tables are synced from `axes.json` on every open; when `axes.json` and the tree's ruling are
the same as at the last sync (a hash in `store_meta`, key `registry`), nothing is written, so an open stays
a few statements on a hosted PostgreSQL. The skip covers the registry rows only: the pivot views keep their own
hash and are checked on every open, and `registry.SYNC_VERSION` is part of the hash, so a change to the sync's own
code (raise the number) syncs every store once more. The digest and the file reads are kept in the process (3.11). `registry.sync(conn, force=True)` writes regardless. Axis ids never change. A
level list may only grow at the end, because stored values are level indexes; a sync that would
reorder levels stops with an error naming the axis.

### 3.2 Why narrow and typed

- The axes are many (280, with open families under Borderline, intake and journal) and every
  module and every key is optional. Each take carries a subset; key-level observations and
  history are per key.
- New keys arrive as data, not DDL: a scorer adding a key needs a registry row, not a migration.
- The key string is stored once, in `axis`; a value row carries a 1-2 byte axis id. A
  categorical value is a 1-byte level index instead of its text.
- `WITHOUT ROWID` with primary key `(observation_id, axis_id)` makes the table its own index:
  one b-tree, no rowid, no second index.
- Every value is typed by its axis, so export reproduces the JSON types (integer, float,
  boolean, null, string, object).

### 3.3 Sizes against the alternatives

`python3 -m uprofile bench ../visualizer/samples/sample_full.json --subjects 1000`: the 19 takes
(271 values) of `sample_full.json`, copied for 1,000 subjects, stored four ways in SQLite and
vacuumed. Module `extra` blocks are left out of all four. Measured again on 2026-12-10.

| Layout | Bytes per subject | Bytes per value | vs narrow |
|---|---|---|---|
| **narrow typed (this store)** | 13,468 | 49.7 | 1.00 |
| wide: one table per module, one column per key | 11,026 | 40.7 | 0.82 |
| JSON: one row per observation, values as a JSON object | 21,262 | 78.5 | 1.58 |
| EAV with string keys and JSON text values, keyed by (subject, key, time) | 51,757 | 191.0 | 3.84 |

In the narrow layout the value table is 9.8 KB per subject, of which 5.2 KB is JSON values
(`symbol.active`, `consistency.divergences`, the feed values, the positions). The wide layout is
18% smaller, because a key costs nothing in a row. It needs a migration for every new key and
every open-family member (`borderline.features.*`, `intake.rel.<actor>.*`), a column per key
even where most takes leave it empty, separate tables for key-level observations, and a union
across the module tables for any question over modules. The JSON layout repeats every key name
in every row and cannot be indexed by axis without JSON functions. String-keyed EAV repeats subject,
module, key and time in every row and in its index.

**The population index** `value_by_axis ON value(axis_id, num)` answers population questions
("everyone with `raadsr.social_relatedness` ≥ 31") without a scan. Measured again: it adds
3,670 bytes per subject (`bench` reports it as `index_value_by_axis`), 27% on top of the narrow
store, about 3.7 MB per 1,000 subjects. A population count over 10,000 subjects (2.66 million value
rows) took 80 ms without it and 0.04 ms with it. That cost is reasonable, so migration 2 creates it.

### 3.4 One interface, SQLite now, PostgreSQL ready

`uprofile/adapter.py` is the database layer for both stores (this one and the exam runner's,
`server/examrunner/db.py`). `adapter.connect(target)` opens SQLite for a path or `sqlite:///` URL
and PostgreSQL for a `postgresql://` URL (through `psycopg`, imported only then). Either way the
connection behaves like Python's `sqlite3` connection, which the store code is written against:
`?` placeholders (rewritten to `%s` for PostgreSQL), `execute`, `executemany`, `executescript`,
rows readable by index and by name, `cursor.lastrowid` after an insert into a table with an `id`
key (`RETURNING id` on PostgreSQL), `commit`, `rollback`, and `transaction()`. Nothing above the
adapter knows which database it is on; every SQL statement in both stores is in the shared subset
(`ON CONFLICT … DO UPDATE` for upserts, window functions in the views).

The migrations are written in that subset. Placeholders rendered per dialect: `{pk}`
(`INTEGER PRIMARY KEY` / `BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY`),
`{without_rowid}` (` WITHOUT ROWID` / nothing), `{bigint}` (`INTEGER` / `BIGINT`) and `{json}` (`TEXT` / `JSON`,
the type a stored JSON text is cast to before `->>` reads it). Numbers are `DOUBLE PRECISION`, flags `SMALLINT`,
times ISO-8601 `TEXT` in UTC (`YYYY-MM-DDTHH:MM:SSZ`, which sorts as time), JSON `TEXT`.
`python3 -m uprofile schema --dialect postgres` prints the PostgreSQL DDL from the same migration
files (`python3 -m uprofile schema` the SQLite DDL).

Checked here on PostgreSQL 16: the whole store (ingest, as-of and pinned export, retakes, views,
pivots, `query`) and the exam runner's whole HTTP flow (`server/tests/test_storage.py`) run on
PostgreSQL, and the export of `sample_full.json` from PostgreSQL is byte-identical to the one from
SQLite. CI runs the same (step "Stores on PostgreSQL").

### 3.5 Views

Migration 2 adds views a person can query directly; the registry sync adds one wide view per
module. In every view, `num` holds numbers, booleans (0/1) and the level index of ordinal and
categorical axes; `txt` holds text values and level labels (from `axis_level`); `json` holds
objects and lists.

| View | One row per | Columns |
|---|---|---|
| `v_value` | stored value | subject, module, axis, value_type, num, txt, json, observed_at, observation, role, rater, source, confidence |
| `v_current` | subject and axis: the latest stored value (takes and key observations) | subject, module, axis, value_type, num, txt, json, observed_at, observation, role, confidence |
| `v_history` | value an axis has had, numbered oldest first (`take_no`) | subject, module, axis, take_no, observed_at, num, txt, json, observation, role, rater, source, confidence |
| `v_observation` | observation, with its provenance | subject, module, role, observation, observed_at, instrument, instrument_version, confidence, retake_count, rater, source, items_answered, items_total, origin, ingested_at |
| `v_item_answer` | item answer, per exam | subject, module, exam, item, num, txt, answered_at, observation, observed_at |
| `v_time_window` | dated period (dashas, Saturn transits) | subject, module, kind, seq, label, start_date, end_date, observation |
| `v_reading` | worked-out reading of a take (§3.10) | subject, module, station, path, letter, axis, num, txt, json, observed_at, observation, is_current, held |
| `v_now` | what the profile holds now: the stored values and the worked-out readings of each module's current take (§3.10) | subject, module, station, path, letter, axis, num, txt, json, observed_at, observation, held (`stored` or `worked out`) |
| `pivot_<module>` | observation of the module | subject, observation, role, observed_at, confidence, then one column per axis of the module, named by the key without the module prefix (`cognitive`, `"dsm.1"`); a key whose remainder clashes with a leading column keeps its full name (`"intake.subject"`) |

`v_current` is the latest value of each axis; the profile snapshot (§5) instead takes each
module's latest take as a whole, and so does `v_now` (§3.10). The pivot views are generated from the registry
(`uprofile/views.py`) and rebuilt only when it changes (a hash in `store_meta`). The exam runner's
store has `v_answer` (every answer with its subject and session), `v_exam_session` and `v_presentation` (cards
against the plain list, docs/modules/server.md §14).

### 3.6 Example queries

```sh
cd modules/profile
python3 -m uprofile query --current --subject A --module qcae          # latest values
python3 -m uprofile query --history raadsr.total --subject A           # every take
python3 -m uprofile query --population raadsr.total --min 65           # across subjects (index)
python3 -m uprofile query --answers --subject A --exam qcae            # item answers
python3 -m uprofile query --pivot qcae --format csv                    # one row per take, a column per axis
python3 -m uprofile query --views                                      # what there is
python3 -m uprofile query "SELECT axis, txt FROM v_current WHERE subject = 'A' AND module = 'jyotish'"
cd ../../server && python3 -m examrunner query --current               # the server's stores (MC_DATA_DIR)
python3 -m examrunner query --runner "SELECT exam, count(*) FROM v_answer GROUP BY exam"
```

```sql
-- the Jyotish period each subject is in on a date
SELECT subject, kind, label FROM v_time_window
 WHERE kind = 'mahadasha' AND start_date <= '2026-12-10' AND end_date > '2026-12-10';
-- change between first and latest take of an axis
SELECT f.subject, f.num AS first, l.num AS latest, l.num - f.num AS change
  FROM v_history f JOIN v_current l ON l.subject = f.subject AND l.axis = f.axis
 WHERE f.axis = 'qcae.cognitive' AND f.take_no = 1;
-- PAS primitive levels by subject, with the stored level label
SELECT subject, observed_at, "ei.primitive", "rf.primitive", "au.primitive" FROM pivot_pas;
-- how many items each take answered
SELECT subject, module, observation, items_answered, items_total FROM v_observation WHERE role = 'take';
```

`query` opens the store read-only. Any SQL client works too (`sqlite3 profile.sqlite`, `psql`).

The views hold only what is stored. A reading worked out at its passage (registry `held: "passage"`) has a
value row only in a take that stored it. So `--current`, `--history`, `--population` and `--pivot` answer
those keys by opening each subject's takes through `descent.passage.open_snapshot`, as the outputs do: a take
that stored the reading gives it as stored; a take that did not gets it from its home module's
`readings.py`. Every other key comes from the views as before. The readings table (§3.10) holds those readings in
the database too, as a rebuildable copy, so plain SQL can ask across profiles.

### 3.7 Durability

- **SQLite opened durable** (`adapter.connect_sqlite`): WAL journal (readers never block the
  writer), `synchronous = NORMAL`, foreign keys on, a busy timeout of 10 s
  (`MC_DB_BUSY_TIMEOUT_MS`), so a second writer waits instead of failing. A write begins with
  `BEGIN IMMEDIATE`, taking the write lock before its first read.
- **Atomic writes.** A document goes in whole or not at all. `Store.transaction()` makes several
  appends one transaction: the exam runner stores each pipeline stage (one scorer's takes, a set
  of key observations) that way, so a failure leaves nothing half-written.
- **Versioned migrations.** `NNNN_name.sql` files, each applied in one transaction together with
  its row in `schema_migration` (`runner_schema_migration` for the exam runner's store). A failing
  migration leaves neither tables nor a version row. Applying twice does nothing.
- **Append-only history.** Retakes are new observations; an id is never overwritten
  (§4); `v_history` numbers every take.
- **Online backup**: `python3 -m uprofile backup FILE` (and `python -m examrunner backup` for both
  of the server's stores, into `<data dir>/backups/<time>/` with a manifest of checksums) copies a
  live store with SQLite's backup API and checks the copy's integrity. `restore` puts it back
  (stop writers first). On PostgreSQL use the bundle (§3.8) or `pg_dump`.

### 3.8 Transfer: the export / import bundle

`python3 -m uprofile export-bundle -o DIR [--runner-db R]` writes:

```
manifest.json         format "matrixconformity-bundle", version 1, created_at; per store: dialect,
                      schema version, and per table: file, columns, primary key, rows, sha256
SHA256SUMS            the same checksums (sha256sum -c SHA256SUMS)
registry/axes.json    the axis registry as it was
profile/<table>.jsonl one JSON object per row, columns in table order, rows in primary-key order
runner/<table>.jsonl  the exam runner's store, when included
```

`python3 -m uprofile --db TARGET import-bundle DIR [--runner-db R]` checks the checksums, builds
the target's schema from the same migrations, refuses a target that already holds data, writes
every table in one transaction per store (ids kept; PostgreSQL identities moved past them), checks
the row counts, then syncs the registry, makes the readings table again from the answers just loaded
(§3.10; it is not in a bundle) and, on PostgreSQL, runs ANALYZE (a bulk load leaves a table without statistics until
autovacuum runs: a query across everyone took 2.81 s before and 0.11 s after, measured in the data-store review).
SQLite → SQLite, SQLite → PostgreSQL and back are
lossless: re-exporting gives byte-identical table files (tested). Every table of both stores must
be listed in `bundle.py`; a test fails when a new table is not. The readings table (`w_value`, `w_take`, `w_stored`, `w_meta`) and
the tree's reference rows (`tree_path`, `module_route`) are listed there as not carried: `export-bundle` leaves them out
and the import makes them again. So are the three columns the registry sync fills at import anyway (`axis.held`,
`item.module`, `module.leaves_by`), and the manifest names schema 2 for the profile store (what a bundle carries), so a
bundle written now can be read by the code from before the readings table, which refuses a column or a schema version it
does not have (tested: a bundle written by this tree imports under fc438b1's code and under this tree).

**GeoNames** (`server/examrunner/geonames_import.py`, SQLite FTS5) is reference data: it is
rebuilt from download.geonames.org on the target, not moved. A PostgreSQL equivalent:

```sql
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE TEXT SEARCH CONFIGURATION places (COPY = simple);
ALTER TEXT SEARCH CONFIGURATION places ALTER MAPPING FOR hword, hword_part, word WITH unaccent, simple;
CREATE FUNCTION places_doc(n TEXT, a TEXT, alt TEXT) RETURNS tsvector LANGUAGE sql IMMUTABLE
  AS $$ SELECT to_tsvector('places', coalesce(n, '') || ' ' || coalesce(a, '') || ' ' || coalesce(alt, '')) $$;
CREATE TABLE places (                     -- the same columns as the SQLite build
  geonameid INTEGER PRIMARY KEY, name TEXT NOT NULL, asciiname TEXT, alternatenames TEXT,
  admin1_code TEXT, admin1 TEXT, country_code TEXT, iso3 TEXT, country TEXT,
  population BIGINT NOT NULL DEFAULT 0, lat DOUBLE PRECISION NOT NULL, lon DOUBLE PRECISION NOT NULL,
  timezone TEXT, admin1_fold TEXT, country_fold TEXT,
  search tsvector GENERATED ALWAYS AS (places_doc(name, asciiname, alternatenames)) STORED);
CREATE INDEX places_pop ON places (population DESC);
CREATE INDEX places_search ON places USING GIN (search);
-- "sao pa" -> prefix match on every word, accents ignored, most populous first:
SELECT * FROM places WHERE search @@ to_tsquery('places', 'sao:* & pa:*') ORDER BY population DESC LIMIT 10;
```

(Checked on PostgreSQL 16 with a few rows: "sao pa" finds São Paulo, "koln" finds Köln. Proposed:
the ranking of `geo.py`, country and admin hints included, would move to SQL or stay in Python.)

### 3.9 New dimensions

A new axis, or a whole new instrument, is a registry entry in `registry/axes.json` (a module row
and its axes), with no change to any table: values are rows of `value`, levels rows of
`axis_level`, and the pivot view gains its column at the next open.
`tests/test_durable.py` `NewDimension` proves it end to end: it registers an instrument with a
number and an ordinal axis, ingests two takes, exports them (values, history, the module's default
confidence), queries `v_current` and `pivot_<module>`, checks that no table or index changed and
no migration was added, and carries the new axis through a bundle into a fresh store. (A new
module also needs `profile.schema.json` to name it before a strict export includes it, §5.3.)

### 3.10 Queries across profiles: the readings table

*Decided 2026-12-20 (X20 of `docs/OPEN-ITEMS.md`, by the owner's delegation, under statement 28 of `docs/VISION.md`). To undo it, say "drop the readings table".*

**What it is.** New takes store answers, not readings (`docs/design/essence.md`). The readings (the QCAE scales, the
RAADS-R total, SOI-R's global, the Jyotish signs and periods, Da'at's scores) are worked out when a profile is opened.
Plain SQL (`psql`, the Supabase table editor) therefore saw the answers and the stored facts, and none of the readings of
new takes. The readings table puts the readings where plain SQL can see them, so one query can ask a question across many
profiles.

**What it is not.** It is a stored derivative, kept only as a rebuildable copy. It is never a source. It puts every
reading in a second place in the database, next to the answers it is worked out from. The app never reads it: the server and
every output read the answers and work the readings out as before. It can be dropped and made again at any time, and nothing
else changes when it is dropped.

**How it is made.** Each subject's rows come from the same code the `query` command uses to open a profile
(`uprofile/query.py` `opened`, which is `descent.passage.open_snapshot`), through the same reading functions
(`modules/<m>/readings.py`). No reading formula is written a second time, in Python or in SQL. A new reading function or a
new key reaches the table at the next rebuild and needs no change here.
The registry counts now are 93 stored, 230 passage, 84 removed and 15 pooled keys (184 passage until group 7 added the 46 polar readings, below; X21 moved the four Anima / Animus routing answers,
`anima_animus.input.sex_now`, `orientation`, `presentation` and `partner_presentation`, from stored to passage). A new take of
that module stores no value for them: they are made again from its answer rows, so they are rows of `w_value` and appear in `v_now`
as `worked out`. A take stored before X21 holds the four values; they are read as before, and they are in the table too. The
registry sync digest changed with the registry, so a store built before is marked for `rebuild-readings --stale`.

**PAS, since storage groups 5 and 5b (2026-12-20; X22 of `docs/OPEN-ITEMS.md`).** `pas` is a finished group (`descent.passage.DROP_REMOVED`), so
a new PAS take stores its answers and no removed key, and the opened view leaves the 16 removed PAS keys out of an old take too:
`v_now` and `v_reading` hold none of them. Since group 5b a new PAS take stores none of its 21 readings: they are all worked out on
opening and are rows of `w_value` (group 5 left 19 of them stored, marked `kept_stored`). A session that gives the supplements and
no PAS take still stores 12 of them as key observations (the 12 rows still marked `kept_stored`). Every PAS reading is labelled
`worked out` in the `held` column, once for each subject and key, like any reading held `passage`. The label follows what the
registry holds the key to be, not where the value was read, so the rows of `v_now` did not change when group 5b stopped storing the
19. The value in `v_now` is the one the opened view shows: a key observation's value where the opened document's key metadata names
one, else the value the replay gives for the current take. The reading function gives the same value, and `passage.disagreements`
lists any case where it does not. A stored copy (an old take's, a key observation's) is still in the `value` table (and
`v_current`), but it is not in `w_stored`, so `v_now` does not show it a second time. `v_now` equals the opened view for people with every kind of PAS take: PASQ, PASQB, Wechsler,
supplements only, an old take followed by new sessions, and a session the session check does not reproduce (stored in full, as the
scorer made it). A later PASQ take is the current take as a whole, so a Wechsler reading then shows in `v_reading` with `is_current = 0`
and not in `v_now` (`server/tests/test_readings_table.py` `PasKinds`). A store built before group 5 is marked stale by the change of
the registry (the digest covers `DROP_REMOVED` and `axes.json`); `rebuild-readings --stale` makes its rows again. Group 5b changed `axes.json`
(the marks and their reasons), so every store is marked stale once more; `PasKinds.test_a_store_built_before_group_5b_is_brought_in_line_by_rebuild_stale`
builds a store as group 5 stored it (19 readings on the take), rebuilds it with `--stale`, and finds `v_now` equal to the opened view
and the stored cells untouched.

**Borderline, since storage group 6 (2026-12-20).** `borderline` is a finished group (`descent.passage.DROP_REMOVED`, 12 modules), so
a new Borderline take stores its answers, the coordinate and the nine feed switches (the ten keys held `stored`: made where the
spheres meet, Q4), and none of the 31 removed keys and none of the 44 readings its answers give back (`borderline.dsm.1` to `9` and
`count`, `features.1` to `24`, nine `bollas.*`, `flags.self_harm_positive`). The opened view leaves the 31 removed keys out of an old
take too: `v_now` and `v_reading` hold none of them. The 44 readings are rows of `w_value` for every Borderline take, a new one and
an old one alike, and appear once in `v_now`, labelled `worked out`; an old take's stored copy is in `value` and `v_current` and not
in `w_stored`. The 11 slots with no producer (`ampd.negative_affectivity` and the like) never appear. No Borderline row is marked
`kept_stored`: a Borderline take is one observation for each session and stores no key observation, so there is no key record, no
superseded value and no provenance entry to keep. `rows_for` found a take for every Borderline reading it was shown (no subject was
marked stale). A take whose carried-over answers cannot be followed (a session finished before step 0b) keeps the readings made from
them stored, and they show as `worked out` like the rest. `v_now` equals the opened view for people with every kind of Borderline
take: a new take, one with the PAI-BOR, one after every feed module, one whose feeds are partly missing, one with no feed and
answers skipped, one that carried its draft answers over, and an old take (stored before group 6) followed by new sessions
(`server/tests/test_readings_table.py` `BorderlineKinds`). A store built before group 6 is marked stale by the change of the
registry (the digest covers `DROP_REMOVED`); `rebuild-readings --stale` makes its rows again. `uprofile/readings.py` was not changed:
the table was already right for Borderline.

**The polar readings, since storage group 7 (2026-12-20; X4 and T1 of `docs/OPEN-ITEMS.md`).** The 46 polar readings are keys held
`passage`, stored by no take: the 6 lines made of one sphere's answers (`anima_animus.polar.mf`, `.draw`, `.face`, `soir.polar.sex`,
`raadsr.polar.senses`, `.manner`; each a record of the line: `placed`, `position`, `answered`, `shown`, `coverage`, `sd`, `half_width`,
`confidence`, `one_sided`) and 40 shares of the 15 lines that draw on several spheres (`pas.polar_share.<LINE>` 15,
`raadsr.polar_share.<LINE>` 8, `borderline.polar_share.<LINE>` 8, `anima_animus.polar_share.<LINE>` 6, `qcae.polar_share.<LINE>` 3; each six
numbers: `pull_sum`, `answered`, `shown`, `pull_square_sum`, `toward_a`, `toward_b`). They are worked out by each home module's
`readings.py` (calling `modules/polar/home.py`) and are rows of `w_value` and cells of `v_now`, labelled `worked out`, like any reading
held `passage`; `rows_for` attaches each to its home's take (a sphere with no take, or a PAS block that holds key observations only, has none).
The values are JSON (`jsn`), so a question reads them with the database's JSON functions (question 11). The gather pools the shares
into the 15 positions (group 8, below). The registry sync digest changed with `axes.json`, so a store built before is marked for
`rebuild-readings --stale`. On a copy of the 313-person population (SQLite and a local PostgreSQL 16, equal): built as an earlier store holds it
(59,803 `w_value` rows), all 313 were due for `--stale`; the command made 76,746 rows (10.3 s on SQLite, 20.6 s on PostgreSQL), 16,943 of
them the polar readings (46 keys, 10,870 of them current, which are 10,870 cells of `v_now`), none was due after it, and the 59,803 rows that were
there are unchanged. `server/tests/test_readings_table.py` `PolarKinds` builds people of every kind through the app and holds `v_now` equal
to the opened view, the six lines equal to `score.py` on the answers the home modules hold, and the shares of each line, added, equal to
its position; its third test takes the polar rows out of the built table and marks it as built before the change, finds every subject due, and brings the table in line with `rebuild-readings --stale`.

**The pooled polar positions, since storage group 8 (2026-12-26; T1 and T5 of `docs/OPEN-ITEMS.md`).** The 15 lines that draw on several
spheres have a position, `polar.people` to `polar.care`, held `pooled` in the registry (422 axes now): the Yesod gather adds the shares of a line
that reach it (`descent/pool.py`, through `modules/polar` `home.pooled` and `score.line_numbers`) and the opened view does the same for the
shares of the profile (`query.opened` gives `pooled` beside `modules`; `open_snapshot` does not, so no scorer is handed one). A position is a
vector, JSON like the six one-sphere lines: `placed`, `position`, `answered`, `shown`, `coverage`, `sd`, `half_width`, `confidence`,
`one_sided`, `pooled_from` (the share keys added) and `missing_sphere` (the modules that ask on the line and sent no share; `[]` when none).
The answers are those of the shares that arrived; `shown` counts every item on the line the person can be shown, whichever sphere asks it and whether or
not that sphere sent a share (X30, 2026-12-26: group 8 first counted only the arrived shares' items), so a line is placed when half of all that could be
shown (never fewer than 3) is answered, as `score.py` places it, and `missing_sphere` says which sphere's answers are not in it. No take holds a pooled position, so `w_value` (one row per take)
cannot: migration 4 (`0004_pooled.sql`, the one new migration of group 8) adds `w_pooled` (`subject_id`, `axis_id`, `jsn`) and a branch of `v_now`
for it: `held` is `pooled`, `module` is `polar` (its station is Yesod, its path Tav), and `observation` and `observed_at` are empty, because no
observation is behind it; `num` and `txt` are empty, as for any vector reading. `v_reading` (one row per take) does not list it. The rebuild
fills `w_pooled` from the same opened view as every other row, so `v_now` equals the opened view (`equality.problems`, which now includes the
pooled cells) and `drop-readings` drops the table with the rest. The opened view has no gates (Da'at's clarity is not part of it), so its pooled
positions are those of a gather with every gate open; a person whose gate Da'at closes sees the gather's, which leave that sphere's share out and
name it. The 15 are the only rows of `v_now` with `held = 'pooled'`. A store built before has no `w_pooled` rows: the registry digest changed, so
every subject is due for `rebuild-readings --stale` (the same again for X30: the text of the 15 axes and of the 40 shares changed, and the count of `shown` in `w_pooled` with it; `PolarKinds.test_a_store_built_before_the_pooled_positions_is_brought_in_line_by_rebuild_stale`
builds the earlier store under the registry of group 7 and brings it in line). New takes store no pooled key and no share. PAS supplements given in a session with no PAS take count in a PAS share (X27), which `rows_for` attaches to the key
observation the block stands on, as it does any reading of a block that has no take.

| Table | One row per | Holds |
|---|---|---|
| `w_value` | worked-out reading of a take | `observation_id`, `axis_id`, `num`, `txt`, `jsn` (as the `value` table holds a stored value), `is_current` (1 for the module's current take, 0 for an earlier one). Index `(axis_id, is_current, num)`: one reading across everyone. |
| `w_take` | observation that is, or was, a module's take | `observation_id`, `is_current`: which observation is each module's current take for a subject, chosen as the opened view chooses it (a key observation that gives a current value counts as current). |
| `w_stored` | stored cell the opened profile shows now | `observation_id`, `axis_id`: the stored values of the current takes (and of the key observations their values came from) that the opened document holds, as the rebuild finds them in that document. The value itself stays in `value`. |
| `w_pooled` | subject and pooled key | `subject_id`, `axis_id`, `jsn`: the polar positions the gather pools from several spheres' shares (held `pooled`, migration 4); no take is behind them. |
| `w_meta` | subject | `built_at`, `as_of` (the date the readings were worked out for), `versions` (the reading functions' versions, `module=version;…`), `stale` and `stale_note`. |
| `tree_path` | path of the tree | `n`, `letter` (Hebrew), `translit` (its name: Lamed, Bet, …), `class`, `sphere_a`, `sphere_b` (the two stations it joins). 22 rows. |
| `module_route` | step of a module's route | `module`, `step`, `path`: each module's route to Malkhut, from `modules/structure/tree.json` (the station's route, then Tav). |

`tree_path`, `module_route`, `module.leaves_by` (the path a module's readings leave by, from `registry.passage_of`),
`axis.held` (`stored`, `passage`, `removed` or `pooled`) and `item.module` (the module that files each answer)
are synced from `tree.json` and the registry at every open, as `station` is. None is typed into code. Answers and readings
can be grouped by sphere with them: `station`, or a join on `module_route` and `tree_path`. The number register is used
where a free choice already existed (313 people, seed 786 for the generated population); no table is laid out by numbers.

| View | One row per | Columns |
|---|---|---|
| `v_reading` | worked-out reading of a take, current or earlier | subject, module, station, path, letter, axis, num, txt, json, observed_at, observation, is_current, held (always `worked out`) |
| `v_now` | value a profile holds now | subject, module, station, path, letter, axis, num, txt, json, observed_at, observation, held (`stored`, `worked out` or `pooled`) |

In both, `station` is the module's sphere, `path` is the number and `letter` the Hebrew letter name of the path its readings
leave by, `txt` carries the level label of a level axis, and `held` says whether the value is `stored` (a row of `value`) or
`worked out` (a row of `w_value`; a `kept_stored` reading is `worked out` too, see above). `v_now` holds, once for each subject and key, what the opened profile holds: the stored values and
the worked-out readings of each module's current take, in one view. It follows the opened view's rule (a module's latest
take as a whole), which differs from `v_current` (the latest stored value of each key on its own). The view does not
state that rule in SQL: the rebuild records the opened view's own choice, one row of `w_stored` for each current stored
cell, taken from the opened document, and `v_now` joins on that record (decided under X20, 2026-12-20, in line with statement 28:
one place for the rule, `descent.passage`). So every row of `v_now`, stored or worked out, is as fresh as that subject's last
refresh: a value stored after it shows in `value` and `v_current` at once and in `v_now` after the next refresh. The plain
value table and `v_current` stay live. After a change of the registry (`axes.json`'s `held`, the tree, the item-to-module map or
`DROP_REMOVED`) `v_now` keeps showing the earlier classification of keys until `rebuild-readings --stale` is run: a key that
became worked out stays in the stored half and is missing from the worked-out half until then. Use `v_now` for
"what do people hold", `v_current` for "the latest thing stored under this key", `v_reading` with `is_current = 0` for
earlier takes.

**Keeping it fresh.** The server refreshes one subject's rows after each write that can change a reading: a finish, a birth
save, an About-you save, an explanation of a divergence. So does `python3 -m uprofile ingest` for each subject it wrote. A
refresh replaces the subject's rows and stamps `w_meta`. If a refresh fails, the person's request still succeeds, the
failure is logged, and `w_meta.stale` is set to 1 for that subject (tested). Find them, and everyone built under older reading
functions, with:

```sql
SELECT s.uid, m.stale, m.stale_note, m.as_of, m.versions FROM w_meta m JOIN subject s ON s.id = m.subject_id WHERE m.stale = 1;
```

```sh
cd modules/profile
python3 -m uprofile --db "$MC_PROFILE_DB" rebuild-readings                 # everyone
python3 -m uprofile --db "$MC_PROFILE_DB" rebuild-readings --subject S      # one subject
python3 -m uprofile --db "$MC_PROFILE_DB" rebuild-readings --stale          # never built, stale, or built under older functions
python3 -m uprofile --db "$MC_PROFILE_DB" rebuild-readings --as-of 2026-12-20
python3 -m uprofile --db "$MC_PROFILE_DB" drop-readings                     # drop the table and its two views
```

A subject is marked stale for `--stale` when it was never built, when its last refresh failed, or when what it was built under
has changed. What it was built under is the reading functions' versions and the registry sync (the digest of `axes.json`'s
`held`, the tree, the item-to-module map and the modules whose removed keys the opened view drops; the last is read from
`descent.passage.DROP_REMOVED` and is not stored in the database). So when a later group
makes a stored key a worked-out one, or changes the tree, `--stale` picks up everyone. A write whose refresh and stale mark
both fail, or that fails before it reaches the refresh, leaves the subject's earlier `w_meta` row as it was; the server
refreshes after the takes are stored even if a later step of the request fails, but a full `rebuild-readings` is what finds
a subject whose row was not touched.

When a reading function's `VERSION` is next raised, keep the earlier version callable. The opened view does not rework a take
recorded under an older version, so the table, like the app, would show no reading for those takes.

**The date.** A reading that depends on the date (the Jyotish running periods) is worked out as of the build date kept in
`w_meta.as_of`, and a subject's rows are as of the day they were last built. Nothing runs a rebuild on a timer; for today's
periods across everyone, run `rebuild-readings` that day (`--as-of` takes any date). The opened view the app shows is always as
of the day it is asked for.

**Bundles.** `export-bundle` leaves the w_ tables and the two tree tables out, and the three columns the registry sync fills at
import (`axis.held`, `item.module`, `module.leaves_by`), so a bundle written now is readable by the code from before the
readings table (decided under X20; §3.8); `import-bundle` makes them again from the answers
it loaded and, on PostgreSQL, runs `ANALYZE` (§3.8). If the readings of some subjects cannot be worked out during the import, it prints a warning, marks them stale and goes on (the runner store is still imported); `rebuild-readings --stale` tries them again.

**Dropping it.** `python3 -m uprofile --db "$MC_PROFILE_DB" drop-readings`, or in SQL:
`DROP VIEW v_now; DROP VIEW v_reading; DROP TABLE w_value; DROP TABLE w_take; DROP TABLE w_stored; DROP TABLE w_meta;`. The answers, the registry
and every output are untouched. While the tables are gone the server's refresh does nothing and logs nothing.
`rebuild-readings` makes the tables and views again and fills them.

**What was measured** (this machine; PostgreSQL 16 on the same host; the 313-person generated population of the data-store
review, 2026-12-20; the times are wall clock):

| | SQLite | PostgreSQL |
|---|---|---|
| Rows made for the 313 people | 59,803 `w_value`, 10,426 `w_take`, 25,102 `w_stored` (28,676 `w_stored` before group 6: the 31 removed Borderline keys are no longer shown, 3,574 fewer; 31,012 before group 5: the 16 removed PAS keys, 2,336 fewer; 57,979 `w_value` before the four Anima / Animus routing answers became readings) | the same |
| Full rebuild of 313 people (`rebuild-readings`) | 7.4 to 10.1 s (8.3 s and 10.1 s when re-measured on a busier machine, with `w_stored`; 7.1 s and 9.0 s for the two rebuilds of group 6) | 16.8 to 20.9 s (20.9 s when re-measured, same condition; 17.9 s and 18.7 s for the two rebuilds of group 6) |
| `import-bundle` of the 313-person bundle, with the rebuild and ANALYZE | n/a | 23 to 30 s (the profile store only; 30 s when re-measured with a bundle written by this tree) |
| One subject refreshed, through the app's store (median of 10) | 33 to 43 ms (re-measured: 36 and 43 ms) | 56 to 67 ms (re-measured: 56 and 67 ms) |
| The refresh call alone (median of 24 subjects) | 22 to 29 ms (re-measured: 29 ms) | 50 to 70 ms (re-measured: 70 ms) |
| Finish of a two-exam session with and without the refresh | 301 ms and 235 ms (median of 6 each). Run again on the merged tree (six finishes each, two runs, one subject, a busier machine): 268 and 234 ms with, 166 and 172 without | about 20 to 27 ms more: 167 and 171 ms with, 140 and 152 ms without (median of 72 finishes each, two runs, found in the review of this step; my first run of 6 each, 212 and 202 ms, was too small to show it). The refresh runs inside the request, so the person waits for it. Run again on the merged tree (same way): 310 and 296 ms with, 239 and 215 without. In each pair the run with the refresh came second and had more takes behind it, so these figures overstate the refresh and do not re-establish the 20 to 27 ms; the two rows above are the direct cost. |
| Size per person | 8.2 KB (9.3 KB with `w_stored`: 2.97 MB for 313 people, re-measured after group 5 with `dbstat`) | 27.1 KB after a fresh import, measured before `w_stored` and before the four new readings and not re-measured (22.4 KB after `VACUUM FULL`; refreshes leave dead rows until autovacuum) |
| The same population's `value`, `response` and `observation` tables per person | n/a | 153 KB |
| SQLite after `ANALYZE` (once; not done by any command) | question 4's second query, a join of two keys in `v_now`: 13 ms before and 13 ms after (with the first `v_now`, which tested the opened view's rule in SQL, it was 0.21 s, then 0.08 s) | n/a |

**Checked.** For every subject and every reading held `passage`, `v_now` equals what `query.opened` gives and what
`query --current` and `query --population KEY` give, on SQLite and on PostgreSQL: in tests over a generated population of 36
subjects built from scorer takes (`uprofile/tests/test_readings.py`) and of 34 people driven through the app
(`server/tests/test_readings_table.py`), and, as a one-off run on 2026-12-20, over the 313-person population: 63,013 cells in `v_now`
(34,337 worked out, 1,076 of them the four Anima / Animus routing answers, and 28,676 stored; 65,349 and 31,012 stored before group 5 made `pas` a finished group, whose 16 removed keys the opened view no longer shows) equal to the opened view on both databases, and equal to `query --current` and to
`query --population` for fifteen keys (the first of each module that has readings, and three PAS keys), with no difference. The 313 people were written before group 5, with every PAS key stored. Their rows were first built as an earlier store holds them (the code with `pas` taken out of `DROP_REMOVED`): 59,803 `w_value` rows and the 2,336 removed PAS cells in `v_now`. Opened by the code as it is now, all 313 were due for `rebuild-readings --stale` (the registry sync digest had changed); the command made their rows again (313 people, 59,803 rows, 7.2 s on SQLite), none was due after it, and the 16 removed PAS keys were no longer in `v_now`. `server/tests/test_readings_table.py` `PasKinds` does the same for people driven through the app (below). Group 6 (Borderline), the same way, on a copy of that population (2026-12-20; SQLite and a local PostgreSQL 16, equal): built as an earlier store holds it (`borderline` taken out of `DROP_REMOVED`), `v_now` held 63,013 cells and 3,574 of them were removed Borderline keys; opened by the code as it is now, all 313 were due for `rebuild-readings --stale`; the command made 59,803 rows (9.0 s on SQLite, 18.7 s on PostgreSQL); none was due after it, `v_now` held 59,439 cells (34,337 worked out, as before, and 25,102 stored, 3,574 fewer), no removed Borderline key was in `v_now` or `v_reading`, Borderline showed 9,753 worked-out cells and 2,590 stored ones (6,164 before), and `v_now` equalled the opened view, `query --current` and `query --population` for ten keys (the first of each module that has readings), with no difference. The 313 people were written before group 6, so their Borderline takes still hold every reading they stored; `w_value` is unchanged. `server/tests/test_readings_table.py` `BorderlineKinds` does the same for people driven through the app. Group 5b (PAS's 19 kept readings leave the take), the same way, on a copy of that population (2026-12-20, SQLite): built as group 5 holds it (the registry with the 19 rows marked), then opened by the code as it is now, all 313 were due for `rebuild-readings --stale`; the command made their rows again (8.1 s), none was due after it, and every count was the same as before it (59,803 `w_value`, 25,102 `w_stored`, 59,439 cells in `v_now`: 34,337 worked out and 25,102 stored; `w_take` 10,425 on this run), because the 313 people were written before group 5 and every take of theirs is old. `v_now` equalled the opened view for the 21 PAS keys for all 313 people (0 differences). `PasKinds` does the same for people driven through the app, with new takes (below). The tests also hold that a rebuild twice
and a drop then a rebuild give identical rows; that a finish, a birth save and an About-you save refresh that subject and no
other; that a refresh which fails (and one whose stale mark fails too) never fails the request; that the app never selects from the
readings table or its views; and that an old store (one written before this step, one written by the old build, commit
747e637) opens, migrates and reads as before, with the tables empty until the first rebuild.

**Fifteen questions, as SQL.** These are the fifteen questions of the data-store review (`insight_questions`). Each is ready to
paste into `psql` or the Supabase SQL editor, and each ran against the 313-person population on SQLite and on PostgreSQL; the
time is the median of five runs and the rows are what came back. The generated population has two birth charts only (Seattle and
Sydney), so the chart questions run but say nothing about charts; real people with the real chart engine are needed for that.
Question 8 reads the exam runner's store (`v_answer`, `v_exam_session`), which on Supabase is the same database.

**Question 1. How QCAE cognitive and affective empathy are spread across everyone, and how far apart they sit within a person**

One row per measure:

```sql
SELECT axis, count(*) AS people, min(num) AS lowest,
       round(CAST(avg(num) AS NUMERIC), 2) AS mean, max(num) AS highest
FROM v_now
WHERE axis IN ('qcae.cognitive', 'qcae.affective', 'qcae.split')
GROUP BY axis ORDER BY axis;
```

Measured on the 313-person population: SQLite 1 ms, 3 rows; PostgreSQL 9 ms, 3 rows.

How many people sit in each band of the split (each scale as a fraction of its range, cognitive minus affective; the cut points of 0.2 are an example):

```sql
SELECT CASE WHEN num < -0.2 THEN 'affective leads' WHEN num > 0.2 THEN 'cognitive leads' ELSE 'close' END AS band,
       count(*) AS people
FROM v_now WHERE axis = 'qcae.split' GROUP BY 1 ORDER BY 1;
```

Measured on the 313-person population: SQLite <1 ms, 3 rows; PostgreSQL 6 ms, 3 rows.

**Question 2. Whether RAADS-R total moves with QCAE cognitive empathy across people (a correlation)**

The correlation coefficient r (PostgreSQL also has corr(a.num, b.num)):

```sql
SELECT count(*) AS people,
       round(CAST((count(*) * sum(a.num * b.num) - sum(a.num) * sum(b.num)) /
             (sqrt(count(*) * sum(a.num * a.num) - sum(a.num) * sum(a.num)) *
              sqrt(count(*) * sum(b.num * b.num) - sum(b.num) * sum(b.num))) AS NUMERIC), 3) AS r
FROM v_now a JOIN v_now b ON b.subject = a.subject AND b.axis = 'raadsr.total'
WHERE a.axis = 'qcae.cognitive';
```

Measured on the 313-person population: SQLite 1 ms, 1 row; PostgreSQL 12 ms, 1 row.

**Question 3. SOI-R global and the desire-behaviour gap by gender identity and by sex at birth (About you)**

By gender identity:

```sql
SELECT g.txt AS gender_identity, count(*) AS people,
       round(CAST(avg(r.num) AS NUMERIC), 2) AS soir_global,
       round(CAST(avg(gap.num) AS NUMERIC), 2) AS desire_behaviour_gap
FROM v_now r
JOIN v_now g   ON g.subject = r.subject   AND g.axis = 'subject.gender_identity'
JOIN v_now gap ON gap.subject = r.subject AND gap.axis = 'soir.desire_behavior_gap'
WHERE r.axis = 'soir.global'
GROUP BY g.txt ORDER BY g.txt;
```

Measured on the 313-person population: SQLite 16 ms, 4 rows; PostgreSQL 24 ms, 4 rows.

By sex at birth:

```sql
SELECT s.txt AS sex_at_birth, count(*) AS people,
       round(CAST(avg(r.num) AS NUMERIC), 2) AS soir_global
FROM v_now r JOIN v_now s ON s.subject = r.subject AND s.axis = 'subject.sex_at_birth'
WHERE r.axis = 'soir.global'
GROUP BY s.txt ORDER BY s.txt;
```

Measured on the 313-person population: SQLite 9 ms, 4 rows; PostgreSQL 13 ms, 4 rows.

**Question 4. Chart placement against questionnaire results: Jyotish Moon sign or lagna, and the Babylonian Moon sign, against RAADS-R total or the Borderline coordinate**

Jyotish Moon sign against RAADS-R total:

```sql
SELECT m.txt AS jyotish_moon_sign, count(*) AS people,
       round(CAST(avg(r.num) AS NUMERIC), 1) AS mean_raadsr_total
FROM v_now m JOIN v_now r ON r.subject = m.subject AND r.axis = 'raadsr.total'
WHERE m.axis = 'jyotish.moon_sign'
GROUP BY m.txt ORDER BY m.txt;
```

Measured on the 313-person population: SQLite 2 ms, 2 rows; PostgreSQL 10 ms, 2 rows.

Babylonian Moon sign against the Borderline coordinate:

```sql
SELECT m.txt AS babylonian_moon_sign, count(*) AS people,
       round(CAST(avg(b.num) AS NUMERIC), 3) AS mean_borderline_coordinate
FROM v_now m JOIN v_now b ON b.subject = m.subject AND b.axis = 'borderline.coordinate'
WHERE m.axis = 'babylonian.moon_sign'
GROUP BY m.txt ORDER BY m.txt;
```

Measured on the 313-person population: SQLite 18 ms, 2 rows; PostgreSQL 11 ms, 2 rows.

**Question 5. Each person's rank within the population on any scale (own-population norms)**

RAADS-R total: the share of people at or below each person, highest first:

```sql
SELECT subject, num AS raadsr_total,
       round(CAST(CAST(rank() OVER (ORDER BY num) AS DOUBLE PRECISION) / count(*) OVER () AS NUMERIC), 3) AS share_at_or_below
FROM v_now WHERE axis = 'raadsr.total'
ORDER BY num DESC;
```

Measured on the 313-person population: SQLite 1 ms, 135 rows; PostgreSQL 5 ms, 135 rows (135 of the 313 have a RAADS-R take).

**Question 6. How scores change over retakes: first against latest QCAE cognitive, and a person's drift between sessions**

First take against the current take, for everyone who retook:

```sql
SELECT l.subject, f.num AS first, l.num AS latest, l.num - f.num AS change
FROM v_reading l
JOIN v_reading f ON f.subject = l.subject AND f.axis = l.axis AND f.is_current = 0
 AND f.observed_at = (SELECT min(x.observed_at) FROM v_reading x WHERE x.subject = l.subject AND x.axis = l.axis)
WHERE l.axis = 'qcae.cognitive' AND l.is_current = 1
ORDER BY l.subject;
```

Measured on the 313-person population: SQLite 3 ms, 26 rows; PostgreSQL 8 ms, 26 rows.

A person's drift: the change from each take to the next (the first take of a person shows no change):

```sql
SELECT subject, observed_at, num AS cognitive,
       num - lag(num) OVER (PARTITION BY subject ORDER BY observed_at) AS change_from_previous_take
FROM v_reading WHERE axis = 'qcae.cognitive'
ORDER BY subject, observed_at;
```

Measured on the 313-person population: SQLite <1 ms, 202 rows; PostgreSQL 2 ms, 202 rows.

**Question 7. Which question pairs most often disagree within the same person (Da'at's divergences), and on which constructs**

PostgreSQL (JSON functions):

```sql
SELECT d ->> 'construct' AS construct, d ->> 'id' AS question_pair, count(*) AS times
FROM v_now n, jsonb_array_elements(CAST(n.json AS JSONB)) AS d
WHERE n.axis = 'consistency.divergences'
GROUP BY 1, 2 ORDER BY times DESC, 1, 2;
```

Measured on the 313-person population: PostgreSQL 48 ms, 81 rows.

SQLite (JSON functions):

```sql
SELECT json_extract(j.value, '$.construct') AS construct, json_extract(j.value, '$.id') AS question_pair,
       count(*) AS times
FROM v_now n, json_each(n.json) AS j
WHERE n.axis = 'consistency.divergences'
GROUP BY 1, 2 ORDER BY times DESC, 1, 2;
```

Measured on the 313-person population: SQLite 99 ms, 81 rows.

**Question 8. Which questions are most often skipped, and where people abandon sessions**

Skipped answers by exam (the exam runner's store; on Supabase it is the same database):

```sql
SELECT exam, count(*) AS answers, sum(skipped) AS skipped,
       round(CAST(100.0 * sum(skipped) / count(*) AS NUMERIC), 1) AS percent_skipped
FROM v_answer GROUP BY exam ORDER BY percent_skipped DESC;
```

Measured on the 313-person population: SQLite 46 ms, 10 rows; PostgreSQL 24 ms, 10 rows.

Sessions by status, and how many answers an unfinished one had:

```sql
SELECT status, count(*) AS sessions, round(CAST(avg(answers) AS NUMERIC), 1) AS mean_answers
FROM v_exam_session GROUP BY status ORDER BY status;
```

Measured on the 313-person population: SQLite 6 ms, 2 rows; PostgreSQL 12 ms, 2 rows.

**Question 9. How individual RAADS-R or PAS items are answered across everyone**

RAADS-R: how each of the first three items is answered, with the module that files it:

```sql
SELECT i.module, a.item, a.txt AS answer, count(*) AS people
FROM v_item_answer a JOIN item i ON i.instrument = a.exam AND i.code = a.item
WHERE a.exam = 'RAADS-R' AND a.item IN ('1', '2', '3')
GROUP BY i.module, a.item, a.txt ORDER BY length(a.item), a.item, a.txt;
```

Measured on the 313-person population: SQLite 10 ms, 12 rows; PostgreSQL 8 ms, 12 rows.

PAS: how each of the first two PASQ items is answered:

```sql
SELECT a.item, a.txt AS answer, count(*) AS people
FROM v_item_answer a
WHERE a.exam = 'pasq' AND a.item IN ('1', '2')
GROUP BY a.item, a.txt ORDER BY length(a.item), a.item, a.txt;
```

Measured on the 313-person population: SQLite 11 ms, 4 rows; PostgreSQL 6 ms, 4 rows.

**Question 10. Who is in which Jyotish mahadasha on the build date, against SOI-R's desire-behaviour gap or the Borderline coordinate**

Mahadasha against both (the date is w_meta.as_of):

```sql
SELECT m.txt AS mahadasha, count(*) AS people,
       round(CAST(avg(gap.num) AS NUMERIC), 2) AS mean_desire_behaviour_gap,
       round(CAST(avg(b.num) AS NUMERIC), 3) AS mean_borderline_coordinate
FROM v_now m
LEFT JOIN v_now gap ON gap.subject = m.subject AND gap.axis = 'soir.desire_behavior_gap'
LEFT JOIN v_now b   ON b.subject = m.subject   AND b.axis = 'borderline.coordinate'
WHERE m.axis = 'jyotish.mahadasha'
GROUP BY m.txt ORDER BY m.txt;
```

Measured on the 313-person population: SQLite 35 ms, 2 rows; PostgreSQL 20 ms, 2 rows.

**Question 13. PAS primitive level against the Borderline coordinate**

PAS EI primitive level against the Borderline coordinate:

```sql
SELECT a.txt AS ei_primitive_level, count(*) AS people,
       round(CAST(avg(b.num) AS NUMERIC), 3) AS mean_borderline_coordinate
FROM v_now a JOIN v_now b ON b.subject = a.subject AND b.axis = 'borderline.coordinate'
WHERE a.axis = 'pas.ei.primitive'
GROUP BY a.txt ORDER BY a.txt;
```

Measured on the 313-person population: SQLite 12 ms, 4 rows; PostgreSQL 12 ms, 4 rows (run again after group 5, median of five; the same four rows on both: E 123 people, E+ 61, I 5, I+ 1).

**Question 15. Whether answer consistency relates to how extreme a person's scores are**

Distance of RAADS-R total from the mean, by band of Da'at's total consistency score (the cut points are an example):

```sql
SELECT CASE WHEN c.num >= 0.8 THEN 'high' WHEN c.num >= 0.6 THEN 'middle' ELSE 'low' END AS consistency_band,
       count(*) AS people,
       round(CAST(avg(abs(r.num - m.mean)) AS NUMERIC), 2) AS mean_distance_from_mean_raadsr
FROM v_now r
JOIN v_now c ON c.subject = r.subject AND c.axis = 'consistency.score.total'
CROSS JOIN (SELECT avg(num) AS mean FROM v_now WHERE axis = 'raadsr.total') m
WHERE r.axis = 'raadsr.total'
GROUP BY 1 ORDER BY 1;
```

Measured on the 313-person population: SQLite 2 ms, 2 rows; PostgreSQL 15 ms, 2 rows.

**Question 11. Where people sit on the six polar lines that one sphere makes (group 7)**

Since group 7 the six one-sphere lines are readings in the table: for each person who has a take of the home module, the line's record, as JSON.
How many people have each, how many are placed, and the mean position (PostgreSQL):

```sql
SELECT axis, count(*) AS people,
       count(*) FILTER (WHERE CAST(json AS JSONB) ->> 'placed' = 'true') AS placed,
       round(CAST(avg(CAST(CAST(json AS JSONB) ->> 'position' AS NUMERIC)) AS NUMERIC), 3) AS mean_position
FROM v_now
WHERE axis IN ('anima_animus.polar.mf', 'anima_animus.polar.draw', 'anima_animus.polar.face',
               'soir.polar.sex', 'raadsr.polar.senses', 'raadsr.polar.manner')
GROUP BY axis ORDER BY axis;
```

SQLite:

```sql
SELECT axis, count(*) AS people, sum(json_extract(json, '$.placed')) AS placed,
       round(avg(json_extract(json, '$.position')), 3) AS mean_position
FROM v_now
WHERE axis IN ('anima_animus.polar.mf', 'anima_animus.polar.draw', 'anima_animus.polar.face',
               'soir.polar.sex', 'raadsr.polar.senses', 'raadsr.polar.manner')
GROUP BY axis ORDER BY axis;
```

Measured on the 313-person population (2026-12-20, median of five): SQLite 4.5 ms, PostgreSQL 17.3 ms, the same 6 rows on both: MF 269 people, 186 placed, mean -0.078; DRAW 269, 194, -0.174; FACE 269, 194, 0.447; MANNER 231, 231, 0.200; SENSES 231, 231, -0.483; SEX 227, 227, -0.068.

The masculine-to-feminine line against gender identity (MF, people for whom it is placed; PostgreSQL, then the SQLite form of the same):

```sql
SELECT g.txt AS gender_identity, count(*) AS people,
       round(CAST(avg(CAST(CAST(m.json AS JSONB) ->> 'position' AS NUMERIC)) AS NUMERIC), 3) AS mean_mf
FROM v_now m JOIN v_now g ON g.subject = m.subject AND g.axis = 'subject.gender_identity'
WHERE m.axis = 'anima_animus.polar.mf' AND CAST(m.json AS JSONB) ->> 'placed' = 'true'
GROUP BY g.txt ORDER BY g.txt;
```

```sql
SELECT g.txt AS gender_identity, count(*) AS people, round(avg(json_extract(m.json, '$.position')), 3) AS mean_mf
FROM v_now m JOIN v_now g ON g.subject = m.subject AND g.axis = 'subject.gender_identity'
WHERE m.axis = 'anima_animus.polar.mf' AND json_extract(m.json, '$.placed') = 1
GROUP BY g.txt ORDER BY g.txt;
```

Measured on the 313-person population: SQLite 6.9 ms, PostgreSQL 13.2 ms, the same 4 rows on both: man 81 people, -0.667; non-binary 11, -0.353; unknown 20, -0.227; woman 74, 0.587.

**Question 16. Where people sit on all 21 polar lines, and how often a position is made without one of its spheres (group 8)**

Since group 8 the 15 lines that draw on several spheres are in the table too, as `polar.<line>` with `held = 'pooled'` (§3.10): the position the Yesod
gather pools from the shares, for each person who has at least one share of the line. With the six lines of question 11 that is all 21. How many people
have each, how many are placed, and the mean position (PostgreSQL, then SQLite):

```sql
SELECT axis, count(*) AS people,
       count(*) FILTER (WHERE CAST(json AS JSONB) ->> 'placed' = 'true') AS placed,
       round(CAST(avg(CAST(CAST(json AS JSONB) ->> 'position' AS NUMERIC)) AS NUMERIC), 3) AS mean_position
FROM v_now
WHERE axis IN ('anima_animus.polar.mf', 'anima_animus.polar.draw', 'anima_animus.polar.face', 'soir.polar.sex', 'raadsr.polar.senses', 'raadsr.polar.manner', 'polar.people', 'polar.ease', 'polar.open', 'polar.read', 'polar.feel', 'polar.bonds', 'polar.fits', 'polar.self', 'polar.mood', 'polar.stress', 'polar.mind', 'polar.heart', 'polar.focus', 'polar.change', 'polar.care')
GROUP BY axis ORDER BY axis;
```

```sql
SELECT axis, count(*) AS people, sum(json_extract(json, '$.placed')) AS placed,
       round(avg(json_extract(json, '$.position')), 3) AS mean_position
FROM v_now
WHERE axis IN ('anima_animus.polar.mf', 'anima_animus.polar.draw', 'anima_animus.polar.face', 'soir.polar.sex', 'raadsr.polar.senses', 'raadsr.polar.manner', 'polar.people', 'polar.ease', 'polar.open', 'polar.read', 'polar.feel', 'polar.bonds', 'polar.fits', 'polar.self', 'polar.mood', 'polar.stress', 'polar.mind', 'polar.heart', 'polar.focus', 'polar.change', 'polar.care')
GROUP BY axis ORDER BY axis;
```

Measured on a copy of the 313-person population (2026-12-26, median of five): SQLite 15.8 ms, PostgreSQL 42.1 ms, the same 21 rows on both. The 15 pooled
lines, people with the line and placed (after X30 and a rebuild; 3,244 placed, 351 fewer than before it): bonds 279 / 218, care 279 / 212, change 304 / 232, ease 286 / 208, feel 295 / 234, fits 304 / 217, focus 286 / 237,
heart 300 / 206, mind 296 / 149, mood 279 / 214, open 303 / 204, people 286 / 247, read 305 / 229, self 279 / 223, stress 290 / 214; mean positions from
-0.546 (mind) to 0.415 (bonds). The six lines are as in question 11. (Plain `LIKE 'polar.%'` instead of the list reads the whole view and took 660 ms on SQLite.)

The same lines, with how many are made without a sphere that asks on them (the `missing_sphere` mark of T5), and how many of those are placed anyway
(PostgreSQL, then SQLite):

```sql
SELECT axis, count(*) AS people,
       count(*) FILTER (WHERE CAST(json AS JSONB) ->> 'placed' = 'true') AS placed,
       count(*) FILTER (WHERE jsonb_array_length(CAST(json AS JSONB) -> 'missing_sphere') > 0) AS with_a_sphere_missing,
       count(*) FILTER (WHERE CAST(json AS JSONB) ->> 'placed' = 'true'
                          AND jsonb_array_length(CAST(json AS JSONB) -> 'missing_sphere') > 0) AS placed_with_one_missing
FROM v_now WHERE held = 'pooled'
GROUP BY axis ORDER BY axis;
```

```sql
SELECT axis, count(*) AS people, sum(json_extract(json, '$.placed')) AS placed,
       sum(json_array_length(json_extract(json, '$.missing_sphere')) > 0) AS with_a_sphere_missing,
       sum(json_extract(json, '$.placed') AND json_array_length(json_extract(json, '$.missing_sphere')) > 0) AS placed_with_one_missing
FROM v_now WHERE held = 'pooled'
GROUP BY axis ORDER BY axis;
```

Measured on the same copy: SQLite 9.9 ms, PostgreSQL 71.4 ms, the same 15 rows on both. Of the 4,371 pooled rows (306 people), 1,254 are made without a sphere that
asks on the line and 405 of those are placed anyway (756 before X30); for example `polar.read` 305 people, 229 placed, 132 with a sphere missing, 56 of them placed;
`polar.bonds` and `polar.self` 279 people each, 41 with a sphere missing, none placed. The spheres named as missing, counted over the 1,254 rows: RAADS-R 521, PAS 501, Borderline 242, QCAE 200, Anima / Animus 198 (a row can name more than one). The `pooled` rows of `v_now` are those of a gather with every gate open (the opened view has no gates). The mark is not a verdict: a position placed on fewer spheres' answers is placed by the rule of T5, and says which sphere it lacks.

**Not answerable yet.** Three of the fifteen, and one part of question 15:

- **Question 12. Which insight rules fire most, and for whom.** The insights are worked out for each request and not stored anywhere. The table holds readings, not the rules that fired. Recording the fired rule ids with each rebuild is a later step.
- **Question 15, the birth-time uncertainty part.** The minutes of uncertainty are not a reading in the table; the Jyotish take's confidence is derived from them only when they were given. The 313-person population has two charts, so this was not tried.
- **Question 14. How close a person's own masculine-to-feminine rating is to an observer's (anima_animus.polarity.gap).** No observer answers exist for real people: the observer invitation is not built. The reading is made only where an observer's form was given.

### 3.11 Speed

Where the time goes is not the arithmetic: it is the same work done again. These are the things that are kept, for how
long, and what makes each one refresh (2026-12-26, `CHANGELOG.md`). Nothing is kept from one request to the next of a person's profile.

| Kept | Where | Until |
|---|---|---|
| `registry/axes.json`, `visualizer/schema/profile.schema.json` (`registry.load_data`, `export.load_schema`), as `tree.json` already was | the process | the file's modification time or size changes: the next call reads it again |
| The PASQ key files (`pas/pasq.py`), the schema's allowed symbols (`pas/observe.py`), the insights rule and lexicon files and the write-up templates (`insights.engine.read_json`) | the process | the same |
| The registry sync digest (`registry._sync_digest`), for the registry's own loaded objects only | the process | the file, the tree, the item map or `DROP_REMOVED` gives a different object, or `SYNC_VERSION` changes. A registry a caller hands to `sync` is never remembered |
| The pivot-view SQL (`views.pivot_sql`) | the process | the store's modules or axes differ: it is asked of every store each time and kept for the same rows |
| The Axis objects of a store (`registry._axis_of`), one for each stored `axis` row | the process | the row's values differ (a row read from the store each open; nothing writes an attribute of an Axis) |
| The exam runner's profile values (`Runner._profile_once`) | one call that writes answers only (an answer, the export's loop), one thread, one account | the end of that call |
| A session's frozen question list, parsed (`_sequence` in `server/examrunner/runner.py`) | the process, up to 64 texts | the session's stored text differs |

A caller must not change what these give: the files and the SQL are shared. A test that wants a changed registry copies it first
(`copy.deepcopy(registry.load_data())`). A file rewritten with the same size inside the file system's clock tick (a few
milliseconds) is not seen as changed.

The rest is done once instead of more than once: an answer reads the stored answers once (`Runner.answer` hands them from the
save to the next question); `App._exam_profile_values` takes one snapshot; the exam server migrates, syncs and checks the views of a store file once per process
(`ProfileStore` in `server/examrunner/pipeline.py`, pull request #11; a deleted or replaced file is set up again); the polar
table reads everyone's `subject.*` keys in one query (`v_current` ranks the whole store, so a query for each person read it all
again each time); `descent/passage.py` copies an opened view with a small copy of dicts, lists and plain values (anything else
by `copy.deepcopy`); `polar/score.py` makes each view line's items and pulls once. A SQLite store is still opened for each use:
a kept connection was tried by the audit and not taken (see `CHANGELOG.md`).

## 4. Ingest

| Kind | Detected by | Becomes |
|---|---|---|
| `observation` | `observation` or `values` | One take of the module its keys belong to (`--module` when there are none). `history` takes are stored as earlier takes; `key_meta` keys as key observations; `responses` / `items` as responses. This is the output of every scorer (`python3 -m pas|qcae|raadsr|soir|anima_animus|borderline score`) and of `python3 -m consistency check`. |
| `snapshot` | `modules` and `as_of` | Every module block as above, then a saved snapshot pinned to those observations when it has `snapshot_id` (its notes kept). |
| `jyotish` | `profile` with `positions` or `mahadashas` | `jyotish.py --out`: values from `profile`, plus every point of the `positions` table the profile block does not already hold, as `jyotish.positions.<point>` (`lon`, `sign_pos`, `nakshatra`, `pada`, `retro`; schema `$defs/position`), so the resolver's metals and sky read Mars through Saturn and the nodes through the gather; `extra` from the rest except the point table and the subject's name; dated lists to `time_window`. Observation: `jyotish.py`, `engine`, `computed`, items 5 of 5, `as_of` and `ayanamsa` from the output, `--observed-at` (default now), `--birth-time-uncertainty-min` (sets confidence by `clarity-and-scene.md` §2.5), `--birth-time-sources`. |
| `babylonian` | `tradition` `babylonian` (tested before `jyotish`, whose shape it shares) | `python -m babylonian chart --out`: values from `profile`, plus every body of `positions` the profile block does not hold, as `babylonian.positions.<Body>` (`lon`, `sign`, `akkadian`, `deg`, `retro`, `sign_uncertain`; schema `$defs/babylonian_position`); `extra` from the rest of the document, `positions` included, except `profile`, `observation` and the subject's name. Observation: `babylonian`, `engine`, `computed`, with confidence and items answered of 3 from the engine's `observation` object (else by `input_level`: 0.35, 0.45, 0.55 and 1, 2, 3), `input_level`, `--observed-at` (default now). A later Jyotish reading does not replace the stored take; the gather leaves it out (`modules/descent`). |
| `journal` | `namespace` `journal` and `profiles` | One writer's block of `intake stats --journal` (`--writer` when there are several). Observed at `journal.last` unless `--observed-at`. With `entries` (`--entries`), the entries are stored as answer rows (instrument `journal`, codes `<n>.<field>`) and no count is stored; the counts that are read are worked out when the vessel is opened. Without `entries`, `journal.entries_count`, `journal.words` and `journal.span_days` are stored (since 2026-12-13, T11 of docs/OPEN-ITEMS.md; the other counts were stored before). The observation records `readings_version`, the version of `modules/intake/readings.py`. |
| `intake` | `format` `analysis-reader`, or `chunks` and `messages` | The chat intake manifest as `intake.messages`, `.coverage`, `.chunks_total`, `.actors`, `.first_day`, `.last_day`. `intake.span_days` was stored too until 2026-12-13; it is now worked out from the two days when the vessel is opened. The observation records `readings_version`, as for `journal`. |
| `responses` | `--kind responses` only | Consistency-format answers (`exam → item → answer`); one `responses` observation per exam. A part beside the answer (`before_16`) is stored as item `<item>.<part>`. |

- **Append-only.** An observation is identified per subject by its `observation_id`, or by a
  hash of its content when it has none. Ingesting the same content again changes nothing.
  Different content under a stored id is refused; a correction or a retake is a new
  observation. The design follows the architecture council (`tree.json` `ruling.descent`: "the
  append-only store").
- **A module writes only its own namespace.** A value whose key belongs to another module is
  refused (`docs/audit/council/resolution.md` §4.4, Writes).
- Times are stored in UTC. A file either goes in whole or not at all.

## 5. Export

### 5.1 As of a date

For each module, among its takes observed on or before the as-of date (by UTC date):

- the latest take gives `observation` and `values`;
- earlier takes give `history`, oldest first, with their own values;
- for each key with key observations, the latest gives the key's value and its `key_meta`
  (unless the module's latest take is newer and carries the key);
- `extra` is the latest take's, with the dated lists and item maps put back.

`snapshot_id` is `snap-<subject>-<as_of>`; `previous_snapshot_id` is the latest saved snapshot of
the subject with an earlier as-of date. `--save` records the snapshot and pins it to the
observations used. `--snapshot UID` rebuilds a saved snapshot from exactly its pinned
observations, so later and backdated takes do not change it.

### 5.2 Filled values

- **Confidence.** The schema requires it. When a producer gave none, the module default of
  `clarity-and-scene.md` §2.5 is written (Jyotish from the birth-time uncertainty when given) and
  the observation gets `confidence_basis`. A module without a default gets 1.0 with that basis
  marked proposed. The store keeps the null.
- **Retake count.** When not given: the number of earlier takes of the module for the subject
  (for a key observation, earlier key observations of the key).

### 5.3 Schema fit

By default the export validates against `profile.schema.json`, read at run time, so the store
follows the schema as it changes. A key the schema does not accept for its module is moved to
`modules.<m>.extra.values_outside_schema`; a module the schema does not have (today `clarity`)
is left out, and `insights` (Malkhut's record) is never exported as a source. Both are reported
on stderr.
`--loose` keeps them in place (the output may then not validate).

### 5.4 Pre-ruling names

`--pre-ruling-names` writes the five renamed keys under the names used before the decisions
council's renames (`journal.word_count`, `journal.entry_count`,
`borderline.cptsd.affect_regulation`, `.relationship_difficulty`,
`borderline.icd11.borderline_pattern`), for a reader or file that still has them. The schema,
the samples and the insights rules now use the ruled names, which are the default. The pinned
export of `sample_full.json` equals the sample, and `insights run` on it gives byte-identical
output to `insights run` on the sample.

## 6. The seam for the relay and the gather

The architecture council places the Tiferet relay and the Yesod gather in a proposed
`modules/descent/` package, as pure functions over the store's snapshot
(`docs/audit/architecture-council/resolution.md` §2). This module implements none of it: no
gates, routing, merging or as-of re-reading of Jyotish periods. What it gives that layer:

- `uprofile.store.Store` with the three calls the council binds to:
  `append(subject_id, namespace, observation)`, `snapshot(subject_id, as_of)` (a
  `profile.schema.json` document) and `observation(id)`;
- each namespace's station and route (`Store.routes()`), each key's station
  (`Store.key_station(key)`, `axis.station`), both synced from `tree.json`;
- `Store.provenance(id)`: namespace, station, route and the fields of `tree.json`
  `ruling.provenance_fields`;
- the scale fields the gather carries as `measure` stay on the observation (`meta`), and the
  export writes them on `observation` as the schema has them.

## 7. Tests

From `modules/profile/`: `python3 -m unittest discover -s uprofile/tests -t . -v`. With
`UPROFILE_TEST_PG` set to a PostgreSQL URL whose user may create databases
(`postgresql://postgres@127.0.0.1:5432/postgres`), the PostgreSQL cases run too.
CI runs them and then ingests `sample_full.json`, exports it, and runs `insights run` on the
export (`.github/workflows/ci.yml`, step "Universal Profile store tests").

- Registry: every key in the schema, the module documents (`insights.keys.doc_keys`), the
  rules, the samples and the draft instruments is registered; schema enumerations equal the
  registry levels; module parameters equal the clarity tables; stations and routes equal
  `tree.json`; the council renames are aliases; sync keeps ids and refuses level reorders;
  typed encoding round-trips.
- Store: the pinned export of each sample equals the sample; as-of selection, history,
  key observations, computed retake counts and default confidence; pinned snapshots ignore
  later and backdated takes; the snapshot chain; append-only refusal with rollback; Jyotish
  engine output with its windows; journal stats; consistency check output; intake manifest;
  responses; scorer item maps; keys outside the schema; namespace refusal; `insights` never
  exported.
- Scorers: each scorer module built alongside this one (PAS, QCAE, RAADS-R, SOI-R,
  Anima / Animus, Borderline) is run on its own fixture; the outputs are ingested together and
  the export validates.
- Command line: ingest, export, schema validation, `insights run` on the export, and equality
  with the sample's insights output under `--pre-ruling-names`.
- The readings table (`test_readings.py`; server `test_readings_table.py`, §3.10): `v_now` equals the opened view and the
  query command for every subject and key over a generated population of 36 (uprofile) and of 34 people driven through
  the app (server), on SQLite and, with `UPROFILE_TEST_PG_ALL=1`, on PostgreSQL; a rebuild twice and a drop then a rebuild give
  identical rows; one subject's refresh leaves the others; a stale mark and `--stale`; the date and `--as-of`; the tree and
  registry tables equal `tree.json` and the registry; `v_now` joins on the recorded stored cells (`w_stored`) and its SQL holds no rule of its own, and a value stored after a refresh shows in the value table at once and in `v_now` after the next refresh; the four Anima / Animus routing answers are worked-out readings in `v_now`; the bundle leaves the tables and the three sync-filled columns out, says schema 2, and the import makes them again; the
  two old stores (before this step, and the old build) open, migrate and read as before; a finish, a birth save, an
  About-you save and an explanation refresh the subject; a failed refresh never fails the request; the app never reads the table.
- Durability, views, growth and transfer (`test_durable.py`): WAL, foreign keys and busy timeout;
  versioned, atomic, idempotent migrations; whole-or-nothing documents and pipeline stages;
  retakes kept; a second writer waits; online backup and restore; every view, labels, pivots, the
  index in the query plan, the `query` command and its read-only connection; a new instrument end
  to end; bundle round trips SQLite → SQLite (byte-identical re-export, equal exports, pinned
  snapshot) with the runner's tables, tampering and non-empty targets refused; on PostgreSQL, the
  bundle both ways and the whole store.

## 8. Assumed here (proposed)

- The package name `uprofile` and its place under `modules/profile/`.
- Type, unit, aggregation and retest of each axis where a document does not state them; the
  `status` column marks them.
- Canonical names follow `docs/audit/decisions-council/rulings.json`, which is itself proposed.
- PAS levels include the PASQ tie symbols (X, Y, Z) and the middle band `o`, as the PAS scorer
  and the schema now write them.
- Observation ids are unique per subject; an observation without one is identified by a hash of
  its content.
- Default observation times: now for a Jyotish run, `journal.last` for journal stats, the last
  chunk day for an intake manifest.
- The confidence filled on export, and 1.0 for a module without a default.
- `values_outside_schema` as the place for keys the schema does not accept.
- Several observer ratings of `anima_animus.polarity.observer`: the latest is exported. The
  draft instrument names the mean of observers.

## 9. Decisions for the owner

1. Narrow typed rows (chosen) against per-module wide tables (18% smaller, a migration per key).
2. The population index `value(axis_id, num)`: created (migration 2), measured at 27% on top of
   the narrow store (§3.3). Drop it with a migration if storage matters more than population queries.
3. Several observers for one polarity rating: latest (now) or mean.
4. Whether to keep `--pre-ruling-names` now that the renames are applied in the schema, the
   samples and the insights rules.
5. Whether a `clarity` module belongs in `profile.schema.json`, if the resolver is to write
   `clarity.*` observations to the store.
