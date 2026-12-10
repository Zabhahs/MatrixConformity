# Universal Profile store (modules/profile)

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
| `series --subject S KEY` | One key's values over time, with the observation each came from. |
| `subjects` | Subjects, observations per module, saved snapshots. |
| `schema --dialect sqlite\|postgres` | The DDL. |
| `bench SNAPSHOT… [--subjects N]` | The storage comparison of §3.3 on any snapshot. |

The store is `--db` (default `$UPROFILE_DB`, else `profile.sqlite` in the current directory).

## 2. The axes

Every dimension the system measures is one row of the registry, 258 in all (the twelve `subject.birth.*` keys the exam runner writes included). Source:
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
- **source**: the document or code that names it.

Modules carry the retest interval `T_m`, default confidence, recency half-life and item count of
`clarity-and-scene.md` §2. A test checks them against `modules/visualizer/maps/clarity.json`.

### 2.1 Modules, stations and routes

A module's station and route are read from `modules/structure/tree.json` (`ruling.namespace_stations`,
`ruling.routes`, plus Tav, 10) each time the registry syncs; `axes.json` holds the same values as a fallback.

| Module | Station | Route | Axes | `T_m` days | Default confidence | Half-life days |
|---|---|---|---|---|---|---|
| `subject` | Keter | 4 9 10 | family `subject.*` | | | |
| `jyotish` | Chokhmah | 14 9 10 | 19 | sources | 1 − 0.6 · min(1, u / 120); 0.925 at u = 15 | none |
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
```

- **Observation** is one administration of an instrument or one engine run (`role` `take`), a
  key observed apart from its module's take, such as the observer's polarity rating (`key`), or
  answers not yet scored (`responses`). Provenance is stored once here, not on every value:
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
  table and are put back in `extra` on export. RAADS-R's per-item records carry scoring
  details and stay in `extra`.
- **Time window** holds the Jyotish engine's dated lists (`mahadashas`,
  `antardashas_in_current_md`, `pratyantardashas_in_current_ad`, `saturn_transits`,
  `sade_sati_cycles`), so a query can ask who is in which period on a date. Export puts them
  back in `extra` in the engine's shape.
- **Snapshot** records an exported or ingested snapshot and pins the observations it holds.

The registry tables are synced from `axes.json` on every open. Axis ids never change. A
level list may only grow at the end, because stored values are level indexes; a sync that would
reorder levels stops with an error naming the axis.

### 3.2 Why narrow and typed

- The axes are many (258, with open families under Borderline, intake and journal) and every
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
(265 values) of `sample_full.json`, copied for 1,000 subjects, stored four ways in SQLite and
vacuumed. Module `extra` blocks are left out of all four.

| Layout | Bytes per subject | Bytes per value | vs narrow |
|---|---|---|---|
| **narrow typed (this store)** | 13,382 | 50.5 | 1.00 |
| wide: one table per module, one column per key | 11,026 | 41.6 | 0.82 |
| JSON: one row per observation, values as a JSON object | 21,262 | 80.2 | 1.59 |
| EAV with string keys and JSON text values, keyed by (subject, key, time) | 50,532 | 190.7 | 3.78 |

In the narrow layout the value table is 9.8 KB per subject, of which 5.2 KB is JSON values
(`symbol.active`, `consistency.divergences`, the feed values, the positions). The wide layout is
18% smaller, because a key costs nothing in a row. It needs a migration for every new key and
every open-family member (`borderline.features.*`, `intake.rel.<actor>.*`), a column per key
even where most takes leave it empty, separate tables for key-level observations, and a union
across the module tables for any question over modules. The JSON layout repeats every key name
in every row and cannot be indexed by axis without JSON functions. String-keyed EAV repeats subject,
module, key and time in every row and in its index.

An index on `value(axis_id, num)` would answer population questions ("everyone with
`raadsr.social_relatedness` ≥ 31") without a scan. On the benchmark it adds 3.6 KB per subject,
37% of the value table. It is not created.

### 3.4 PostgreSQL

The migrations use the subset both share. Two placeholders are rendered per dialect: `{pk}`
(`INTEGER PRIMARY KEY` / `BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY`) and
`{without_rowid}` (` WITHOUT ROWID` / nothing). Numbers are `DOUBLE PRECISION`, flags `SMALLINT`,
times ISO-8601 `TEXT` in UTC (`YYYY-MM-DDTHH:MM:SSZ`, which sorts as time), JSON `TEXT` (a later
migration may make `jsn`, `meta` and `extra` `JSONB`). Upserts use `ON CONFLICT … DO UPDATE`.
`python3 -m uprofile schema --dialect postgres` prints the DDL. The connection layer is SQLite
only today.

## 4. Ingest

| Kind | Detected by | Becomes |
|---|---|---|
| `observation` | `observation` or `values` | One take of the module its keys belong to (`--module` when there are none). `history` takes are stored as earlier takes; `key_meta` keys as key observations; `responses` / `items` as responses. This is the output of every scorer (`python3 -m pas|qcae|raadsr|soir|anima_animus|borderline score`) and of `python3 -m consistency check`. |
| `snapshot` | `modules` and `as_of` | Every module block as above, then a saved snapshot pinned to those observations when it has `snapshot_id` (its notes kept). |
| `jyotish` | `profile` with `positions` or `mahadashas` | `jyotish.py --out`: values from `profile`, plus every point of the `positions` table the profile block does not already hold, as `jyotish.positions.<point>` (`lon`, `sign_pos`, `nakshatra`, `pada`, `retro`; schema `$defs/position`), so the resolver's metals and sky read Mars through Saturn and the nodes through the gather; `extra` from the rest except the point table and the subject's name; dated lists to `time_window`. Observation: `jyotish.py`, `engine`, `computed`, items 5 of 5, `as_of` and `ayanamsa` from the output, `--observed-at` (default now), `--birth-time-uncertainty-min` (sets confidence by `clarity-and-scene.md` §2.5), `--birth-time-sources`. |
| `journal` | `namespace` `journal` and `profiles` | One writer's block of `intake stats --journal` (`--writer` when there are several). Observed at `journal.last` unless `--observed-at`. |
| `intake` | `format` `analysis-reader`, or `chunks` and `messages` | The chat intake manifest as `intake.messages`, `.coverage`, `.chunks_total`, `.actors`, `.first_day`, `.last_day`, `.span_days`. |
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

From `modules/profile/`: `python3 -m unittest discover -s uprofile/tests -t . -v`.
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
2. Whether to add the population index `value(axis_id, num)`.
3. Several observers for one polarity rating: latest (now) or mean.
4. Whether to keep `--pre-ruling-names` now that the renames are applied in the schema, the
   samples and the insights rules.
5. Whether a `clarity` module belongs in `profile.schema.json`, if the resolver is to write
   `clarity.*` observations to the store.
