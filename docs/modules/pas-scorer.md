# PAS scorer (`modules/pas/`)

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth, sixteenth and nineteenth statements).
> Keys of the PAS take: `pas.<d>.first_pole_share` (d = ei, rf, au, hl; was
> `extra.primitive.counts.<d>.share_first_pole`), `pas.<d>.compensation_scaled` (was
> `extra.basic.counts.<d>.scaled`), `pas.<d>.modification_score` (pasqc, was
> `extra.supplement.pasqc.modification.<d>.m`), `pas.<d>.awareness` and `pas.<d>.defended_tension`
> (pasqbs), each with the key observation of the part it comes from; and the 0–1 readings Borderline's
> coordinate reads (`modules/pas/signals.py`: `pas.contact_instability`, `pas.repression`,
> `pas.episodic`, `pas.regression`, `pas.stress`; weights moved unchanged from Borderline's params).
> Not stored any more (made inside the module, read by nothing): `extra.nl29` (the NL formula's
> working), `extra.deviations`, `extra.formula_letters` (a rendering of `pas.formula`), and PASF's
> `pasf_strength` (40·share − 16). `extra.pending_symbols` stays as the guard for a symbol the schema
> does not list (none today). Where this page names those `extra` fields, read the above.

> **2026-12-20, group 5: what a new PAS take stores** (docs/design/essence.md, "Group 5, as built"). A take made by the
> exam runner stores its answers (PASQ, PASQB with its pole choices, the Wechsler scores, and the supplements' answers on the
> last take of the session or on an answer set), its bookkeeping and `readings_version`. The 16 removed keys
> (`first_pole_share`, `compensation_scaled`, `modification_score`, `awareness`, `defended_tension`) are never stored again,
> not on a take and not as a key observation. `pas.digit_symbol` and `pas.normal_level` are not stored: they are worked out
> when the vessel is opened. Since group 5b (2026-12-20, X22 of docs/OPEN-ITEMS.md) the other 19 readings are not stored either, on a take or as the key observations a take
> would have given; a session that gives the supplements and no PAS take still stores 12 of them as key observations (their
> passages rows in the registry carry `kept_stored`): with no take they are all the profile's PAS block has. The side block no longer repeats a symbol the take holds
> (`SIDE_BLOCK_COPIES`). The scorer is still handed the profile's PAS block (`prior`): the block as the profile shows it, with the readings a take no longer
> stores made again from the stored takes and answers (`Pipeline._pas_prior`, `descent.passage.shown_block`), and it stores less only when the replay gives what the scorer made for the
> whole session (`descent.passage.session_exact`). A take stored before keeps what it stored; the removed keys leave it when
> it is opened.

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
- Score per dimension, with the instruments key (**probed** against PASF's live scorer,
  `docs/instruments/pasq-key.md` §2.4): n = number of first-pole answers out of 20, every item
  equal. n ≥ 8 (share ≥ 0.4, `first_pole_share_cut`) → E / R / A; n ≤ 7 → I / F / U. A tie
  (n = 8, PASF strength 0) goes to the first pole: there is no X / Y / Z. PASF's strength,
  2n − 16, is kept in `counts.<dim>.pasf_strength`. PASF shows no `+`, so `+` still comes from
  `plus_at` (f ≥ 0.75 or f ≤ 0.25, **proposed**). Re-sent answer sets returned identical pages,
  so the rule is deterministic (§7.1 there).
- With a key that has no `first_pole_share_cut` (the provisional key): f > 0.5 → E / R / A;
  f < 0.5 → I / F / U; f = 0.5 → `X` / `Y` / `Z`, PASF's notation for a primitive "in the
  middle" (`knowledgebase/pasf/symbols.php.md`) (**proposed**).
- H items are counted in `extra.primitive.counts.hl` and not mapped to a profile key.
- Items whose wording alone reads against the driver note (23, 38) are scored by the note and
  listed in `extra.primitive.flagged_items_answered`.

### Basic (36 items per respondent)

- Positions 1-2, 7-8, ... read E-I; 3-4, 9-10, ... R-F; 5-6, 11-12, ... A-U (sourced: the
  `pasqbques.js` layout). Each position has one stem per primitive pole.
- Option read as compensated: (b) in every stem, for all 72 variants (**probed**,
  `docs/instruments/pasq-key.md` §3; the five stems once flagged, I1, U11, A17, U23, U29,
  behave the same).
- Score per dimension: b = compensated answers of 12. Bands with the instruments key
  (**probed**, every b from 0 to 12): 0-5 `u`, **6 `o`** (PASF's "not quite compensated"),
  7-12 `c`. PASF's strength is |12 − 2b|, not shown for `o`. PASF does not split `u+` / `c+`
  ("This tool does not attempt to make that distinction"), so the instruments key yields no
  `u+` or `c+`. The variant (`primd1`-`primd3`) only chooses which stems were shown; the band
  comes from the answers alone, each dimension on its own.
- The provisional key keeps its five bands (0-2 `u+`, 3-5 `u`, 6 `o`, 7-9 `c`, 10-12 `c+`,
  **proposed**). With fewer than 12 answered, s = 12 × compensated / answered and the bands
  are read at the half-points (**proposed**).

### Symbols and the schema

The profile schema lists `o` in the compensation enums and `X` / `Y` / `Z` in the primitive
enums, so both go into `values`. The scorer reads the enums from the schema at run time: a
symbol a future schema does not list is held in `extra.pending_symbols` (for example
`{"pas.ei.compensation": "o"}`) so the observation stays valid; the formula string always
carries it. With the instruments key no `X` / `Y` / `Z` arises (PASF's tie goes to the first
pole); the provisional key can still give them.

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
  (a test checks this). Its status is `probed`: the option poles, dimensions, the Primitive
  cut-off (n ≥ 8 of 20) and the Basic bands (u 0-5, o 6, c 7-12) were measured against PASF's
  live scorer (125 requests, 2026-12-10, `docs/instruments/pasq-key.md` §2-3 and §7). H/L
  bands and any dependence on demographics stay open: probing has ended (owner decision
  2026-12-10), so they will not be measured that way.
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

- Note b's replacement symbol (`c` here) and note a's "3 points below" read as exactly −3.
- PASQ `+` threshold (0.75; PASF shows none), partial-answer band scaling, the `?` formula convention, and the
  PASQ confidence base (0.3).
- What to do with the 10 H items (self-rated intelligence) of the Primitive form.

## PASQ supplements: `pasqbs` and `pasqc` (proposed)

Code: `modules/pas/supplement.py`, called from `observe.score` (one hook). Tests:
`modules/pas/tests/test_supplement.py`; end to end `server/tests/test_pas_supplement.py`. Items,
keyed direction and subscales are read from `modules/instruments/borderline_pas.json` (blocks
`pasqbs`, `pasqc`, status draft); the item text and fills are in
`docs/instruments/borderline-and-pas.md` §3.4 and §4. **Every formula, band, minimum and
confidence in this section is proposed.**

### Input

```json
{"kind": "pasq", "observed_at": "...", "source": "in_app",
 "pasqc":  {"answers": {"pasqc.1": 4, "...": 2}},
 "pasqbs": {"answers": {"pasqbs.1": 2, "...": 5}, "primitive_poles": {"ei": "E", "rf": "F"}},
 "prior":  {"values": {...}, "key_meta": {...}}}
```

The blocks may ride on a Wechsler or PASQ input (folded into that take) or stand alone (a
supplement-only entry). Answers are `agree5` (1-5), keyed by full id or item number. `prior` is
the profile's current `modules.pas` block; the exam-runner pipeline passes it.

### `pasqc`: Contact level (15 items)

| Item keys | Subscale | Reversed (6 − x) |
|---|---|---|
| `pasqc.1`-`.4` | `ei` (Information as modification) | `.4` |
| `pasqc.5`-`.8` | `rf` (Comprehension) | `.8` |
| `pasqc.9`-`.12` | `au` (Object Assembly) | `.12` |
| `pasqc.13`-`.15` | `stability` | `.15` |

- Per dimension M = (mean of the answered items after reversal − 1) / 4, computed exactly.
  `pas.<dim>.modification`: M < 0.25 `u+`; 0.25 ≤ M < 0.5 `u`; M = 0.5 exactly `o`;
  0.5 < M < 0.75 `c`; M ≥ 0.75 `c+`. The instrument document gives four bands (0.50 → `c`); `o`
  for the exact midpoint is added here to match the schema's symbol set and the Basic key's
  middle band (6 of 12 → `o`).
- `pas.contact_stability` = 1 − (mean of `pasqc.13`-`.15` after reversal − 1) / 4 (0 = gives way
  under stress, 1 = holds), four decimals.
- Missing data: a dimension needs 3 of its 4 items, stability 2 of its 3; otherwise the key is
  not emitted and `extra.supplement.pasqc.skipped` says why.
- **PASQ-derived, below a Wechsler reading.** Each key carries `key_meta`: `derived_from: "PASQ"`,
  `block: "pasqc"`, `instrument: "PASQ Contact (pasqc draft)"`, `scoring_status: "proposed"`,
  `confidence` = 0.25 × items answered / items total (Wechsler 0.80; PASQ with the inferred key
  0.30). When the take that will be current is a Wechsler take (it has `pas.normal_level`), the
  Wechsler's own modification and formula stand and the pasqc reading is kept in
  `extra.supplement.pasqc` with `held_back` (it is the criterion-agreement evidence of the
  instrument document §6.2). A later Wechsler take overrides earlier pasqc key observations
  (profile export: a later take wins over an earlier key observation).

### `pasqbs`: suppressed or repressed compensation (12 items)

| Item keys | Subscale |
|---|---|
| `pasqbs.1`-`.2`, `.5`-`.6`, `.9`-`.10` | `<dim>.awareness` |
| `pasqbs.3`-`.4`, `.7`-`.8`, `.11`-`.12` | `<dim>.defended_tension` |

No item is reversed. Awareness Aw and defended tension T = (mean of the answered items − 1) / 4,
each needing 1 of its 2 items. `pas.<dim>.compensation_state`: `none` when the compensation is
`u` or `u+`; else `repressed` if Aw < 0.5 and T ≥ 0.5; else `suppressed` (`o` counts as not
uncompensated, as the instrument document's formula reads).

**Dependencies.**

- *Primitive pole.* The wording is filled from the pole the subject was shown (`fills.by` =
  `pas.<dim>.primitive`, read by the runner from the profile's current PAS values). That value
  comes from whichever PAS take is current, PASQ Primitive or Wechsler, plus key observations;
  the scorer reads the same value (`primitive_poles`, passed by the pipeline from `prior`), so
  item wording and scoring agree. A dimension with no pole (none yet, or an `X`/`Y`/`Z` tie) is
  never shown and never scored. The runner does not record the pole per answer; if another
  session changes the profile's primitive between showing and finishing, the scorer reads the
  newer pole (open below).
- *Compensation.* Read from what the profile will show after this take: the session's own PASQ
  Basic or Wechsler reading first, else the current one. Without a compensation reading the state
  is not emitted; Aw and T are kept in `extra.supplement.pasqbs.unplaced`. A later retake that
  changes the compensation does not rescore an earlier state.
- Confidence 0.25 × answered / total, `key_meta` as for pasqc with `block: "pasqbs"`.

### `pas.formula` without a Wechsler take

When no Wechsler take is current, `pas.formula` is recomposed from what the profile will show
(the new take's values, the current key observations, the new supplement keys): primitive and
compensation from the PASQ, modification from pasqc, `?` for any level not read, no Normal Level
prefix, e.g. `(Eoc+RooAou)`. A later PASQ take without pasqc still carries the earlier pasqc
modification in its formula.

### How the answers reach the profile (exam runner)

`server/examrunner/pipeline.py` `score_pas` (its `prior` is `Pipeline._pas_prior`, group 5) takes `pasqbs.*` / `pasqc.*` from the
`borderline_pas` answers and attaches them, with the current PAS block as `prior`, to the last PAS
input of the session. With a PAS take in the session they are folded into it. Without one, the
entry is stored as key observations only (`ProfileStore.append_keys`, observation ids
`pas-<session>-<key>`; since group 5 without the removed keys), so the current PAS take keeps its values. The PAS scorer runs before the
Borderline scorer, whose feeds `pas.contact` and `pas.compensation` already read
`pas.contact_stability` and `pas.<dim>.compensation_state`.

### Outputs that read the keys

- Insights: the existing `PAS-*-MOD`, `PAS-MOD-UPLUS`, `PAS-LATE-SURFACE` rules read
  `pas.<dim>.modification`, so a pasqc reading reaches them; no new rule was added.
- Write-up (`modules/writeup/templates/pas.json`): `PAS-EI`/`-RF`/`-AU` add the compensation
  state in words (table `pas_comp_state_word`); new paragraph `PAS-CONTACT-STABILITY` says whether
  the Contact level gives way or holds under stress, against two anchor thresholds in
  `modules/insights/rules/thresholds.json`: `pas_contact_stability_low` 0.25 (stress items
  average 'Agree') and `pas_contact_stability_high` 0.75 (average 'Disagree'). Words only;
  `python3 -m insights check` and `python3 -m writeup check` pass.
- Schema and registry: the four keys are in `profile.schema.json` and `axes.json` (station
  Binah, through the `pas` module).

### PAS and the MBTI / Jungian type: what the literature gives

Read for grounding the pasqc keys (owner's lead: the Contact level is compared to the MBTI in
the literature). Access as in the instrument document: `full text` = read here.

| Source | Access | What it says |
|---|---|---|
| PASF, *Summary* (`knowledgebase/pasf/summary.htm.md:163`) | full text | "I-E has been studied in relation to several other ideas of extraversion, Eysenck's measure (Sell, 1971), Myers-Briggs Type Indicator (Austin, 1983; Saunders, 1982) ... All are positively related, but all are somewhat different from each other." |
| Saunders, "Fundamental Facts About Reference Groups", PASF Journal Vol. V, reprinted *Best of PAS Journals* VIII (1999) 147-160 (`knowledgebase/pasf/pasfj/refgrp.pdf.md`) | full text | The 13 reference-group "Levels" are the breakdown "formed by ignoring the PAS primitives" (§A7); its vertical axis (pro-active / poly-active / re-active) "may also be roughly interpreted as corresponding to the Jungian function-pairs: S-N for the vertical axis and T-F for the horizontal axis" (right-brained / balanced / left-brained) (§A4c); right-brained and feeling groups preponderantly female, left-brained and thinking male, "consistent with the well-known gender correlation of the MBTI" (§A4d); pro-active and intuitive groups pursue optional education, re-active and sensing groups drop out, "consistent with MBTI findings" (§A4e). The divergent levels a-d are "expression, suppression, repression, and reaction formation" (§A5). Within group ERU8 (36 exemplars with MBTI): V2 ranking correlates +.38 with preference for Intuition over Sensing; V3 (Time Estimation) with Judging over Perceiving, tau = .32 (§E4c-d). "The MBTI is frequently able to anticipate the final decision when there is a close call ... between two groups" (§H5). |
| SRI / CIA contractor assessment (1987) (`knowledgebase/pasf/pashistory/ciacontractorassessment1987.pdf.md:823-824, 1046-1059, 3832-3849`) | full text | The 5-fold breakdown "may also be conceptualized in terms of the Jungian functions -- Thinking, Feeling, Sensing, Intuition, (and Ambivalence)" for left-, right-, old-, new-brained and balanced. "Although the PAS can be used to predict MBTI scores, the converse is not true." "Can we use the MBTI as a pre-screen for the PAS? Not easily and not well!" |
| Saunders, "A Type-Table for the PAS", *Best of PAS Journals* VIII (1999) 167-171 (`pasfj/typetab.pdf.md`) | full text | A PAS type table on the model of a type table; "the distinctions between rows 1 and 2, between rows 3 and 4, between columns 2 and 3, and between columns 5 and 6 are all contact level differences." No MBTI mapping. |
| Austin, K. P. (1983), *An examination of the association of certain personality constructs between the PAS and the MBTI*, doctoral dissertation, University of Oklahoma (PASF bibliography, https://www.pasf.org/print_bibliog.htm, fetched 2026-12-10) | search result (the repository record at shareok.org was not reachable from this session) | Search listings of the abstract report: correlations of PAS deviation scores with MBTI scores not significant; some WAIS subtest correlations with MBTI E-I and S-N significant; intuitive types scored higher than sensing types on WAIS Information. Not read in full. |
| Saunders, D. R. (1982), *Canonical analysis of PAS and MBTI*, PASF Conference; Saunders (1985), *The MBTI and the PAS: Matching patterns to patterns*, PASF Journal 3, 67-74; Burchett (1981), *WAIS Digit Span performance and Jungian psychological type* | citation only (`pasfj/valid.pdf.md`: the 1982 paper "demonstrates that while far from identical, the PAS and MBTI share significant common variance"; the 1985 paper is not in PASF's online journal archive) | Not read. |

**Correspondence recorded (as the sources give it).**

| PAS | MBTI / Jungian | Level and strength | Source |
|---|---|---|---|
| E-I | E-I (extraversion) | positively related, "somewhat different"; Burchett tested the primitive (Digit Span) | Summary; Burchett |
| Reference-group vertical axis: pro-active / re-active (stress management) | N / S | "roughly"; non-primitive level | refgrp §A4c, CIA §5a |
| Reference-group horizontal axis: left-brained / right-brained (information processing) | T / F | "roughly"; non-primitive level | refgrp §A4c |
| Time Estimation (fourth dimension), within ERU8 | J over P | tau .32, one group | refgrp §E4d |
| WAIS Information (the E-I Contact indicator) | N over S | higher in intuitive types; search result only | Austin 1983 |
| A-U | none found | | |

**Use in pasqc (proposed).** The sources give no item content and no bands for the Contact
level, and say the MBTI does not predict the PAS ("not easily and not well"), so the item keys,
the per-dimension mapping (Information, Comprehension, Object Assembly) and the bands above stay
as the instrument document derived them from the Wechsler page. What the literature supports is
a convergent check, not a mapping: the Jungian correspondence sits at the non-primitive levels
(reference-group "Level", which ignores the primitives), and the one Contact-level subtest
finding (Information higher in N types) predicts that `pas.ei.modification` from pasqc should run
with an intuition preference. The pasqbs states echo Saunders' divergent processes (suppression,
repression).

**Cross-check with the type-mode set (note only, no code).** `modules/instruments/jungian.json`
(SL-TDI-style modes) gives `anima_animus.type.<IS, ES, IN, EN, IT, ET, IF, EF>`. Proposed checks,
once enough subjects have both: (1) `pas.ei.modification` (pasqc) against the intuition modes
(IN + EN − IS − ES), expected positive (Austin); (2) the E-I attitude of the type modes against
`pas.ei.primitive` and against the E-I modification, expected positive but imperfect (Summary);
(3) the T-F modes have no documented PAS Contact counterpart (the T-F axis is a reference-group
axis, not a single Contact subtest), so no check is set for R-F or A-U. These belong with the
validation evidence of the instrument document §6.2.

### Open for the owner (supplements)

- All pasqc bands (including `o` at exactly M = 0.5), the minimum-answered rules, the 0.25
  confidence base, and the Wechsler-precedence rule for modification.
- Whether the runner should record the pole each `pasqbs` item was shown with (today the scorer
  re-reads the profile's pole at finish time).
- Whether a compensation retake should rescore an earlier `compensation_state`.
- Austin (1983) in full, and Saunders (1985) *The MBTI and the PAS*, would firm up the
  correspondence table; neither was reachable here.
