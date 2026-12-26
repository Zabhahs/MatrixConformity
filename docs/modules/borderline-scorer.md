# Borderline composite scorer

> **2026-12-12: an instrument and a coordinate, separated** (docs/VISION.md, fifteenth to nineteenth
> statements). This note supersedes what the sections below say where they differ.
>
> - **Pure readings.** Every Borderline reading is computed from its own answers only. `borderline.dsm.4`
>   is (dcs.4a + dcs.4b) / 8, with no SOI-R blend (`params.dsm.soir_weight_on_criterion_4` removed).
>   `borderline.ampd.empathy` and `.intimacy` come from the LPFS-BF only; with no LPFS-BF they are not
>   produced (no QCAE fill; `params.feeds.qcae.weight_on_*` removed). The core deficits are plain means
>   of their features (no sexual-avoidance term, no autistic-overlap discount;
>   `differential_discount_on_interpersonal` removed).
> - **The coordinate is the one mixing point.** It keeps the weights of `rulings.json`
>   `borderline_coordinate` and the renormalisation over the components present (a missing AMPD component
>   drops out). `feeds_mean` is taken over the descending feeds only: pas.contact, pas.compensation,
>   pas.digit_symbol, pas.regression and qcae.contagion_vs_perspective (`data/ruling_adapter.json`; the
>   SOI-R gap and the Anima / Animus feeds the council named are out). RAADS-R reaches the coordinate only
>   where the formula reads `autistic_overlap` (the default formula's discount); Jyotish is recorded only.
> - **Feeds.** Nine, all descending to Tiferet: pas.contact, pas.compensation, pas.digit_symbol,
>   pas.regression (Binah, Yod), raadsr.social_relatedness, raadsr.sensory_motor (Gevurah, Nun),
>   qcae.contagion_vs_perspective (Chesed, Lamed), jyotish.dasha, jyotish.sade_sati (Chokhmah, Chet). SOI-R
>   (Netzach) and Anima / Animus (Yesod) are not feeds. Each signal is its home module's key
>   (`pas.contact_instability`, `pas.repression`, `pas.episodic`, `pas.regression`, `pas.stress`,
>   `raadsr.autistic_overlap`, `qcae.contagion_vs_perspective`), read from the profile when its feeds are
>   on; for a fixed feed the home module's function is applied to the stated value
>   (`feeds.signals`). The switches are stored as `borderline.feeds.<id>.state` (the run's record); the
>   feed values are not copied into `borderline.*`.
> - **Keys.** Removed: the 13 `borderline.feeds.<id>.value`, the 4 switches of the SOI-R and Anima / Animus
>   feeds, `borderline.sexual_avoidance`, `borderline.states.autistic_overlap` (now
>   `raadsr.autistic_overlap`). Added (readings that were in `extra`): `borderline.pid5bf.detachment`,
>   `.psychoticism`, `borderline.msi_bpd.count`, `.criteria`, `borderline.itq.ptsd_met`, `.cptsd_met`.
>   Registry: 109 Borderline axes before, 96 after.
> - **extra** keeps provenance only: `scorer`, `formula` (with `used` / `absent`), `keys_outside_schema`,
>   `flag_rules`, `dsm.count_threshold`, `features.source` / `labels` / `centrality_group`,
>   `renames_applied`, `key_members` (with `moved_home` for a ruling that still names a moved key),
>   `feeds_mean.unnormalised`, `rulings_file`. The components and core deficits are not stored (nineteenth
>   statement); `scorer.components()` returns them for the same arguments.
> - **Fidelity.** Coverage is the take's own items answered / items total, and fidelity the formula every
>   instrument uses (no longer the share of feeds on × the mean fidelity of the sources).
> - **Re-scoring.** The server re-scores Borderline when PAS, QCAE, RAADS-R or Jyotish changed, never for
>   SOI-R or Anima / Animus. Older stored takes load; their copied and moved keys are ignored at read
>   (`modules/descent/legacy.py`).

> **2026-12-20: what a new take stores (storage group 6; docs/design/essence.md, "Group 6, as built").** The scorer still makes
> every key described below, and the exam runner stores less of it. A new take keeps its answers (the 40 draft answers of
> `dcs`, `icd11bp` and `bollas`, PAI-BOR's 24 as given), `carried_over` and `unanswered`, `readings_version`, the coordinate and
> the nine feed switches; the coordinate and the switches are made where the spheres meet, so they stay stored until the owner
> answers question Q4. It stores none of the 31 removed keys (`borderline.paibor.*`, `icd11.*`, `bollas.total`, `pid5bf.*`, `msi_bpd.*`, `itq.*`,
> `ampd.identity`, `self_direction`, `empathy`, `intimacy`, `disinhibition`, `cptsd.ptsd` and `cptsd.impairment`; nothing reads them),
> and none of the 44 readings
> `modules/borderline/readings.py` works out again from the answers when the profile is opened (`dsm.*`, `features.*`, the nine
> Bollas subscales, the self-harm flag). An older take keeps what it stored and is read as before; its removed keys are not
> shown. A take whose carried-over group cannot be followed keeps the readings made from that group stored. Since
> 2026-12-20 (M2, X24 of docs/OPEN-ITEMS.md) the feeds are read from the profile opened at the finish date for the spheres that reach
> Tiferet (`passage.open_snapshot` over `passage.reaching("borderline")`), so a feed module that no longer stores a reading gives it
> as its function makes it; a signal whose feeds are all on is its home key in that document, and `feeds.computed()` works a signal
> out from the feed values only when one of its feeds is fixed or off. A profile file given to the stand-alone command is read as
> it is: it must already hold the home keys (open it first).
> `extra` is unchanged (it holds provenance; `keys_outside_schema` is empty, because the schema admits every key).

Code: `modules/borderline/`. Specification: `docs/modules/borderline.md` (the module) and
`docs/instruments/borderline-and-pas.md` §2 (the drafted blocks `dcs`, `icd11bp`, `bollas` and
the extant instruments adopted). Item metadata is read from
`modules/instruments/borderline_pas.json`. Output is the `borderline` module object of a profile
snapshot (`modules/visualizer/schema/profile.schema.json`).

Everything this document calls **proposed** is an assumption the module documents leave open.
The numbers are in data files, so a change is a data edit:

| File | Holds |
|---|---|
| `modules/borderline/data/coordinate.default.json` | The default coordinate formula (proposed), used only when no ruling is readable |
| `modules/borderline/data/params.json` | Scoring parameters: thresholds, item groupings of the extant instruments, feed signal maps, feature grouping and centrality, key members, the flag's trigger |
| `modules/borderline/data/ruling_adapter.json` | How the council's coordinate components map onto the scorer's components |

## 1. Running it

From `modules/`:

```
python3 -m borderline score --answers answers.json --profile snapshot.json [--validate] [--merge]
python3 -m borderline score ... --feed pas.contact=off --feed soir.behavior=fixed:5
python3 -m borderline score ... --feeds feeds.json --formula my_formula.json --rulings other.json
python3 -m borderline formula        # the coordinate formula in force and where it came from
python3 -m borderline feeds --profile snapshot.json
python3 -m unittest discover -s borderline/tests -t . -v
```

`score` prints the module object; `--merge` prints the `--profile` snapshot with it merged in (an
earlier `borderline` take moves to `history`); `--validate` checks the merged snapshot against
the profile schema. A positive self-harm flag is also named on stderr. Exit code 2 on bad input.
CI runs the tests and a validated sample run (`.github/workflows/ci.yml`, "Borderline scorer
tests").

Python: `from borderline import score, merge_into_snapshot`.

## 2. Inputs

**Answers** (`--answers`), every part optional:

| Field | Form | Scored as |
|---|---|---|
| `items` | `{"dcs.1a": 0-4, "icd11bp.1": 0-4, "bollas.1": 1-5, ...}` | The drafted blocks; ids and allowed values from `borderline_pas.json` |
| `msi_bpd` | 10 yes/no (1/0), list or `{"1": ...}` | Count and per-criterion presence, stored beside `dsm.count` (`extra.dsm.msi_bpd`) |
| `lpfs_bf` | 12 items 1-4 | AMPD Criterion A |
| `pid5bf` | 25 items 0-3 | AMPD Criterion B |
| `pds_icd11` | `{"score", "min", "max"}` as its authors score it | `icd11.severity` = (score − min) / (max − min) |
| `itq` | `{"P1".."P9", "C1".."C9": 0-4}` | CPTSD axes, `states.ptsd`, `states.cptsd` |
| `paibor` | `{"items": 24 scores 0-3 (list, or `{"1": ...}`), "reverse_applied": true, "total"?}` | The 24 features, the total and the four subscales. In the app the `paibor` exam fills it (raw answers, `reverse_applied` false) |
| `gad7`, `phq9`, `desb`, `bpni` | items, or `{"total"}`, or `{"score", "min", "max"}` | `states.anxiety`, `.depressive`, `.dissociative`, `.narcissistic` |
| `observed_at`, `retake_count` | | Observation metadata |

`tests/fixtures/answers_full.json` is a complete example.

**Profile** (`--profile`): a visualizer snapshot or a flat object of profile keys. The feeds read
the source modules' keys from it (§4).

**Feed states** (`--feeds` or `--feed`): `{"<feed ID>": {"state": "on" | "fixed" | "off",
"value": ...}}`. A fixed value is given in the source module's units, as the feed records it.

## 3. Blocks

All results are 0-1, higher = more of the construct.

| Output | Scoring | Status |
|---|---|---|
| `borderline.dsm.k` | (`dcs.ka` + `dcs.kb`) / 8; one item answered: that item / 4 | instruments doc §2.3; the one-item rule is proposed |
| `borderline.dsm.4` | (1 − w)·dcs + w·sex area, w = 0.2, when a SOI-R feed is on or fixed (§4) | w proposed |
| `borderline.dsm.count` | criteria with `dsm.k` ≥ 0.5 | threshold from the instruments doc (proposed there) |
| AMPD identity, self-direction, empathy, intimacy | LPFS-BF 2.0 element means, (mean − 1) / 3; elements = items 1-3, 4-6, 7-9, 10-12 | element items recalled, proposed |
| AMPD empathy, intimacy | blended 0.75 / 0.25 with the QCAE signature (§4); the signature alone when LPFS-BF is absent | proposed |
| AMPD negative affectivity, antagonism, disinhibition | PID-5-BF domain means / 3 (NA 8, 9, 10, 11, 15; Ant 17, 19, 20, 22, 25; Dis 1, 2, 3, 5, 6). Detachment and Psychoticism go to `extra.pid5bf_domains` | domain items recalled, proposed |
| ICD-11 pattern 1-3, 5-8 | = `dsm.k` before the SOI-R blend | instruments doc §2.4 |
| ICD-11 pattern 4, 9 | (`icd11bp.1` + `.2`) / 8; (`dcs.9a` + `.9b` + `icd11bp.3` + `.4`) / 16 | instruments doc §2.4 |
| ICD-11 pattern score, count | mean of the nine; descriptors ≥ 0.5 | |
| CPTSD affect, self-concept, relationships | ITQ (C1 + C2) / 8, (C3 + C4) / 8, (C5 + C6) / 8 | ITQ labels recalled |
| CPTSD ptsd, impairment | sum P1-P6 / 24; mean of P7-P9 and C7-C9 / 4. ITQ diagnostic reading (item endorsed at ≥ 2) in `extra.cptsd` | recalled |
| Bollas constructs | reverse `bollas.2`, `.14` (6 − x); (mean of the two items − 1) / 4; total = mean of nine | instruments doc §2.5 |
| Features 1-24 | PAI-BOR score / 3 (RS items 7, 12, 14, 19, 20, 24 reversed as 3 − x if `reverse_applied` is false) | items, RS marks: `docs/research/pai-bor/source.md` |
| `borderline.paibor.total` | sum of the 24 scores after reversal (0-72), when all 24 are answered or a total is given; also sets the centrality group (≥ 38 high) | codebook row 29004; 38 from Southward & Cheavens |
| `borderline.paibor.affective_instability`, `.identity_problems`, `.negative_relationships`, `.self_harm` | sum of each subscale's six scores after reversal (0-18), when all six are answered: 1, 4, 7, 10, 14, 18; 2, 5, 8, 11, 15, 19; 3, 6, 9, 12, 16, 20; 13, 17, 21, 22, 23, 24 | codebook rows 29000-29003 |
| Features without PAI-BOR | only the overlap groups of the instruments doc §6.3: 1 and 4 ← `dcs.6a`; 5 ← `dcs.7a`, `.7b`, `bollas.9`; 10 ← `dcs.8a`, `.8b`. Source recorded in `extra.features.source` | proposed |
| Core deficits | means of the features grouped: emotion dysregulation 1, 4, 7, 10, 13, 14, 17, 18, 21-24; interpersonal 3, 6, 8, 9, 12, 15, 16, 20 (plus sexual avoidance, then × (1 − 0.25 · autistic overlap)); self-identity 2, 5, 11, 19. In `extra.core_deficits` | grouping proposed |
| States | GAD-7 /21, PHQ-9 /27, DES-B mean /4, B-PNI mean /5, ITQ for ptsd and cptsd ((P1-P6 + C1-C6) / 48), autistic overlap from RAADS-R (§4) | scale maxima recalled |

## 4. Feeds

Every feed of `docs/modules/borderline.md` §7 is recorded on every observation as
`borderline.feeds.<ID>.state` and `.value`, in the source module's units (as in
`modules/visualizer/samples/sample_full.json`). Signals (0-1) derived from them, all proposed:

| Feed | Read from | Signal |
|---|---|---|
| `pas.contact` | `pas.<dim>.modification` (and `pas.contact_stability` when present) | contact instability: 1 − stability, else mean modification strength (u+ 0, u ⅓, c ⅔, c+ 1) |
| `pas.compensation` | `pas.<dim>.compensation`, `.primitive`, `.compensation_state` | repression: state repressed 1, suppressed 0.5, none 0; else primitive strength (± 1, plain 0.5) × compensation strength |
| `pas.digit_symbol` | `pas.digit_symbol` | episodic: 1 at l+ or h+, else 0 (council's chart notation) |
| `pas.regression` | `pas.<dim>.primitive` against `.modification` | mean of primitive strength × (1 − modification strength) |
| `soir.behavior` | `soir.behavior` | normalised by the SOI-R observation's aggregation and form (default average, 9-point) |
| `soir.desire_behavior_gap` | `soir.behavior` − `soir.desire` | gap / span. Above zero: criterion 4 sex area. Below zero: `borderline.sexual_avoidance` |
| `raadsr.social_relatedness`, `.sensory_motor` | the RAADS-R subscales | 0.5 at the published cut (31, 16), linear to 0 and to the maximum; mean = `states.autistic_overlap` |
| `qcae.contagion_vs_perspective` | `qcae.emotion_contagion`, `.perspective_taking` (or `.perspective_taking_stability`) | signature = mean(contagion share of 4-16, 1 − perspective share of 10-40) |
| `anima_animus.projection`, `.stage`, `jyotish.dasha`, `.sade_sati` | their keys | recorded only: no 0-1 reading is defined for them |

`--feed ID=off` removes a feed from every score it touches; `fixed` holds its value. Comparing
runs with and without a feed is the benchmark `docs/modules/borderline.md` §7 describes.

## 5. The coordinate

Order, first match wins: `--formula` file; the coordinate ruling in
`docs/audit/decisions-council/rulings.json`; `data/coordinate.default.json`. Where it came from
is in `extra.formula` (`source`, `status`, `used`, `absent`, `coverage`).

**Council ruling (2026-12-10, status proposed).** `formulas.borderline_coordinate` is read
through `data/ruling_adapter.json`: weighted mean over the components present, range 0-1.

| Council component | Weight | Scorer component |
|---|---|---|
| dsm | 0.30 | `dsm_mean`: mean of `dsm.1-9` |
| features | 0.20 | `features_weighted_paibor`: PAI-BOR features only, weight 2.0 for features 1, 4, 5, 12, 14, 21, 23 (parsed from the ruling), else 1.0 |
| ampd | 0.20 | `ampd_mean`: mean of the seven axes |
| icd11 | 0.10 | `icd11_severity` |
| bollas | 0.10 | `bollas_mean` |
| feeds | 0.10 | `feeds_mean`: mean of the pas.contact, pas.compensation, pas.digit_symbol, pas.regression, \|soir gap\| / span and QCAE signals of feeds on or fixed. The council also names the two anima_animus feeds; they are left out until a 0-1 reading is defined (`extra.feeds_mean.unnormalised`) |

`observation.confidence` = sum of the weights present (the council's scaling of Q).

**Default (proposed)**, used only without a readable ruling: weighted mean of `dsm_mean` 0.25,
`features_weighted` (all features, the group's central set from Southward & Cheavens) 0.20,
`ampd_a` 0.10, `ampd_b` 0.05, `icd11_severity` 0.10, `icd11_pattern` 0.05, `cptsd_dso` 0.05,
`bollas_mean` 0.10, `pas_stress` 0.10; then × (1 − 0.15 · autistic overlap).

**Formula file format.** `{"kind": "weighted_mean", "terms": [{"component", "weight"}],
"missing": "renormalise" | "zero", "adjustments": [{"component", "op": "discount", "factor"}],
"range": [min, max]}` or `{"kind": "expression", "expression": "...", "range": [...]}`. Expressions
allow numbers, component names, + − × ÷ and powers, comparisons, `min`, `max`, `abs`, `clamp`,
`logistic`, `sqrt`, and `get(name, default)` for a component that may be missing. Every component
the scorer computes is listed in `extra.components`. When the range is not 0-1, every severity,
vector and weight value is mapped onto it and `observation.value_range` says so; counts and feed
values are not mapped.

The ruling reader (`modules/borderline/rulings.py`) also accepts a ruling carrying a formula
object or a `formula_file`, and key renames under any object named "rename". A coordinate
ruling it cannot read is reported in `extra.formula.ruling_unreadable` and the default is used.

## 6. Keys

Default names are the proposals of `docs/visualizer/clarity-and-scene.md` §4.3. When
`rulings.json` carries `keys.borderline` members, those replace the defaults group by group
(`extra.key_members.basis`). With the council file of 2026-12-10 the scorer writes:
`icd11.severity`, `icd11.pattern.1-9`, `.pattern.count`, `.pattern.score`; `cptsd.ptsd`,
`.affect_dysregulation`, `.negative_self_concept`, `.disturbed_relationships`, `.impairment`;
the nine Bollas slugs and `bollas.total`; the seven AMPD axes and seven states as in §4.3.

`borderline.paibor.total` and the four `borderline.paibor.<subscale>` keys are raw sums in the
instrument's units. Like counts, they are not mapped when the coordinate's range is not 0-1. The
profile schema and the store's axis registry admit them.

In the app, finishing a session with the `paibor` exam scores the borderline module
(`server/examrunner/pipeline.py`, `paibor_answers`). A later automatic re-score reads the
account's latest earlier PAI-BOR take when the session has none, so the features stay. The results
go to the profile and the export, as for the other instruments; the runner never shows a score.

A key goes in `values` when the profile schema accepts it; otherwise it goes in
`extra.keys_outside_schema`, under the same name. Today that is `borderline.icd11.pattern.*`
(the schema allows no dot below `icd11`), `borderline.sexual_avoidance` and
`borderline.flags.self_harm_positive`. When the schema admits them they move to `values` with no
code change.

## 7. Self-harm flag

`borderline.flags.self_harm_positive` is true when `dcs.5a` or `dcs.5b` is answered at or above
the threshold, false when they are answered below it, and absent (null in `extra.flags`) when
neither is answered. The items and threshold come from `rulings.json` `safety` when present
(threshold 1 there), else from `params.json` (also 1). The scorer only raises the flag; what the
app does with it is for the exam runner. The answers are scored into `dsm.5` as drafted.

## 8. Extra

`extra` carries what is not a profile key: the formula and its coverage, every component, the
feed signals, the DSM count threshold and the dcs-only criterion values, the MSI-BPD count, the
ICD-11 descriptors and count, the ITQ diagnostic reading, PID-5-BF domains, Bollas total, feature
sources and labels, the centrality group, the PAI-BOR total and subscales, core deficits, the flags, and the
rulings file read.

## 9. Open points for the owner

- The profile schema rejects `borderline.icd11.pattern.N`, `.pattern.count`, `.pattern.score`
  (the council's names), `borderline.sexual_avoidance` (named in `docs/modules/borderline.md`)
  and `borderline.flags.*`. They are carried in `extra.keys_outside_schema` until the schema is
  extended.
- A 0-1 reading for `anima_animus.projection` and `anima_animus.stage`, which the council puts in
  the coordinate's feeds component.
- The signal rules of §4, the feature-to-deficit grouping, the QCAE blend weight and the SOI-R
  weight on criterion 4 are first passes.
- The LPFS-BF 2.0, PID-5-BF, ITQ and screener item groupings and scale ranges were written from
  recall; they should be checked against the published scoring sheets.
