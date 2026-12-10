# PAS scorer (`modules/pas/`)

Turns two kinds of input into a `modules.pas` observation in the shape of
`modules/visualizer/schema/profile.schema.json`:

1. **Weighted Wechsler subtest scores.** NL29 and the threshold charts, exactly as
   `docs/modules/pas.md` gives them (the source of truth for every rule below).
2. **PASQ answers** (PAS Indirect Assessment Inventory, Primitive and Basic levels), scored
   with a key loaded from a data file. No key from PASF is in hand, so every key used today is
   provisional.

Key names follow `docs/audit/decisions-council/rulings.json` (`pas.formula`,
`pas.normal_level`, `pas.digit_symbol`). Anything marked **proposed** was assumed here and is
open for the owner.

## Running it

From `modules/`:

```
python3 -m pas score FILE [--key KEY.json] [--snapshot] [--subject-id ID] [--out OUT.json]
python3 -m pas key [--key KEY.json]          # which PASQ key is in use, per part
python3 -m unittest discover -s pas/tests -t . -v
```

`score` prints the module entry (`observation`, `values`, `key_meta`, `extra`). `--snapshot`
wraps it in a full profile snapshot (`schema_version`, `snapshot_id`, `as_of`,
`modules.pas`), which validates against the profile schema. CI runs the tests ("PAS scorer
tests" in `.github/workflows/ci.yml`).

Examples are in `modules/pas/examples/`: the three PASF worked cases (`case1_wais.json`,
`case2_wais.json`, `case3_waisr.json`) and a synthetic PASQ take (`pasq_synthetic.json`).

## Input files

### Wechsler

```json
{"kind": "wechsler", "test_form": "WAIS", "observed_at": "2026-12-10T00:00:00Z",
 "source": "transcribed",
 "scores": {"DS": 11, "A": 15, "I": 15, "BD": 11, "S": 16, "C": 17,
            "PA": 15, "PC": 12, "OA": 9, "DSy": 13}}
```

- `scores`: all ten subtests, whole numbers. Names may be the abbreviations above (`V` for
  Vocabulary) or full snake-case names (`digit_span`, `picture_completion`, ...). Vocabulary is
  accepted and omitted from NL29.
- `test_form`: `Wechsler-Bellevue`, `WAIS`, `WB/G`, `WAIS-R` or `later` (the schema's enum).
- Optional: `norms: "WAIS"` for a WAIS-R rescored on WAIS norms (reads Table 2), `chart` to
  name the table outright, `nl_rounding`, `confidence`, `observation_id`, `retake_count`,
  `rater`.

### PASQ

```json
{"kind": "pasq", "observed_at": "2026-12-10T00:00:00Z", "source": "in_app",
 "primitive": {"answers": "A,B,A,..."},
 "basic": {"answers": "A,B,...", "primitive_poles": {"ei": "E", "rf": "R", "au": "U"}}}
```

- `answers`: PASF's recorded form (`THEANS`, a comma-separated `A`/`B` string in item order,
  natural option order), a string of letters, a list, or an object `{"item": "a"}`. Blanks are
  unanswered.
- Either part may be given alone. The Basic stems depend on the primitive pole of each
  dimension: `primitive_poles` gives them; any not given are taken from the Primitive part of
  the same file. A dimension with no pole, or an X/Y/Z tie, gets no Basic reading
  (`extra.basic.skipped`).

## Wechsler scoring

1. **NL29** (Couchon): rank the ten subtests (Vocabulary omitted), take R3, R4, R5;
   `sum = R3 + 6·R4 + 2·R5 + I + S − DSy − 2`; NL = sum / 10.
2. **Rounding**: deviations are read against NL rounded half up. The mode is the decisions
   council's parameter `pas.normal_level_rounding`, read from `rulings.json` (default
   `half_up`, which the worked cases need); an input can set `nl_rounding` (`half_up`,
   `half_even`, `half_down`, `floor`, `ceiling`).
3. **Deviation** = weighted score − rounded NL.
4. **Chart**: Table 2 (WAIS) for Wechsler-Bellevue, WAIS, WB/G and a WAIS-R on WAIS norms;
   Table 1 (WAIS-R) for a WAIS-R on WAIS-R norms. The −6 column reads "−6 or lower", the +3
   column "+3 or higher".
5. **Row choice**: Similarities by the Block Design pole (note c); Picture Completion by the
   Picture Arrangement pole (note d).
6. **Note a**: Digit Span deviation exactly −3 and Arithmetic 3 or more below Digit Span →
   E-I read as `I` with `u` (or `u+` when the chart reads Arithmetic `u+`). "3 points below
   NL" is read as exactly −3 (**proposed**).
7. **Note b**: Arithmetic ≥ 12 (Table 2) or ≥ 11 (Table 1) is never `u`. The note names no
   replacement; `c` is used (**proposed**). Applied notes are listed in
   `extra.notes_applied`.

**`later` forms.** `docs/modules/pas.md` says forms newer than the WAIS-R are not suitable.
They are still scored, with Table 1 unless `norms: "WAIS"` (**proposed**), and the default
confidence is 0 (form factor 0, `docs/visualizer/clarity-and-scene.md` §2.5).

### Check against the worked cases

| Case | Form | NL29 | Formula (`pas.formula`) | Letters (`extra.formula_letters`) | Published |
|---|---|---|---|---|---|
| 1 | WAIS | 15.1 | `15.1(EccF+ucAcc+)` | `15.1(EccFucAcc)` | 15(EccFucAcc) |
| 2 | WAIS | 8.9 | `8.9(I+u+cFccAuu+)` | `8.9(IucFccAuu)` | 8.9(IucFccAuu) |
| 3 | WAIS-R | 11.5 | `11.5(EucRucAuu+)` | `11.5(EucRucAuu)` | 11.5(EucRucAuu) |

Sums (151, 89, 115), rounded NL (15, 9, 12), every deviation and every chart symbol match
`docs/modules/pas.md`; the tests check each. Case 1's page prints its NL rounded; the formula
here prints it to one decimal, as the decisions council ruled.

## PASQ scoring

### Primitive (70 items)

- Layout: the stems run in sevens, H (self-rated intelligence), E-I, E-I, R-F, R-F, A-U, A-U:
  10 H items and 20 per dimension (inferred from wording, by this scorer and independently by
  `docs/instruments/pasq-key.md`).
- Option poles: (a) is always E, R, A or H (PASF driver note in `pasq.htm`: "E, R, A, H
  always the A choice"; sourced).
- Score per dimension (**proposed**): f = share of answered items where the first pole was
  chosen. f > 0.5 → E / R / A; f < 0.5 → I / F / U; f = 0.5 → `X` / `Y` / `Z`, PASF's notation
  for a primitive "in the middle" (`knowledgebase/pasf/symbols.php.md`). `+` when
  f ≥ 0.75 or f ≤ 0.25 (`plus_at`, **proposed**; PASF publishes no threshold).
- H items are counted in `extra.primitive.counts.hl` and not mapped to a profile key.
- Items whose wording alone reads against the driver note (23, 38) are scored by the note and
  listed in `extra.primitive.flagged_items_answered`.

### Basic (36 items per respondent)

- Positions 1-2, 7-8, ... read E-I; 3-4, 9-10, ... R-F; 5-6, 11-12, ... A-U (sourced: the
  `pasqbques.js` layout). Each position has one stem per primitive pole.
- Option read as compensated: (b) in every stem (**proposed**,
  `docs/instruments/borderline-and-pas.md` §3.2 and `pasq-key.md`). Five stems are flagged
  as unclear (I1, U11, A17, U23, U29); answered ones are listed in
  `extra.basic.flagged_items_answered`.
- Score per dimension: s = 12 × compensated answers / answered items. Bands:
  0-2 `u+`, 3-5 `u`, **6 `o`** (PASF's "not quite compensated"), 7-9 `c`, 10-12 `c+`. With
  fewer than 12 answered, s is scaled and the bands are read at the half-points (2.5, 5.5,
  6.5, 9.5) (**proposed**).

### Symbols the schema does not list yet

The profile schema's enums have no `o` for compensation and no `X`/`Y`/`Z` for primitives.
The scorer reads the enums from the schema at run time: a symbol the schema lists goes into
`values`; one it does not is held in `extra.pending_symbols` (for example
`{"pas.ei.compensation": "o"}`) so the observation stays valid. The formula string always
carries it. Once the schema lists `o`, it moves into `values` with no change here.

### PASQ formula

`pas.formula` for a PASQ take has no NL prefix (the PASQ yields none) and marks each level it
did not read with `?` (**proposed**): `(E+o?Ru+?U+c+?)`. Contact level is not read: PASF has
not developed it.

## PASQ key file

Resolution order: `--key PATH`; else `modules/instruments/pasq_key.json` when it exists; else
`modules/pas/data/pasq_key_provisional.json`. Each part (Primitive, Basic) is taken from the
first file that holds a usable version of it. When the instruments key is unreadable or
lacks a part, that part falls back to the provisional key and the reason is in
`extra.key.fallback_reason`. An explicit `--key` that is unusable is an error.

Two layouts are read:

- **The instruments layout** (`modules/instruments/pasq_key.json`, written from the pasf.org
  mining, `docs/instruments/pasq-key.md`): `primitive.items` and `basic.items` as lists with
  `dimension` `EI`/`RF`/`AU`/`HL`, Primitive `poles`, Basic `position`, `primitive_pole`,
  `options_read` (`u`/`c`), and `basic.scoring_rule.bands` as count ranges. It is in the
  repository and is the key in use. It reads every item the same way as the provisional key
  (a test checks this). Its status is `proposed`.
- **The scorer's own layout** (`data/pasq_key_provisional.json`): `primitive.items` keyed by
  item number `{dimension, a, b}`, `plus_at`, `tie_symbol`; `basic.items` keyed by position
  `{dimension, compensated}` or `{dimension, by_pole: {E: "b", I: "b"}}`, `bands` as
  `[upper bound, symbol]` pairs (null = no bound); top-level `key_id`, `status`,
  `confidence_base`.

PASF's own key, if it is ever obtained, can be dropped in as either layout with
`status: "official"` (or `"source"`). Every other status is reported as provisional.

## Output

`values` (only keys the input reads):

| Key | Wechsler | PASQ |
|---|---|---|
| `pas.{ei,rf,au}.primitive` | chart symbol (E+ E I I+, R+ R F F+, A+ A U U+) | Primitive |
| `pas.{ei,rf,au}.compensation` | u+ u c c+ | Basic (u+ u o c c+) |
| `pas.{ei,rf,au}.modification` | u+ u c c+ | not read |
| `pas.digit_symbol` | l+ l m h h+ (chart notation, decisions council) | not read |
| `pas.normal_level` | NL29 unrounded, one decimal (decisions council) | not read |
| `pas.formula` | `<NL>(<D><A><I><BD><S><C><PA><PC><OA>)`, plus marks kept | as above, `?` for unread |

`observation`:

- Wechsler: `instrument` = the form, `instrument_version` = `NL29; <chart>`, `test_form`,
  `chart`, `source` (default `transcribed`), `items_answered`/`items_total` 10/10, and
  `confidence` = 0.80 × form factor × source factor (`clarity-and-scene.md` §2.5: WAIS-R
  0.95, later forms 0; transcribed 0.95) unless the input gives one.
- PASQ: `instrument` `PASQ`, `rater` `self`, `source` (default `in_app`),
  `derived_from: "PASQ"`, `key_status` (the key file's status), `key_provisional`,
  `items_answered`/`items_total` over the parts taken, and `confidence` = the key's
  `confidence_base` × items answered / items total, averaged over the parts (**proposed**:
  `confidence_base` 0.3 while the key is inferred; PASF itself says no questionnaire measure
  has been satisfactory, `knowledgebase/pasf/summary.htm.md`). `key_meta` carries the same
  per key, with the part (`PASQ Primitive` / `PASQ Basic`) and that dimension's item counts.

`extra`: Wechsler: `nl29` (ranked scores, R3-R5, sum, unrounded, rounded), `deviations`,
`chart`, `notes_applied`, `nl_rounding`, `formula_letters`. PASQ: `key` (files, statuses,
fallback reason), `primitive` and `basic` counts, `basic_primitive_poles`,
`pending_symbols`.

## Open for the owner

- Add `o` to the compensation enum (and `X`/`Y`/`Z` to the primitive enums) in the profile
  schema. Until then they wait in `extra.pending_symbols` (TODO.md §2 asks the same).
- Note b's replacement symbol (`c` here) and note a's "3 points below" read as exactly −3.
- PASQ `+` threshold (0.75), partial-answer band scaling, the `?` formula convention, and the
  PASQ confidence base (0.3).
- What to do with the 10 H items (self-rated intelligence) of the Primitive form.
