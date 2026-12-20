# Universal Profile store (modules/profile)

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth statement: "should be no values outside" the
> registry). `registry/axes.json` holds 361 axes (288 before; 360 until 2026-12-13, when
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
| `ingest FILE…` | Store documents (§4). `--kind` names the kind when detection cannot; `--subject` names the subject when the document does not. |
| `export` | Write a profile snapshot (§5). `--as-of D`, or `--snapshot UID` to rebuild a saved one; `--save` records it; `--loose` keeps keys and modules the schema does not name; `--pre-ruling-names` writes the old key names (§5.4). Exit 1 when the output does not validate. |
| `axes [--module M] [--format md\|json]` | The axis registry as stored. |
| `series --subject S KEY` | One key's values over time, with the observation each came from. A reading worked out at a passage (held `passage`) is answered as `query --history` answers it: each take opened, so a take that does not store the reading gets it from its home module's `readings.py` (since 2026-12-13, group 2). |
| `subjects` | Subjects, observations per module, saved snapshots. |
| `schema --dialect sqlite\|postgres` | The DDL. |
| `bench SNAPSHOT… [--subjects N]` | The storage comparison of §3.3 on any snapshot. |
| `query [SQL] [--current\|--history KEY\|--answers\|--population KEY\|--pivot M\|--views]` | Read-only SQL, or a named question over the views (§3.5-3.6). `--subject`, `--module`, `--exam`, `--min`, `--max`, `--equals` narrow it; `--format table\|csv\|tsv\|json`. A reading the registry holds as `passage` is answered by opening the vessels (`descent.passage.open_snapshot`), as of `--as-of` (default today). |
| `export-bundle -o DIR [--runner-db R]` | Every table as JSONL, the registry and checksums (§3.8); with `--runner-db`, the exam runner's store too. |
| `import-bundle DIR [--runner-db R]` | Load a bundle into empty stores, SQLite or PostgreSQL (§3.8). |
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
  `passages` row marked `kept_stored` is a reading its function makes but a new take still stores, for the
  reason the row gives (since group 5, 19 PAS rows carry it: a later key observation covers a take's own value, so the take keeps it; no Jyotish row carries it since X17, so the
  export no longer lists the dated readings' value on the take's own date). Borderline's scorer, a later group's, still stores its own. For a chart take stored with a
  pointer to the birth observation (`birth_observation`), the ingest follows the pointer in the store to check
  that the readings made from the birth latitude come back equal before it leaves them out. The take's side
  block keeps no copy of the birth input when it has the pointer (X18); a take without the pointer keeps it.

The registry also holds a list `passages`: one row per `passage` key, with its home, what it is made from,
its function (`<module>.readings.work_out`) and that function's version. A row may also carry `not_made` (the function does not make the reading yet; none since X13) or `kept_stored` (see above; the 19 PAS rows since group 5, none for Jyotish since X17). Each row's station and channel are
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
`journal.*`, `subject.*`, `clarity.*` …, status `proposed`), else with a type read from the value (status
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
module(code, station, route, doc, retest_interval_days, default_confidence, half_life_days, items_total)
axis(id, key, module, station, value_type, levels, min_value, max_value, unit, aggregation,
     retest, time_window, status, source)
axis_alias(alias, axis_id, pre_ruling, source)
axis_level(axis_id, idx, label)                                WITHOUT ROWID   (migration 2)
subject(id, uid, synthetic, created_at)
instrument(id, name, version)
observation(id, uid, subject_id, module, role, instrument_id, observed_at, confidence, retake_count,
            rater, source, items_answered, items_total, meta, extra, origin, content_hash, ingested_at)
value(observation_id, axis_id, num, txt, jsn)                  WITHOUT ROWID
item(id, instrument, code)
response(observation_id, item_id, num, txt, answered_at)       WITHOUT ROWID
time_window(observation_id, kind, seq, label, start_date, end_date)   WITHOUT ROWID
snapshot(id, uid, subject_id, as_of, previous_uid, meta, created_at)
snapshot_member(snapshot_id, observation_id)                   WITHOUT ROWID
schema_migration(version, name, applied_at)
store_meta(key, value)                                         (migration 2: the pivot views' hash)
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
code (raise the number) syncs every store once more. `registry.sync(conn, force=True)` writes regardless. Axis ids never change. A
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
(`INTEGER PRIMARY KEY` / `BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY`) and
`{without_rowid}` (` WITHOUT ROWID` / nothing). Numbers are `DOUBLE PRECISION`, flags `SMALLINT`,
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
| `pivot_<module>` | observation of the module | subject, observation, role, observed_at, confidence, then one column per axis of the module, named by the key without the module prefix (`cognitive`, `"dsm.1"`); a key whose remainder clashes with a leading column keeps its full name (`"intake.subject"`) |

`v_current` is the latest value of each axis; the profile snapshot (§5) instead takes each
module's latest take as a whole. The pivot views are generated from the registry
(`uprofile/views.py`) and rebuilt only when it changes (a hash in `store_meta`). The exam runner's
store has `v_answer` (every answer with its subject and session) and `v_exam_session`.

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
`readings.py`. Every other key comes from the views as before.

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
the row counts, then syncs the registry. SQLite → SQLite, SQLite → PostgreSQL and back are
lossless: re-exporting gives byte-identical table files (tested). Every table of both stores must
be listed in `bundle.py`; a test fails when a new table is not.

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
