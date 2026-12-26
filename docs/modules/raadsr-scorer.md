# RAADS-R scorer

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth, sixteenth and nineteenth statements).
> `raadsr.autistic_overlap` (0–1, `modules/raadsr/signals.py`) is a key of the take; Borderline's
> coordinate reads it from here. `extra.thresholds` is removed: whether a scale is at its published
> cut is a banding of the scale's own value and is not stored (compare with `key.CUT`). `extra` keeps
> `items` (per-item points and the answers they score), `cover` (cover answers and the copies of
> `subject.*` the take was given), `derived`, `missing` and `pending_part_b` (provenance).

Code: `modules/raadsr/` (Python 3 standard library; the tests also use `jsonschema`). It
scores one RAADS-R administration exactly as `docs/modules/raads-r.md` states the key and
writes the `raadsr` entry of the Universal Profile
(`modules/visualizer/schema/profile.schema.json`).

| File | Role |
|---|---|
| `key.py` | The scoring key: options, symptom and normative points, the 17 normative items, the four subscales, cut points, maxima, profile keys. `CUT` and `score_range()` are the one place these are defined: the insights thresholds (`value_from`), the insights `RANGES` and the resolver's clarity tables (`resolve.scorer_tables`) read them from here |
| `scorer.py` | Reads responses, fills in answers derived by `modules/consistency`, scores, builds the observation |
| `cli.py` | `python3 -m raadsr score FILE` |
| `tests/` | `test_key.py` (the key against its sources), `test_scorer.py` (scoring, cover fields, derived answers, output, CLI) |

## 1. Scoring

Per `docs/modules/raads-r.md`:

| Answer (key) | Symptom item | Normative item (1, 6, 11, 18, 23, 26, 33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77) |
|---|---|---|
| True now and when I was young (`now_and_young`) | 3 | 0 |
| True only now (`only_now`) | 2 | 1 |
| True only when I was younger than 16 (`only_young`) | 1 | 2 |
| Never true (`never`) | 0 | 3 |

Each subscale is the sum of its items' points; the total is the sum of all 80 (and so of the
four subscales).

| Profile key | Items | Cut point | Range |
|---|---|---|---|
| `raadsr.social_relatedness` | 39 | 31 | 0–117 |
| `raadsr.circumscribed_interests` | 14 | 15 | 0–42 |
| `raadsr.language` | 7 | 4 | 0–21 |
| `raadsr.sensory_motor` | 20 | 16 | 0–60 |
| `raadsr.total` | 80 | 65 | 0–240 |

An answer may be given as the option key, the option's anchor text, or the option's index 0–3
in the order above (the consistency module's `raadsr4` scale, which parses every answer).
Note that the index is the option position, not the points.

**Incomplete administrations** (proposed): a subscale value is written only when every one of
its items has an answer (given or derived); the total only when all 80 have. The missing items
are listed in `extra.missing`. Nothing is prorated.

`tests/test_key.py` reads the subscale table, the starred items, the normative list and the
profile dimensions out of `docs/modules/raads-r.md` and checks them against `key.py`, and checks
`key.py` against the consistency item registry (keying, subscale, option order), the insights
thresholds (`raadsr_*_cut`) and the profile schema's maxima.

## 2. Input

The responses format of `docs/modules/consistency.md` section 5
(`exam → item → answer` or `{"answer", "at", "before_16"}`), with the RAADS-R items under
`raadsr` and any other exams the subject answered. Alternatively, the output of
`python3 -m consistency check` (its `extra.filled_responses` is used as it stands).

### 2.1 Answers derived through `modules/consistency`

By default the scorer runs `consistency.check.run` over the responses, with the overlap
registry and any `--decisions`, and scores the filled responses. Every `ask_once` derivation
the consistency module makes therefore enters the score:

- RAADS-R from RAADS-R: the four-option answer carried over (period kept; endorsement reversed
  for a flipped member).
- Split response (`ask_once.split`; today the groups `qcae7-raadsr68`, `qcae8-raadsr44`,
  `qcae19-raadsr6`, all `ask_both` until the owner rules): Part A (the QCAE rating) gives "now",
  Part B `before_16` gives "before 16", and the RAADS-R option is rebuilt from both
  (`check.RAADS_FROM_PARTS`; both parts reversed for a flipped member). Without Part B nothing
  is derived; the item is then listed in `extra.pending_part_b` and its subscale stays out.
- Any other `ask_once` scale derivation the consistency module writes.

A derived item scores like an answered one. The scorer marks it `derived: true` in `extra.items`,
lists it in `extra.derived` with its source (exam, item, the source answer and, for a split
response, `before_16`) and overlap id, and counted in `observation.items_derived`.
A take the exam runner stores since 2026-12-20 (X21) carries neither `extra.items` nor `extra.derived`: the answers are its answer rows (an item answered from another record is a pointer row), and the readings are the same.
`--no-derive` scores the answers as given.

### 2.2 Cover fields

The cover page has no scoring use. The scorer reports the fields under `extra.cover`.

- **Gender** is the gender the subject identifies with: the merged Anima / Animus field
  `anima_animus.gender_identity` (overlap `raadsr_cover_gender-anima_gender_identity`, decided
  `ask_once`), mapped through that overlap's `value_map`. `unknown` leaves it blank (null). A
  cover-page `gender` answer is used only when the Anima / Animus field is absent; in that case
  the consistency module derives the Anima / Animus field from it, and `gender_from` names the
  cover field.
- **Age** is derived from the date of birth (overlap `raadsr_cover_age-jyotish_birth_date`):
  whole years from `jyotish.birth_date` to `raadsr.cover.date`, else to the time the birth date
  was answered, else to the observation time (`consistency.check.age_on`). A stated cover age is
  used only when there is no birth date.
- `gender_from` and `age_from` name the field each value came from. Other answered cover fields
  are copied as given.

## 3. Output

One module entry `{"observation", "values", "extra"}`; `--snapshot` wraps it in a profile
snapshot that validates against `profile.schema.json`.

**`values`**: exactly the five profile keys above, which are the `raadsr.*` keys the insights
rules (`modules/insights/rules/*.json`) and the visualizer maps (`modules/visualizer/maps/*.json`)
read, and the only ones the schema allows. The `clarity.components.raadsr.*` entries in
`clarity.json` are computed by the resolver, not read from this module.

**`observation`**:

| Field | Value |
|---|---|
| `instrument`, `instrument_version` | `RAADS-R`, `1` |
| `observed_at` | Latest `at` of the RAADS-R item answers; else `--now`; else the current time |
| `confidence` | RAADS-R reliability 0.88 × source factor, read from `modules/visualizer/maps/clarity.json` `tables` (`docs/visualizer/clarity-and-scene.md` section 2.5) |
| `retake_count` | `--retake-count` (default 0) |
| `rater`, `source` | `self`; `--source` (`in_app` default, `transcribed`, `synthetic`) |
| `items_answered`, `items_total` | Items with an answer, given or derived (proposed); 80 |
| `items_derived` | Items derived through `modules/consistency` |

**`extra`** (not profile keys; the schema leaves `extra` open):

| Field | Content |
|---|---|
| `thresholds` | Per written value: `score`, `cut`, `at_or_above_cut` (score ≥ cut point) |
| `cover` | Section 2.2 |
| `items` | Per answered item: `answer` (option key), `score`, `subscale`, `normative`, `derived`, and for a derived item `derived_from` and `overlap` |
| `derived` | The derived items (section 2.1) |
| `missing` | Subscale → unanswered items |
| `pending_part_b` | Split-response items waiting for Part B |

The threshold flags sit in `extra` (proposed): no insights rule or visualizer map reads a flag
key (the insights rules compare the values with `T.raadsr_*_cut` themselves), and the schema's
`raadsr.values` admits only the five scores.

## 4. Command line and tests

Run from `modules/`:

```sh
python3 -m raadsr score responses.json [--decisions D.json] [--no-derive] [--now ISO] \
    [--retake-count N] [--source in_app|transcribed|synthetic] [--snapshot [--as-of DATE]] [-o out.json]
python3 -m unittest discover -s raadsr/tests -t .
```

`--decisions` is the consistency module's decisions object
(`{overlap id: "ask_once" | "ask_both" | "undecided"}`). An answer that is not a RAADS-R
option exits with status 2. CI runs the tests (step "RAADS-R scorer tests").
