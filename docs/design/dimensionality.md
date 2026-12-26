# Dimensionality: what the data is at every stage

Internal document, written for the owner (VISION.md, fourteenth statement). It follows one person's
data from the "About you" screen and the first answer to the scene the renderer draws. At each
stage it gives the same four parts: what comes in, what is done to it, what goes out, and how many
values go in and come out. Every count was taken from a file or from a read-only run, and the
file is named next to it. Nothing here changes code.

The companion document, [`axes.md`](axes.md), lists every profile key one by one.

## The answer in short

- **Where the information comes from.** The app can ask **465 questions** across 11 exam
  definitions (`modules/exams/defs/*.json`). Twelve of them are RAADS-R cover fields that no scorer
  reads, so at most **453 answers** reach a scorer. Add the "About you" screen (birth date, time and
  place, sex at birth, gender identity) and, for the chart engines, three numbers: the birth
  instant, latitude and longitude.
- **What the scorers make of it.** The registry
  (`modules/profile/uprofile/registry/axes.json`) defines **288 profile keys**. Only **97** of them
  are psychological values measured directly from the app's own questions. Two sum-to-one
  constraints in the Anima/Animus stage shares (a set of four shares that must add up to 1 has only
  three free values) bring that to **95 free values**. Every chart key (19 Jyotish, 22 Babylonian)
  follows from the birth instant and place, plus the as-of date for the running periods. The rest
  of the 288 are derived values (totals, gaps, copies, ranks), bookkeeping, or keys whose
  instrument the app does not give.
- **Yesod.** The gather (Yesod, the one door every output goes through) holds **737 keys** for the
  full sample profile. 206 of them are profile values, 156 are flattened engine details and 375
  are Da'at's `clarity.*` keys. Yesod adds no information. It picks which take is current on the
  as-of date (the date the view is computed for), re-reads the running Jyotish periods for that
  date, drops modules whose gate is closed, and stamps every key with its station and route. It
  never combines two values into one.
- **The scene.** The resolver expands the gather into **478 named scene parameters** in 7
  namespaces, which hold **2,412 leaf values** (`resolve` run on `sample_full.json`).
- **Is this hidden layers?** In shape, partly. There are successive representations of different
  widths, there are weighted sums (fidelity, the Borderline coordinate) and there are non-linear
  steps (thresholds, clamps, smoothsteps). But no weight is learned: every weight is set by hand
  or by a ruling and is published in a file. Most stages work on one instrument at a time, and
  information from different instruments meets only at named places (listed in the section
  "Is this hidden layers?"). The widths also do not narrow steadily as in an encoder: the data
  narrows to about a hundred measured values and then widens again, the way a decoder widens a
  small code into an image.
- **The AACS weight** is 0.04, explained in its own section near the end.

Terms used throughout:

- **Key**: one named value in the profile, such as `qcae.cognitive`.
- **Namespace**: the part of a key before the first dot (`qcae`). One namespace belongs to one
  module.
- **Take**: one administration of an instrument, or one engine run, stored as an observation with
  a date (`observed_at`).
- **Vessel**: one namespace's stored takes in the Universal Profile store.
- **Station**: the sefirah a namespace sits at (`modules/structure/tree.json`,
  `ruling.namespace_stations`).
- **Route** and **letters**: the paths a key travels to Malkhut, as numbers and as Hebrew letters
  (`ruling.routes`, plus Tav, path 10).
- **Measured** key: computed directly from the instrument's own answers, or by an engine from the
  birth data. **Derived** key: computed from other keys.
- **Gate**: Da'at's yes/no per module (`clarity.gate.<module>`): open when the module has data
  (coverage above 0).

---

## Stage 0. "About you" (Keter)

**Input.** Two screens send two HTTP bodies. `PUT /api/me/birth` (`server/examrunner/app.py:320`)
receives `{date, time, time_uncertainty_min, place | tz, fold}`. `PUT /api/me/demographics`
(`app.py:406`) receives:

```json
{"sex_at_birth": "male", "gender_identity": "man"}
```

The allowed values are `male / female / intersex / unknown` and `man / woman / non-binary /
unknown` (`modules/anima_animus/routing.py` `ENUMS`). The subject enters 6 values: date, time,
uncertainty, place, sex at birth and gender identity.

**Transformation.** The birth date is checked: it cannot be in the future (`app.py:327`). The place
goes through the local GeoNames geocoder and a time-zone provider. `birthtime.py` turns the local
clock time and zone into a UTC instant and an offset, and records where the offset came from and
how the tz database read the local time. `Pipeline.birth_subject` (`pipeline.py:464`) writes the
record as one `subject` take, using `BIRTH_KEY_FIELDS` (`pipeline.py:26`). The demographics are
written as two key observations (values stored apart from any take) (`app.py:418`). Then
`Pipeline.birth` (`pipeline.py:487`) runs the Babylonian engine, and Jyotish as well when both the
time and the place are known.

**Output.** Up to 14 `subject.*` keys (14 rows in `axes.json`): 12 `subject.birth.*` keys (date and
time as text; lat −90…90 and lon −180…180 as numbers; tz, utc and utc_offset as text; geonameid as
an integer; offset_source and time_check as categoricals) and 2 categoricals, `subject.sex_at_birth`
and `subject.gender_identity`.

**Dimension count.** 6 values entered → 14 keys. 8 of the 14 are derived (lat, lon, tz, geonameid,
utc, utc_offset, offset_source, time_check). The information content is 3 continuous values (birth
instant, latitude, longitude), 1 uncertainty value, and 2 categoricals with 4 levels each. Nothing
is thrown away, but the place name is reduced to one GeoNames point.

## Stage 1. The answers store (the exam runner's own record, no station)

**Input.** One answer per question as the subject goes. Each one is a row in the runner's `answer`
table (`server/examrunner/migrations/0001_init.sql:63`, plus columns added by `0003` and `0005`):

```json
{"session_id": "s-…", "exam": "qcae", "item": "7", "answer": "3", "before_16": null,
 "skipped": 0, "via": null, "answered_at": "2026-11-20T19:00:00Z",
 "revision": 1, "client_at": "…", "op_id": "…", "shown": null}
```

`answer` and `shown` are stored as JSON text. `shown` holds the pole a PASQ-supplement item was
worded from.

**Transformation.** At finish, `Runner.by_exam` (`runner.py:521`) builds `{exam: {item: {answer,
before_16, skipped, via, at, …}}}` from the visible, unskipped answers. Items marked `profile_fill`
(sex at birth and gender identity in the Anima/Animus form, RAADS-R cover age and gender) are filled
from `subject.*` rather than asked again. `Runner.consistency_responses` (`runner.py:585`) builds
the same answers under the consistency registry's item ids.

**Output.** The `ans` dict handed to `Pipeline.run` (`pipeline.py:323`). It uses the same item ids,
with nothing scored yet.

**Dimension count.** At most 453 scored answers come in and the same go out (465 defined items,
minus 12 RAADS-R cover fields). Nothing is compressed. Answers from unfinished sessions do not
enter.

## Stage 2. Exam definitions and the registry

**Input.** 11 exam definition files (`modules/exams/defs/`). Each item has
`{id, block, order, text, response_format, reverse_keyed, subscale, registry, profile_key | profile_fill, …}`.
For example (`aacs.json`):

```json
{"id": "1", "block": "self", "text": "Where do you think you should be?",
 "response_format": "aacs11", "reverse_keyed": false, "subscale": "continuum (unidimensional)",
 "profile_key": "aacs.continuum"}
```

**Item counts and answer formats**, counted from the defs:

| Exam def | Module | Items | Answer format |
| --- | --- | --- | --- |
| `qcae.json` | qcae | 31 | 1–4 agreement |
| `raadsr.json` | raadsr | 92 (80 scored, 12 cover) | 4 options: now and young / only now / only young / never |
| `soir.json` | soir | 9 | 1–9 (3 partner-count bands, 3 agreement, 3 frequency) |
| `aacs.json` | aacs | 6 | 0–10 |
| `pasq.json` | pas | 70 | a / b forced choice |
| `pasqb.json` | pas | 75 (72 a/b, 3 pole choices) | a / b; E/I, R/F, A/U |
| `pas_wechsler.json` | pas | 11 (1 test form, 10 subtest scores 0–19) | choice; integer |
| `anima_animus.json` | anima_animus | 50 (6 routing, 6 TMF self, 6 TMF observer, 32 stage) | choice; 1–7; 1–5 |
| `type_modes.json` | anima_animus | 24 | 1–5 frequency |
| `borderline_pas.json` | borderline, qcae, pas | 73 (dcs 18, icd11bp 4, bollas 18, ptarousal 6, pasqbs 12, pasqc 15) | 0–4 frequency; 1–5 agreement; 1–4 |
| `paibor.json` | borderline | 24 | 0–3 |
| **Total** | | **465** | |

The consistency registry (`modules/consistency/registry/items.json`) holds 243 items with text.
`overlaps.json` holds 98 overlap groups (pairs or sets of questions that ask about the same thing).
Two are `ask_once` (gender, and age from the birth date). 8 have status `dropped`, which leaves
**90 active groups**, of which **32 compare two different instruments**: 17 QCAE–RAADS-R,
12 PASQ–RAADS-R, and one each of Anima/Animus–RAADS-R, Jyotish–RAADS-R and AACS–Anima/Animus.

**Transformation.** The planner (`modules/consistency/plan.py`) orders the questions and drops the
`ask_once` duplicates. The exam path is frozen into the session's `sequence`.

**Output.** The session sequence.

**Dimension count.** No values are produced here. This stage decides which of the 465 items are
asked.

## Stage 3. The scorers and the engines

One block per module. Each scorer writes one entry in the profile format
(`modules/visualizer/schema/profile.schema.json`):
`{observation, values, key_meta?, history?, extra}`.

### 3a. QCAE: empathy (Chesed)

**Input.** `{"qcae": {"1": 3, …, "31": 2, "_at": …}}`: 31 answers, each an integer 1–4. Optionally
the 6 `ptarousal` answers (1–4) from `borderline_pas`.

**Transformation.** `score_qcae` (`modules/qcae/scoring.py:119`). Items 17, 24, 25 and 27 are
reversed as 5 − x (`REVERSED`, line 21). Each subscale is the sum of its items:
perspective taking = items 1–10, online simulation = 11–19, emotion contagion = 20–23, peripheral
responsivity = 24–27, proximal responsivity = 28–31. A subscale is scored only when all its items
are answered. Then:

- cognitive = PT + OS
- affective = EC + PerR + ProR
- total = cognitive + affective
- split = (cognitive − 19)/57 − (affective − 12)/36 (`split`, line 111)

Perspective-taking stability = 1 − (mean of the 6 keyed ptarousal items − 1)/3 (line 137).

**Output.** 9 values: 8 integer sums (PT 10–40, OS 9–36, cognitive 19–76, EC/PerR/ProR 4–16 each,
affective 12–48, total 31–124) and the split, a continuous −1…1. The stability score goes to
`extra.proposed`, not to `values`: it is in the registry but the profile schema does not yet
accept it.

**Dimension count.** 31 → 9. Only 5 of the 9 are independent (the five subscales). Lost: which
items within a subscale carried the sum.

### 3b. RAADS-R: autistic traits (Gevurah)

**Input.** The consistency check's `filled_responses` for `raadsr`: 80 answers, each one of 4
options. Some may be derived under `ask_once`.

**Transformation.** `scorer.score` (`modules/raadsr/scorer.py:125`). Each item gets 0–3 points:
symptom items 3/2/1/0, and the 17 normative items reversed to 0/1/2/3 (`key.py:13-17`). The four
subscales are sums over 39, 14, 7 and 20 items (`key.py:20`), and the total is all 80. Each value
is compared with its cut point (`CUT`, `key.py:30`: 31 / 15 / 4 / 16 / total 65), and the result
goes to `extra.thresholds`.

**Output.** 5 integer sums: social relatedness 0–117, circumscribed interests 0–42, language 0–21,
sensory-motor 0–60, total 0–240. `extra` carries per-item points, the derived items, the
thresholds and the cover fields.

**Dimension count.** 80 → 5. 4 are independent. Lost: the time frame of each answer (now versus
before 16), which survives only inside the item points.

### 3c. SOI-R: sociosexuality (Netzach)

**Input.** `{"responses": {"1": 3, …, "9": 6}, "observed_at": …, "profile_values": {subject.* …}}`:
9 answers, each an integer 1–9 (9-point form).

**Transformation.** `observe.build` (`modules/soir/observe.py:38`) calls `scoring.score`
(`scoring.py:113`). Item 6 is reversed (10 − x). Each facet is the mean of its 3 items (ruled:
average, 9-point). Global is the mean of all 9. The gap is behaviour − desire. Then the norm
position (`norms.reading`, `norms.py:165`) is computed: the norm row is chosen from
`subject.gender_identity`, else `subject.sex_at_birth`, else pooled; the age group comes from
`subject.birth.date`; and for each scale z = (item mean − M)/SD against that row's published mean
and SD. This goes to `extra.norm`. If the norm is refused, the reason goes to
`extra.norm_refused`.

**Output.** 4 continuous values 1–9 (behaviour, attitude, desire, global) and a gap −8…8. In
`extra.norm`: the row (sex, age, group, table, page) and 4 z values.

**Dimension count.** 9 → 5 profile keys (3 independent) plus 4 z values in `extra`. The z values
read `subject.*`: this is one of the places another module's data enters. Lost: item-level
detail within each facet.

### 3d. AACS: masculine–feminine placement, direct (Yesod)

**Input.** `{"aacs": {"1": 6, "2": 5, "3": 4, "4": 6, "5": 5, "6": 7}}`: 6 answers, each an integer
0–10 (0 extremely masculine, 10 extremely feminine).

**Transformation.** `continuum` (`modules/aacs/scoring.py:62`): mean of the answered items / 10,
only when at least 5 of the 6 are answered. Confidence = answered/6 × the source factor (line 89).
With fewer than 5 answers, `score_aacs` (`pipeline.py:151`) stores nothing and the earlier
reading stays current.

**Output.** 1 continuous value, `aacs.continuum`, 0–1, feminine high. The answers are kept in
`extra.responses`.

**Dimension count.** 6 → 1. Lost: which of the six surfaces (should be, are, look, feel, do,
interests) differ from one another.

### 3e. PAS: object relations, three dimensions × three levels (Binah)

**Input.** One of three routes, or several. `pas_wechsler`: a test form and 10 weighted subtest
scores 0–19, for example `{"D": 12, "A": 11, "I": 13, "BD": 10, …, "DSy": 9}`. `pasq`: 70 a/b
answers. `pasqb`: 72 a/b answers plus the 3 primitive poles. Supplements: `pasqbs` 12 answers and
`pasqc` 15 answers from `borderline_pas`.

**Transformation.**

- Wechsler: `wechsler.nl29` (`modules/pas/wechsler.py:88`). The 10 subtests are ranked;
  NL = (R3 + 6·R4 + 2·R5 + Information + Similarities − Digit Symbol − 2)/10, where R3–R5 are the
  3rd to 5th highest scores. Each subtest's deviation from the rounded NL is looked up in the
  threshold chart (Table 2, or Table 1 for WAIS-R on WAIS-R norms) to give a symbol, with notes a–d
  applied (`read`, line 120).
- PASQ: `pasq.score_primitive` (`pasq.py:163`). For each dimension (20 items each in the key;
  10 more are H–L items that feed no key), f is the share of answers choosing the first pole. The
  pole is the first one if f ≥ 0.4, and gets a "+" if f ≥ 0.75 or f ≤ 0.25.
- PASQB: `score_basic` (`pasq.py:214`). s = 12 × compensated/answered, banded as u below 5.5, o
  below 6.5, otherwise c.
- Supplements: `supplement.score_pasqc` and `score_pasqbs` (`modules/pas/supplement.py:118,139`).
  Contact stability = 1 − (mean of pasqc 13–15 after reversal − 1)/4. The compensation state is
  none, suppressed or repressed.

**Output.** 16 keys: 9 ordinal readings (3 dimensions × primitive / compensation / modification),
digit symbol (5 levels), NL (a number), the formula string, 3 compensation states (categorical)
and contact stability (0–1).

**Dimension count.** The Wechsler route is 10 → 12 keys, and all 12 are functions of those 10
numbers. The PASQ route is 70 + 72 → 6 readings. Lost: the size of each deviation, of which only
the symbol bin survives.

### 3f. Anima / Animus (Yesod)

**Input.** The `anima_animus` exam (6 routing answers, 6 TMF self answers 1–7, 6 observer answers
1–7, 32 stage answers 1–5) and `type_modes` (24 answers 1–5). Sex at birth and gender identity are
filled from `subject.*`.

**Transformation.** `score` (`modules/anima_animus/scorer.py:78`).

- Polarity: self = (mean of tmf_1–6 − 1)/6, observer = the same over the observer form, gap = self
  − observer (`scoring.py:94-118`).
- Routing: 6 ordered rules (`routing.py:78`, `route` at line 121) each give anima, animus or none.
  The operative figure is the first rule that answers.
- Stages: for each figure and each stage k, d_k = (mean of the stage's items − 1)/4, and
  share_k = d_k / Σd (`stage_spread`, `scoring.py:121`). The face is the sign of mean(positive
  items) − mean(negative items).
- Type modes: (mean of 3 items − 1)/4 for each of the 8 modes, then dominant, auxiliary and
  inferior by rank (`type_modes`, line 148).
- Integration value: a weighted mean of its components, which goes to `extra.integration` and not
  to `values` (line 177).

**Output.** 40 keys (`axes.json`): 6 inputs, 10 `figure.*`, 8 stage shares 0–1, 2 faces, polarity
self, observer and gap, 8 type modes 0–1, and 3 ranked modes.

**Dimension count.** 74 → 40. 24 are measured (see `axes.md`), and only 22 of those are free,
because each figure's four shares sum to 1. The rest are copies, routing results and ranks. Lost:
item-level detail within each stage and mode.

### 3g. Borderline composite, with PAI-BOR (Tiferet)

**Input.**

- The `borderline_pas` items: dcs 18, icd11bp 4 and bollas 18 answers (0–4 frequency or 1–5
  agreement).
- The `paibor` items: 24 answers, each 0–3.
- A profile snapshot, from which 13 feeds are read (`modules/borderline/feeds.py:9`):
  `pas.contact`, `pas.compensation`, `pas.digit_symbol`, `pas.regression`, `soir.behavior`,
  `soir.desire_behavior_gap`, `raadsr.social_relatedness`, `raadsr.sensory_motor`,
  `qcae.contagion_vs_perspective`, `anima_animus.projection`, `anima_animus.stage`,
  `jyotish.dasha`, `jyotish.sade_sati`. Each feed is on, fixed or off.

**Transformation.** `scorer.score` (`modules/borderline/scorer.py:331`).

- DSM: dsm.k = (dcs.ka + dcs.kb)/8 (line 118). dsm.4 is blended with the SOI-R sex-area signal.
  dsm.count = the number of criteria ≥ 0.5.
- ICD-11 pattern: descriptors 1, 2, 3, 5, 6, 7 and 8 are copies of the DSM criteria; 4 and 9 come
  from icd11bp (and dcs.9) (line 134).
- Bollas: each construct is (mean of its 2 items − 1)/4, with keyed items reversed.
- PAI-BOR (line 240): the reverse-scored items are flipped, the total is the sum of the 24 (0–72),
  the 4 subscales are sums of 6 items each (0–18), and each item becomes one feature = item/3.
- Feed signals (`feeds.signals`, `feeds.py:169`), for example `pas_stress` = the mean of 4 PAS
  signals, `autistic_overlap` = the mean of the cut-scaled RAADS-R values, and `qcae_signature`.
- The coordinate is the weighted mean of the components present, with the weights from
  `docs/audit/decisions-council/rulings.json` `borderline_coordinate`: dsm_mean 0.3,
  features_weighted_paibor 0.2 (the 7 central features weighted 2.0), ampd_mean 0.2,
  icd11_severity 0.1, bollas_mean 0.1, feeds_mean 0.1 (renormalised over the components that have
  a value) (`formula.evaluate`).
- Self-harm flag: dcs.5a or dcs.5b at or above the threshold.

**Output.** Up to 109 keys (`axes.json`): coordinate, dsm 1–9 + count, ampd 7, icd11 severity +
pattern 1–9 + count + score, cptsd 5, bollas 9 + total, features 1–24, paibor total + 4
subscales, states 7, flag 1, sexual_avoidance 1, and 13 feed states + 13 feed values. In `extra`:
24 named components, 3 core deficits and the feed signals.

**Dimension count.** 64 answers (40 + 24) plus the 13 feeds → up to 109 keys. 45 are measured
from the app's own items (9 DSM, 2 ICD-11 descriptors, 9 Bollas, 24 features, 1 flag). 17 keys
need instruments the app does not give (LPFS-BF, PID-5-BF, PDS-ICD-11, ITQ and the state
screeners; `TODO.md` §5), so they are absent in real takes. Lost: item-level answers are folded
into criteria. This is the stage where most information from other instruments enters (see
"Is this hidden layers?").

### 3h. Jyotish engine (Chokhmah)

**Input.** The birth local time, zone, latitude and longitude, plus the as-of date (`--asof`,
`pipeline.py:522`). That is 3 continuous values (UTC instant, latitude, longitude) and a date.

**Transformation.** `chart` (`modules/jyotish/jyotish.py:60`). The ephemeris driver returns the
sidereal longitude, latitude and speed of 10 points plus the Ascendant (Lahiri ayanamsa, whole
signs). Ketu = mean Rahu + 180°. Then the Moon's sign, the Ascendant's sign and the Moon's
nakshatra, the Vimshottari periods laid out from the Moon's position, and a scan of Saturn's
transits over 90 years.

**Output.** 19 profile keys (`out["profile"]`, line 124): 3 categorical (lagna, Moon sign,
nakshatra), 11 positions (each a vector: longitude 0–360, sign text, nakshatra, pada 1–4,
retrograde), 3 period lords (categorical, 9 levels), Sade Sati phase and Dhaiya (categorical).
Engine detail (frame, period lists, Saturn transits, ecliptic latitudes) goes to `extra`.

**Dimension count.** 3 numbers + a date → 19 keys. The output is wide, but its information is the
3 numbers: every key follows from the birth instant and place, and the periods also from the as-of
date.

### 3i. Babylonian engine (Hod since tree-council-4)

**Input.** The birth date, and the place and time when known (`pipeline.py:541`). The input level
is date, date and place, or full.

**Transformation.** `chart` (`modules/babylonian/engine.py:70`): positions of 7 bodies in the
Britton sidereal zodiac (Swiss Ephemeris mode 38), the crescent-month calendar, eclipses within a
month, heliacal visibility, and the omens whose conditions are met (`reading.py`).

**Output.** 22 profile keys (`engine.py:193`): 7 positions (vectors), 11 categoricals (input
level, Sun and Moon signs, month, eclipse kind and land, 5 visibilities), 2 booleans, the day
(1–30) and an omen list. Engine detail goes to `extra` (141 flattened keys in the sample gather).

**Dimension count.** 1–3 inputs → 22 keys. As with Jyotish, the information is the birth date and
place.

## Stage 4. Journal and text intake (Hod)

**Input.** Journal and chat exports on disk. Each adapter yields one 17-field record
(`modules/intake/core.py:13`): conversation, identity, display, kind, utc, local, tz, text,
attachments, edited, unsent, native_id, reply_native, react_native, reaction, meta, time_inferred.

**Transformation.** The records are stored in `index.sqlite`. `journal_stats`
(`modules/intake/cli.py:227`) counts per writer: entries, own words, quoted words, mean, median and
largest entry, first and last time, span, active days, largest gap, titled entries, inferred times,
entries with quotes, entries per year, sources and conversations. The chat manifest gives message
and chunk counts, actors and first/last day (`uprofile/ingest.py:372`). Both are ingested through
the `uprofile ingest` CLI. No server route does this.

**Output.** 19 `journal.*` keys and 7 `intake.*` keys from the manifest. Three more `intake.*` keys
are registered (reactions, subject, subject_share) but no built code writes them.

**Dimension count.** All of the text → 19 + 7 activity counts. Everything about what was written
(its content) is dropped. The Hod analyser that would read content (`intake.content.*`) is
specified (architecture council §5) and not built.

## Stage 5. Consistency (Da'at, C1–C4)

**Input.** The `consistency_responses` of the session: `{exam: {item: {answer, at, before_16?}}}`
under registry ids, plus the earlier sessions' check results.

**Transformation.** `check.run` (`modules/consistency/check.py:411`). For each active overlap group
whose exams are present, every member is put on a 0–1 footing and magnitude = max − min. The group
is flagged at ≥ 0.5 (≥ 0.67 for "same construct") (`config.py:6-10`). Weights are 1.0, or 0.5 for
same construct and scale comparisons.

- score.total = 1 − Σ(w·magnitude)/Σw
- score.<exam> = the same, over the groups that exam is in
- severity = Σ(w·magnitude over the flagged groups)/Σw (`scores`, line 448)

`combine` (line 467) keeps each group's latest comparison across sessions.

**Output.** `consistency.*`: divergences (a list of records, each with a prompt and an explanation
slot), count, unexplained, severity 0–1, asked_once (a list), compared (an integer),
score.total and score.<exam> (0–1; 8 exams are registered). The filled responses go to `extra`.

**Dimension count.** Every pair of answers in the 90 active groups → 14 registered keys. This is
the first stage that reads answers from several instruments together (32 groups cross
instruments). It measures agreement, not traits.

## Stage 6. The profile store (the vessels)

**Input.** Each scorer's entry, an engine's JSON, the journal and manifest documents.

**Transformation.** `Ingest.store` (`modules/profile/uprofile/ingest.py:186`) writes one
`observation` row per take (or key observation) and one narrow `value` row per key:
`(observation_id, axis_id, num | txt | jsn)` (`migrations/0001_init.sql:91`). A categorical or
ordinal is stored as its level index in `num`. Nothing is merged or overwritten: every take is
kept. `export --as-of` (and `Store.snapshot`) rebuilds a profile document with the latest take per
module as `values`, the earlier takes as `history`, and later key observations laid over.

**Output.** A snapshot in the profile schema. The full sample (`sample_full.json`) holds 206 values
in 12 namespaces: jyotish 12, babylonian 22, pas 12, qcae 9, raadsr 5, soir 4, anima_animus 39,
borderline 89, subject 2, journal 3, consistency 8, symbol 1. The sample is synthetic and older in
places: it writes polarity on 0–60 and type modes on 0–100, where the scorer now writes 0–1.

**Dimension count.** N keys in → N keys out, plus all earlier takes. Nothing is lost.

## Stage 7. Letters and fidelity (Da'at, C5)

**Input.** The as-of view of the snapshot (`descent.as_of_view`): per module
`{observation, values, key_meta, history, extra}`. Also the symbol lexicon (252 entries with 153
bindings, `modules/symbols/lexicon/`) and the clarity map's tables
(`modules/visualizer/maps/clarity.json`).

**Transformation.** `resolve.daat_phase` (`modules/visualizer/resolver/resolve.py:115`):

1. **Letters.** `binder.bind` (`binder.py:183`) matches each binding's condition against the
   profile and gives `symbol.active`, a list of `{id, via {dimension, condition, key?}, status}`.
   The sample gives 37 bindings.
2. **Da'at** (`fidelity.py`). For each of 10 modules (jyotish, babylonian, pas, qcae, raadsr,
   soir, anima_animus, aacs, journal, borderline):
   - Coverage C = items_answered/items_total (line 87). The journal uses
     1 − exp(−words/20000). Borderline uses the share of feeds that are on.
   - Retakes R = 1 − exp(−n_eff/2), where n_eff counts takes spaced at least the module's retest
     interval apart (`n_eff` line 145, `retakes` line 167).
   - Consistency K = (0.2·0.5 + 0.5·A_retest + 0.3·A_self/observer + 0.2·A_cross +
     0.3·A_divergence)/(sum of the weights present) (line 287). A_divergence =
     exp(−S/3) over the module's flagged divergences.
   - Confidence Q = reliability × source factor × 2^(−age/half-life) (line 311).
   - Fidelity F = C·(0.30R + 0.30K + 0.40Q) (line 336). Borderline's fidelity is
     C × the mean fidelity of its source modules × Q.
   - Gate = C > 0.
   - Total = Σ importance weight × F over the modules, with Jyotish and Babylonian counted together
     as the chart weight × (1 − (1 − F_j)(1 − F_b)) (line 385). The weights are in
     `tables.importance_weights` of `clarity.json`.
   - The Da'at value = Σ weight × gate × K (line 404).
   - The zone matrix: 9 rows (8 modules + daat) × 16 body zones, with the Jyotish row boosted by the
     signs its points occupy (line 436). A zone's fidelity = Σ row weight × row fidelity.
   - Symbol clarity per active symbol (line 480).
3. The clarity map's main-phase rules (28 rule blocks) turn these into scene-facing clarity
   parameters: emergence stage, haze, star count and others.

**Output.** 375 `clarity.*` keys for the sample, from `clarity.daat_keys`. They break down as:

| Group | Keys |
| --- | --- |
| Per-module fidelity `clarity.<module>` | 10 |
| `clarity.daat`, `clarity.total` | 2 |
| `clarity.gate.<module>` (booleans) | 10 |
| `clarity.components.<module>.{coverage, retakes, consistency, confidence}` | 40 |
| `clarity.zone.<zone>` | 16 |
| `clarity.zone_matrix.<row>.<zone>` | 144 |
| `clarity.symbol.<id>.{evidence, stored, value, trend}` | 92 |
| `clarity.struggle.*` | 27 |
| `clarity.manner.*` | 7 |
| `clarity.sky_jitter_deg.*` | 2 |
| Other single parameters (emergence, emergence_stage, emergence_name, curve, haze, saturation, star_count, translucency, vertex_snap, …) | 25 |

**Dimension count.** About 40 numbers of vessel metadata (dates, item counts, take counts,
divergence magnitudes) → 375 keys. The independent content is the 40 components. Fidelity and
total are weighted sums of them, and the zone matrix spreads them over the body. The only answer
content Da'at reads is the consistency divergences and the 2 cross-checks (QCAE cognitive versus
RAADS-R social relatedness; TMF polarity versus presentation).

## Stage 8. The Tiferet relay

**Input.** The as-of view and Da'at's flat `clarity.*` dict.

**Transformation.** `tiferet_relay` (`modules/descent/gather.py:346`). Its docstring says: "No
gate, no merge, no arithmetic." For every key whose namespace's station route passes Resh (path 9)
— Keter, Da'at, Chokhmah, Binah, Chesed, Gevurah and Tiferet (`relay_namespaces`, line 160) — it
creates one `Gathered` record with its station, route and letters (`stamp`, line 167). Engine
blocks are flattened into `jyotish.extra.*` and `babylonian.extra.*`. Da'at's keys are relayed,
and the per-module fidelities, gates, daat and total are marked `surround: true` (the surrounding
light, which sets no figure-shaping parameter).

**Output.** `{key: Gathered}` for the upper stations.

**Dimension count.** N → N. Only a station, route and letters label is added.

## Stage 9. The Yesod gather: where the intakes meet

This is the stage the owner asked about most. Yesod is the only door to Malkhut (Tav, path 10).
`yesod_gather` (`gather.py:380`) is called through `descend` (line 462), which every output calls
through `visualizer.resolver.resolve.gather` (`resolve.py:139`).

### What arrives, and by which path

The routes are from `modules/structure/tree.json` `ruling.routes`. Counts are from the gather of
`sample_full.json` (`python3 -m descent gather --profile modules/visualizer/samples/sample_full.json`,
737 keys).

| Arriving at Yesod | Namespaces | Path (letters) | Keys in the sample gather |
| --- | --- | --- | --- |
| Tiferet relay, from Keter | `subject` | 4, 9, 10 (Bet, Resh, Tav) | 2 |
| Tiferet relay, from Da'at | `consistency`, `clarity` | 4, 9, 10 (Bet, Resh, Tav) | 8 + 375 |
| Tiferet relay, from Chokhmah | `jyotish` (+ `.extra`), `babylonian` (+ `.extra`) | 14, 9, 10 (Chet, Resh, Tav) | 27 + 163 |
| Tiferet relay, from Binah | `pas` | 16, 9, 10 (Yod, Resh, Tav) | 12 |
| Tiferet relay, from Chesed | `qcae` | 17, 9, 10 (Lamed, Resh, Tav) | 9 |
| Tiferet relay, from Gevurah | `raadsr` | 18, 9, 10 (Nun, Resh, Tav) | 5 |
| Tiferet itself | `borderline` | 9, 10 (Resh, Tav) | 89 |
| Netzach | `soir` | 21, 10 (Tzadi, Tav) | 4 |
| Hod | `journal`, `intake` | 22, 10 (Qof, Tav) | 3 |
| Yesod's own | `anima_animus`, `aacs` | 10 (Tav) | 39 (+1 `aacs.continuum` when an AACS take exists) |
| The letters | `symbol.active` | no route of its own; each binding carries its key's route in `via_routes` | 1 |

Since tree-council-4 (2026-12-13) `babylonian.*` sits at Hod and descends 22, 10 with the lower
stations; the counts in this paper (here and under "Counts for the full sample" below) are of their date.

Da'at's `clarity.*` and `symbol.active` are computed once, before the gather, in `daat_phase`, and
handed to `descend`. The sample has no AACS take, so `clarity.gate.aacs` is false and `aacs` is in
`closed`. A read-only run on a temporary copy with a six-answer AACS take added gives 738 keys,
with `aacs.continuum` arriving on route 10 and `clarity.aacs` = 0.665.

### The structure of the gather

The gather object is `Gather` (`gather.py:77`). Its JSON form (`to_json`, line 114):

```json
{
  "gather": "descent", "version": "1",
  "as_of": "2026-12-10", "snapshot_as_of": "2026-12-10",
  "snapshot_id": "…", "subject_id": "…",
  "keys": {
    "qcae.total": {"value": 89, "namespace": "qcae", "station": "chesed",
                   "route": [17, 9, 10], "letters": ["Lamed", "Resh", "Tav"],
                   "observation_id": "obs-qcae-3", "surround": false},
    "soir.global": {"value": 4.44, "namespace": "soir", "station": "netzach",
                    "route": [21, 10], "letters": ["Tzadi", "Tav"],
                    "observation_id": "obs-soir-3", "surround": false},
    "clarity.qcae": {"value": 0.7948, "namespace": "clarity", "station": "daat",
                     "route": [4, 9, 10], "letters": ["Bet", "Resh", "Tav"],
                     "observation_id": null, "surround": true},
    "symbol.active": {"value": [{"id": "prima_materia",
                                 "via": {"dimension": "pas.ei.primitive", "condition": "any"},
                                 "status": "proposed"}, "…"],
                      "namespace": "symbol", "station": "letters", "route": null, "letters": [],
                      "observation_id": null, "surround": false, "via_routes": [[16, 9, 10], "…"]}
  },
  "measure": {"jyotish": {"birth_time_uncertainty_min": 0, "birth_time_sources": 2,
                          "ayanamsa": "Lahiri", "as_of": "2026-12-10"},
              "babylonian": {"input_level": "full"},
              "pas": {"test_form": "WAIS", "chart": "Table 2 (WAIS)"},
              "soir": {"aggregation": "average", "form": "9-point", "norm": {"row": {…}, "z": {…}}},
              "anima_animus": {"polarity_range": […], "polarity_feminine_high": true, "type_range": […]},
              "borderline": {"value_range": [0, 1]}},
  "closed": ["aacs"],
  "unresolved": [],
  "history": {"qcae": [{"qcae.perspective_taking": 28, "…": "…"}, {"…": "…"}]},
  "notes": [],
  "provenance": {"qcae": {"observation": {"observed_at": "…", "confidence": 0.8, "rater": "self",
                                          "source": "…", "instrument": "QCAE",
                                          "items_answered": 31, "items_total": 31, "…": "…"},
                          "key_meta": {}, "history": [{"observed_at": "…"}, "…"]}}
}
```

The per-key record has exactly these fields: `value`, `namespace`, `station`, `route`, `letters`,
`observation_id`, `surround`, and `via_routes` (only on `symbol.active`). The other things one might
expect on a key live elsewhere:

- **Gate**: not on the key. It is the key `clarity.gate.<module>` (boolean), and the list `closed`.
- **Measure**: per namespace, not per key, under `measure`. It carries the scale fields listed in
  `MEASURE_FIELDS` (`gather.py:24`), and for SOI-R also `extra.norm` / `norm_refused`
  (`MEASURE_EXTRA`, line 30). A key observed apart from its take gets
  `measure.<ns>.keys.<key>`.
- **As-of**: once for the whole gather (`as_of`), not per key. Each key's date can be looked up
  through `observation_id` in `provenance`.
- **Extra**: not a field either. The two engine blocks are flattened into keys
  (`jyotish.extra.*`: 15 in the sample, `babylonian.extra.*`: 141). Other modules' `extra` blocks
  (SOI-R aside) do not pass.

**Counts for the full sample** (737 keys): by namespace, clarity 375, babylonian 163,
borderline 89, anima_animus 39, jyotish 27, pas 12, qcae 9, consistency 8, soir 4, journal 3,
subject 2, symbol 1. By route: (4, 9, 10) 385, (14, 9, 10) 190, (9, 10) 89, (10) 39,
(16, 9, 10) 12, (17, 9, 10) 9, (18, 9, 10) 5, (21, 10) 4, (22, 10) 3, none 1. Keys marked
`surround`: 22. History is kept for 6 namespaces (jyotish 1 earlier take, pas 1, qcae 2,
raadsr 2, soir 2, anima_animus 1). Without the letters and Da'at (`--no-daat`), the gather holds
362 keys.

### What Yesod does and does not do

It **does** do the following, in order:

1. **As-of selection** (`as_of_view`, `gather.py:189`). For each module, the latest take dated on or
   before the as-of date becomes current, and earlier takes go to `history`. A key observed on its
   own (an observer rating, a demographic answer) replaces the take's value when it is later
   (`_key_values`, line 274). Anything dated after the as-of date is left out, with a note.
2. **As-of re-reading of Jyotish.** When the engine computed its periods for another date,
   `jyotish_at` (`modules/descent/asof.py:88`) reads the running maha, antar and pratyantar lords
   and the Saturn phase for the gather's date from the engine's own period lists. This is the one
   place values change at Yesod, and the change is date arithmetic on the engine's lists.
3. **Gates.** A namespace whose `clarity.gate.<module>` is false is dropped, except for its surround
   keys and `borderline.flags.self_harm_positive` (`RAISED_THROUGH_GATES`, line 43).
4. **Lower stations.** It adds `soir` (Tzadi), `journal` and `intake` (Qof), and `anima_animus` and
   `aacs` (Yesod's own) with their routes. A namespace with no station goes to `unresolved`.
5. **Measure, history and provenance**, copied per namespace (provenance fields from
   `tree.json` `ruling.provenance_fields`: 12 fields).

It **does not**: add two keys together, average them, weight them or threshold them. No key in the
gather is computed from keys of another namespace. Yesod is a router, a dater and a gatekeeper. In
neural-network terms it is a single connection point with fixed one-to-one wiring, not a layer of
weighted units.

### What each Malkhut consumer reads from it

- **Resolver / scene** (`resolve.py:148`). It runs 7 passes (sky, metal, form, motion, familiar,
  clarity compose, style) over the gather. Distinct profile keys named in each map's rules
  (`modules/visualizer/maps/*.json`): skybox 50, forms 80, motion 47, familiar 16, metals 10,
  style 3, clarity 1. Each pass's Python code reads more: motion.py 63, sky.py 28, form.py 15. Over
  the maps and the resolver code together, 172 distinct key names (some of them wildcards such as
  `borderline.bollas.*`). Every pass also reads `clarity.*`. The AACS reaches the scene only
  through `clarity.aacs` in the total: no map reads `aacs.continuum` as a value (forms.json names
  it only in a basis text).
- **Insights** (`modules/insights/engine.py:1029`). 182 rules in 12 rule files. Their `requires`
  lists name 110 distinct keys: borderline 31, anima_animus 27, pas 11, babylonian 10, qcae 7,
  intake 5, raadsr 5, jyotish 5, journal 4, soir 3, aacs 1, consistency 1. Each fired insight is
  ranked by strength × the geometric mean of `clarity.<module>` over the keys it read × the status
  weight (`key_fidelity`, line 989). Timing windows come from `jyotish.extra.*` through
  `asof.period_lists`. The SOI-R norm is read from `measure.soir.norm`. On the sample, 45 rules
  fire, 10 are skipped for missing keys and 3 are blocked until a value is defined.
- **Write-up** (`modules/writeup/source.py`). Through the same gather. Its 13 template files name
  89 distinct keys. There is no AACS template.

## Stage 10. Malkhut: resolver, insights, write-up

**Input.** The gather (737 keys for the full sample), the 7 maps (`modules/visualizer/maps/`), the
previous scene and an optional emotion.

**Transformation.** Each pass runs the rules of its map, which are expressions over gathered keys:
lookups in tables (sign → colour, lord → light), interpolations, smoothsteps and weighted mixes.
Clarity compose builds the body plan from the zone fidelities and the form attempts. Insights
evaluate 182 `when` / `strength` expressions. The write-up fills its templates.

**Output.** `scene.json` with 7 namespaces. Named top-level parameters, from the sample run: sky 18,
metal 26, form 27, motion 113, familiar 50, clarity 45, style 199. That is **478 named
parameters**, holding **2,412 leaf values**, plus `explain` (488 entries) and `symbols` (37).
Many style parameters are constants of the look that do not depend on the person. Insights output
an ordered list of fired items (45 for the sample), each with its inputs, routes, strength,
fidelity and rank. The write-up gives prose per module.

**Dimension count.** 737 → 478 named parameters / 2,412 leaves. This step widens: a little over a
hundred measured values, the birth data and the clarity components are spread over thousands of
render values.

## Stage 11. The renderer

**Input.** `scene.json` and `scene.armillary` (the chart sphere from Astrolog, computed by the
server, `app.py` `_sphere`).

**Transformation.** WebGL (`modules/visualizer/renderer/renderer.js`): the parameters become shader
uniforms and geometry. The background stars are procedural, from `sky.stars.count` and
`sky.stars.seed` (`renderer.js:1146`, `:1163`; skybox rules at `maps/skybox.json:1401-1402`).

**Output.** Pixels and sound.

**Dimension count.** Parameters → frames. No new profile information is added.

---

## Is this hidden layers?

Partly. The pipeline is a stack of representations, and some of its steps are weighted sums
followed by non-linear steps, which is what a neural network's layer is. But it is not a trained
network, and its shape is not a funnel.

### Layer widths

Width = the number of values at that stage, from the files and runs named above. The profile and
gather widths are for the full sample.

| Layer | What it holds | Width | Independent content |
| --- | --- | --- | --- |
| L0 inputs | answers that reach a scorer, plus About you | ≤ 453 answers + 6 entered values | ≤ 453 discrete answers (2–11 levels each); 3 birth numbers; 2 demographics |
| L1 scale scores | keys the scorers and engines write | 227 registered instrument/engine keys (288 with subject, consistency, journal, intake, symbol, insights); 206 values in the sample | 97 measured psychological keys (95 free) + the chart's 3 birth numbers + 2 demographics + 15 journal counts |
| L2 Da'at | `clarity.*` | 375 | about 40 components (10 modules × coverage, retakes, consistency, confidence) |
| L3 gather | everything an output may read | 737 (362 without Da'at) | L1 + L2; nothing new |
| L4 scene | named render parameters | 478 (2,412 leaves) | a deterministic function of L3, the maps, the previous scene and the time |

```
 L0  answers      ████████████████████████████████████████████▌  453 (+6 About you)
 L1  profile      ██████████████████████████████████████████████████████████▊  288 registered
                  (independent: ██████████ 97 psych + 3 birth numbers)
 L2  Da'at        ██████████████████████████████████████  375  (independent: ████ ~40)
 L3  gather       ██████████████████████████████████████████████████████████████████████████  737
 L4  scene        ████████████████████████████████████████████████  478 named / 2,412 leaves
                  (one block ≈ 10 values)
```

The real bottleneck is at L1, in information rather than in key count: about a hundred
independent measured values plus the birth data. Everything after it is routing (L3) or expansion
(L4). The pipeline is shaped like the decoder half of an autoencoder (a network that compresses
data into a small code and then rebuilds it): a small code drives a large image.

### What is like hidden layers

- **Successive representations of changing width**: answers → subscale sums → profile keys →
  clarity → scene.
- **Weighted sums followed by non-linear steps**:
  - NL29 (a weighted sum of ranked subtests, then binned through a chart)
  - qcae.split
  - the SOI-R z values
  - fidelity F = C·(0.30R + 0.30K + 0.40Q), and clarity.total = Σ weight × F
  - the Borderline coordinate (a weighted mean of 6 components, renormalised over those present)
  - the zone matrix (9 × 16 weights times the row fidelities)
  - the Anima/Animus integration value
  - the clamps, exponentials, smoothsteps and cut points that follow them
- **One bottleneck connection**: every output reads only through the gather.

### What is not

- **No weight is learned.** Every weight is a number in a file, set by hand or by a ruling:
  `clarity.json` tables, `rulings.json`, `borderline/data/params.json`, the scorers' published keys
  (QCAE, RAADS-R, SOI-R, PAI-BOR). There is no training data, no loss and no backpropagation.
  Each number can be read and changed by name.
- **The wiring is mostly block by block.** Each scorer reads only its own instrument's answers.
  The connection matrix is mostly block-diagonal (each instrument wired only to itself), not dense
  as in a network.
- **Yesod is not a layer.** It has no units and no arithmetic (stage 9).
- **The widths do not narrow steadily.** They narrow at L1 and then widen.

### Every place where information from different instruments meets

1. **Consistency** (stage 5). 32 of the 90 active overlap groups compare answers from two
   instruments: QCAE–RAADS-R 17, PASQ–RAADS-R 12, Anima/Animus–RAADS-R 1, Jyotish–RAADS-R 1 (age
   against birth date), AACS–Anima/Animus 1.
2. **Ask-once filling.** The RAADS-R cover age and gender, and the Anima/Animus sex at birth and
   gender identity, are filled from `subject.*` (`runner.by_exam`).
3. **The SOI-R norm position** reads `subject.gender_identity`, `subject.sex_at_birth` and
   `subject.birth.date` (`soir/norms.py:147-189`).
4. **PAS supplements.** `pasqbs` is worded from, and scored with, the primitive pole of the current
   PAS take (`pipeline.pasqbs_poles`).
5. **Borderline feeds** (stage 3g). 13 feeds from PAS, SOI-R, RAADS-R, QCAE, Anima/Animus and
   Jyotish. In the arithmetic:
   - the SOI-R sex-area signal blends into dsm.4
   - the QCAE signature fills or blends AMPD empathy and intimacy
   - autistic_overlap (from RAADS-R) discounts the interpersonal deficit and fills
     states.autistic_overlap
   - SOI-R gives sexual_avoidance
   - 6 feed signals form feeds_mean, which carries 0.1 of the coordinate
   - the 4 Anima/Animus and Jyotish feeds are recorded only
   
   Borderline's fidelity is the mean of its source modules' fidelities.
6. **Da'at fidelity** (stage 7). The two cross-checks (QCAE cognitive versus RAADS-R social
   relatedness; TMF polarity versus presentation), the consistency divergences inside K,
   clarity.total and clarity.daat (weighted over all modules), the chart fidelity
   1 − (1 − F_j)(1 − F_b), the zone matrix (the Jyotish occupancy boost reshapes every module's
   share of each zone), and symbol clarity.
7. **Insights.** 34 of the 182 rules read more than one module. The most common pairs are
   QCAE–RAADS-R 5, PAS–QCAE 5, PAS–RAADS-R 3, and PAS–SOI-R, Anima–Borderline,
   Borderline–RAADS-R, Borderline–PAS and Intake–Journal at 2 each. One rule reads six modules
   (Anima, Jyotish, PAS, QCAE, RAADS-R, SOI-R). Every insight's rank mixes the fidelities of the
   modules it read.
8. **Resolver maps.** `forms.json` reads PAS, Borderline, Anima/Animus, Jyotish, QCAE, SOI-R and
   RAADS-R keys. `motion.json` reads PAS, Borderline, Anima/Animus, Jyotish, QCAE, RAADS-R and
   SOI-R keys. `familiar.json` reads Anima/Animus, Jyotish, Babylonian and `subject.birth.date`.
   `skybox.json` reads Jyotish, Babylonian, `subject.birth.*` and clarity. The symbol binder reads
   keys from several modules into one `symbol.active`.

### The true dimensionality, layer by layer

- **L0**: up to 453 discrete answers, plus 3 continuous birth values and 2 categoricals.
- **L1**: 97 measured psychological keys produced by the app today:
  - 45 Borderline
  - 24 Anima/Animus
  - 15 PAS
  - 5 QCAE
  - 4 RAADS-R
  - 3 SOI-R
  - 1 AACS

  With the stage shares' sum-to-one constraint, 95 of them are free. The chart contributes 26
  engine-measured keys (10 Jyotish, 16 Babylonian), all functions of the birth instant and place,
  and 9 + 5 derived chart keys. In the Wechsler route PAS has at most 10 free numbers behind its
  12 keys. The 24 Borderline features are single PAI-BOR items, so they are item-level values, not
  scales.
- **Derived**: 100 of the 288 registered keys are derived from other keys, and 17 are bookkeeping
  (`axes.md`, summary).
- **L2**: about 40 independent quality numbers (4 components × 10 modules). The rest are weighted
  sums and spreads of these.
- **L3**: no new dimensions.
- **L4**: no new dimensions about the person. The scene adds the time of day, the previous scene
  and an optional emotion.

---

## AACS weight

**What the weight does.** `clarity.total` is the sum, over the modules, of each module's
importance weight × its fidelity (`fidelity.py:385`). The weights are in `tables.importance_weights`
of `modules/visualizer/maps/clarity.json`, and the clarity main phase writes the same sum out in its
`clarity.total` rule. The total drives the soul-image's emergence: `clarity.curve` =
smoothstep(0.05, 0.85, total), and the six emergence stages start at a total of 0, 0.10, 0.25,
0.45, 0.65 and 0.85 (`tables.emergence_stages`). The weight does not change how AACS is scored, its
gate, or how an insight about it is worded. It sets only how much a well-measured AACS adds to the
total, and therefore to how far the figure has emerged.

**What was chosen.** 0.04. The other eight weights were each multiplied by 0.96, so the nine still
sum to 1 and keep their proportions to one another. As the table now stands (2026-12-12), 0.04 is
about half the journal's weight and under a third of the Anima/Animus form's.

**Why 0.04.**

- The AACS gives **one dimension** (`aacs.continuum`) from **six direct questions**. The other
  modules each give several keys and drive several visual channels. The existing weights follow
  how many channels each module drives (OBJECTIVE §4, as the rule's basis in `clarity.json` says),
  and the AACS drives none: no map reads it.
- What it adds is real but narrow: **a direct surface** on the masculine–feminine line. Per the
  thirteenth statement, AACS and TMF "expose different surfaces", so it adds something the TMF does
  not, but it is one position on one line.

**What this does in practice** (read-only runs on the full sample). Without an AACS take, its
fidelity is 0, so it adds nothing, and the most `clarity.total` can reach is 0.96. The sample's
total is 0.7348. With a six-answer AACS take added (temporary copy), `clarity.aacs` = 0.665 and the
total is 0.7614. The other modules' fidelities do not change.
