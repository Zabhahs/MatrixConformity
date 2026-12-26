# Exams: machine-readable exam definitions

`modules/exams/` holds one definition per administrable exam, in `defs/<id>.json`, with a
loader, a validator (JSON schema plus cross-reference checks) and the administration
sequence. It is the input of the exam runner backend. The definitions are generated from their
sources by `python -m exams build`. Do not edit them by hand.

| Id | Exam | Status | Items | Registry exam |
|---|---|---|---|---|
| `qcae` | QCAE | adopted | 31 | `qcae` |
| `raadsr` | RAADS-R: cover page and 80 items | adopted | 12 + 80 | `raadsr` |
| `soir` | SOI-R (9-point; 5-point form available) | adopted | 9 | `soir` |
| `pasq` | PASQ Primitive | adopted | 70 | `pasq` |
| `pasqb` | PASQ Basic: the three primitive poles, then 36 positions × 2 variants | adopted | 3 + 72 | none |
| `pas_wechsler` | PAS Wechsler entry form: test form and ten weighted subtest scores | adopted | 11 | none |
| `anima_animus` | Routing form, TMF self form, observer polarity form, anima and animus stage blocks | mixed | 6 + 6 + 6 + 16 + 16 | `anima_animus` |
| `type_modes` | The eight type modes, 3 items each | draft | 24 | none |
| `borderline_pas` | Draft blocks `dcs`, `icd11bp`, `bollas`, `pasqbs`, `pasqc`, `ptarousal` | draft | 73 | none |
| `paibor` | PAI-BOR: 24 items, 0-3, from the Pittsburgh codebooks (`docs/research/pai-bor/source.md`) | adopted | 24 | `paibor` |

Not included: the AACS (registry exam `aacs`; the article describes its six items but does not
print their wordings or the numbers on its 11 points, and the TMF block takes its place; project
wordings are proposed in `docs/research/aacs/proposed-form.md`, awaiting the owner).

## Sources

| Source | Used for |
|---|---|
| `modules/consistency/registry/items.json` | QCAE, RAADS-R, SOI-R, PASQ Primitive, PAI-BOR and the routing form: item ids, wording, response scale, reverse keys, subscale, time frame, source line (PAI-BOR: a line of `docs/research/pai-bor/source.md` section 5, whose table gives each item's codebook serial and page) |
| `modules/consistency/scales.py` | the answer values each registry response format stores |
| `modules/instruments/pasq_key.json` | PASQ option poles and dimensions (Primitive); the PASQ Basic items and their option readings |
| `modules/instruments/jungian.json` | TMF (adopted), observer polarity, stage and type-mode items (drafts), their block instructions and scoring rules |
| `modules/instruments/borderline_pas.json` | the six draft blocks |
| `docs/modules/pas.md` | the Wechsler subtests and test forms |

## Commands

From `modules/`:

```
python -m exams build            # regenerate defs/*.json and the profile registry's items.json
python -m exams build --check    # exit 1 and list the files that are out of date
python -m exams validate         # schema and cross-reference checks on every definition
python -m exams list
python -m exams show soir
python -m exams sequence qcae raadsr anima_animus [--decisions d.json] [--preview-ask-once identical]
python -m unittest discover -s exams/tests -t . -v
```

Python:

```python
from exams import load, load_all, validate, administration
from exams.loader import items_in_order
```

Rebuild after any source above changes. `validate` reports a registry-backed item whose
wording, reverse key, options or scale no longer matches the registry.

The build also writes `modules/profile/uprofile/registry/items.json` from the definitions: the one list of
every answer the profile can store, with the sphere each answer is filed under and the readings made from it
(`docs/design/essence.md` section 4.3). It reads the axis registry's `passages` rows for those readings, so
rebuild after they change too.

## Format (`exam-definition/1`)

The schema is `modules/exams/schema/exam.schema.json`.

### Exam

| Key | Meaning |
|---|---|
| `format` | `"exam-definition/1"` |
| `id` | the file name; also the exam id the runner stores answers under |
| `title`, `short_title` | display names |
| `module` | the scoring module (`qcae`, `raadsr`, `soir`, `pas`, `anima_animus`, `borderline`) |
| `kind` | `questionnaire` or `entry_form` (`pas_wechsler`) |
| `registry_exam` | the exam id in the consistency registry whose items this exam carries, or `null` |
| `status` | `adopted` or `draft` when every item has that status, otherwise `mixed` |
| `instructions` | exam-level instruction text from the source, or `null` |
| `sources` | the files the definition was built from |
| `ask_once` | present when `registry_exam` is set: a pointer to the planner (below) |
| `forms` | SOI-R only: `5-point` maps each 9-point format to its 5-point one; responses then carry `_meta.form = "5-point"` |
| `requires`, `scoring_ref`, `order_basis`, `not_included`, `note` | as named; `scoring_ref.status` says whether the scoring rule is sourced or proposed |
| `response_formats` | `{format id: format}` |
| `blocks` | ordered sections |
| `items` | every item |

### Response format

| Key | Meaning |
|---|---|
| `type` | `likert`, `choice`, `forced_choice`, `count_bands`, `text`, `number`, `integer`, `date`, `time`, `unanchored` |
| `options` | `[{value, label}]`. `value` is what the runner stores. A `null` label is an unlabelled scale point. `count_bands` options also carry `count_min` / `count_max`, and `test_form` options carry `table` |
| `points`, `min`, `max` | scale size and range |
| `direction` | which end is high |
| `consistency_scale` | the scale in `modules/consistency/scales.py` that parses answers in this format (`null` for formats outside the registry) |
| `values_in_repo` | `false` when the source does not give the values (for example the RAADS-R cover's gender and marital status, a choice with no listed options) |
| `time_frame`, `stem` | for the draft blocks' scales: the time frame and the question stem |
| `range_status`, `note` | for example the Wechsler 0-19 range, marked `proposed` |

Stored values match `modules/consistency` and the scorers: QCAE 1-4; RAADS-R `now_and_young`,
`only_now`, `only_young`, `never`; SOI-R codes 1-9 (1-5 on the 5-point form); PASQ `a` / `b`;
the routing form's category words and 1-7 presentation (or `unknown` where `allow_unknown`); PAI-BOR 0-3
as answered (the borderline scorer reverses the RS items).

### Block

| Key | Meaning |
|---|---|
| `id`, `title` | |
| `order` | 1..n; blocks are administered in this order |
| `respondent` | `subject`, or `observer` (`anima_animus.polarity_observer`: someone who knows the subject answers it about them) |
| `status` | `adopted` or `draft`. An adopted block holds only adopted items |
| `instructions` | the block's instruction text, or `null` |
| `items` | the block's item ids |
| `display` | display rules from the source (PASQ: show the two options in random order, store the natural letter) |
| `per_subject` | how many items one subject sees, when variants are filtered (PASQ Basic: 36) |
| `scoring_ref`, `validation_status` | the block's scoring rule and the source's validation note |

### Item

| Key | Meaning |
|---|---|
| `id` | the item id; for registry-backed items it is the registry's item id (`"1"`, `"cover.age"`, `"gender_identity"`) |
| `block`, `order` | the block and the position in it (1..n). The two variants of a PASQ Basic position share one order |
| `text`, `text_kind` | the wording. `item wording` is shown as is. `field description` (routing form, RAADS-R cover) and `field label` (entry forms) describe a field; show `label` where it exists |
| `label`, `label_status` | the subject-facing label of a field. The routing labels are the UI prototype's and are `proposed` |
| `options` | per-item option wording (PASQ (a)/(b)) |
| `response_format` | a key of `response_formats` |
| `reverse_keyed` | `true` = scored in reverse; `null` when keying is per option (`keying`) or does not apply |
| `keying` | PASQ: `poles` (Primitive, option to pole, sourced) or `reads` (Basic, option to u/c, inferred), with `status`, `confidence` and any `flag` |
| `dimension` | PASQ: `HL`, `EI`, `RF` or `AU` |
| `status` | `adopted` (a published instrument, or a field the module documents) or `draft` (written for this project, no validation evidence) |
| `registry` | `{exam, item}` in `modules/consistency/registry/items.json`, or `null` |
| `source` | file and line, or URL, of the wording |
| `subscale`, `time_frame`, `profile_key`, `construct` | as in the source |
| `show_if` | `{item, equals}` or `{item, in}`: ask only when that item's answer matches (partner presentation; PASQ Basic variants) |
| `allow_unknown` | the answer `unknown` is accepted besides the scale values |
| `fills` | `pasqbs` items: `{by: pas.<dim>.primitive, values: {pole: {natural, acquired}}}`. Replace `{natural}` and `{acquired}` with the values for the subject's pole |
| `prefill` | PASQ Basic poles: may be prefilled from `pas.<dim>.primitive` (proposed) |
| `required`, `scored` | Wechsler subtests are required; the RAADS-R cover fields are not scored |

## Ask-once and split responses

Not in the definitions. `modules/consistency/plan.py` decides them from the overlap registry
and the owner's decisions. `exams.sequence.administration(exam_ids, decisions,
preview_relations)` calls it for the exams that have a `registry_exam` and returns:

- `plan`: the planner's counts, the groups applied and the comparisons, or `null` when no exam
  is in the registry.
- `sequence`: every item of every exam, in exam, block and item order. Each entry has the item's
  wording, resolved `response_format`, `respondent`, `status`, and `asked`.
  - **Suppressed** (`asked: false`): the planner derives the answer. `derived_from` names the
    item it comes from, and `overlap` the group. The source item can come later in the
    sequence, for example the RAADS-R cover gender derived from the routing form's
    `gender_identity`. Fill the suppressed answer once the source is answered.
  - **Merged** (`merged`): the planner's shared wording, `response_format` text, `options`,
    `answers_for` (`exam.item` keys it also answers) and, for a split response, `part_b`
    (`before_16`, "Was this true of you before you were 16?", Yes / No).

The same overlap decisions file that `python -m consistency check --decisions` takes works
here.

## Assumptions (proposed)

- QCAE is administered in EMERGE's numbering, grouped by subscale. The published order is not in hand.
- The routing form's subject-facing labels are taken from the UI prototype.
- The Wechsler weighted-score range is 0-19.
- The Wechsler test forms are WAIS, WAIS-R on WAIS-R norms, Wechsler-Bellevue and WB/G. Only
  the WAIS-R uses Table 1.
- The PASQ Basic poles may be prefilled from the subject's primitive PAS reading.
- The RAADS-R cover fields whose entry format the source does not state are free text.
- All scoring rules of the draft blocks, and the PASQ cut-offs, are proposed in their source
  files. The definitions only point to them.
