# Consistency: overlapping questions across exams

The subject answers several self-report instruments and routing forms. Some of their questions
ask the same thing, or nearly the same thing, in different words, and sometimes in opposite
directions. This module:

- keeps a registry of every question the repository holds, across all exams;
- keeps a registry of overlaps: groups of questions, across exams or within one, that ask the
  same or nearly the same thing, with how their answers are put on one 0–1 footing;
- for each overlap, carries an owner decision: **`ask_once`** (ask one canonical question and
  derive the others' answers) or **`ask_both`** (ask both and compare);
- given a set of answers, derives the `ask_once` answers, measures divergence in `ask_both`
  groups, and, where it is above a threshold, writes a follow-up prompt for a short text box
  that shows the subject both questions and both answers;
- stores the subject's explanation with the divergence, and writes `consistency.*`
  observations to the Universal Profile, including per-exam and total scores in 0–1 for the
  fidelity metric ("how consistent the results are with each other", `docs/OBJECTIVE.md:257-258`);
- plans the question order for a list of exams with `ask_once` duplicates removed.

Code: `modules/consistency/` (Python 3 standard library). Registries:
`modules/consistency/registry/items.json` (generated) and
`modules/consistency/registry/overlaps.json` (curated; the owner's decisions live here).

## 1. Where the item text comes from

The overlap analysis works on item wording where the wording is in the repository. Where it
is not, an overlap is recorded at the construct level and is not compared until the wording,
scale values and direction are added.

| Instrument | Exam id | Item text in repo | Items registered | Source |
|---|---|---|---|---|
| QCAE | `qcae` | Yes, all 31 (EMERGE numbering, not the published order) | 31 | `docs/modules/qcae.md:44-91` |
| RAADS-R | `raadsr` | Yes, all 80; cover-page fields as described | 80 + 12 cover fields | `docs/modules/raads-r.md:26-29`, `:35-136` |
| SOI-R (9-point; 5-point read on request) | `soir` | Yes, all 9 | 9 | `docs/modules/soi-r.md:21-29` |
| PASQ, primitive level (PAS indirect inventory) | `pasq` | Yes, all 70 stems and both options | 70 | `knowledgebase/pasf/pasq/pasq.js.md` |
| Anima / Animus routing inputs | `anima_animus` | Field definitions (not subject-facing wording) | 6 | `docs/modules/anima-animus.md:28-35` |
| Jyotish birth data | `jyotish` | Field definitions | 5 | `docs/modules/jyotish.md:11` |
| AACS (self-rated polarity) | `aacs` | **No.** Count (6) and scale length (11 points) only; wordings, anchors and sign convention not in hand | 6, text null | `docs/modules/anima-animus.md:121-133` |
| PAI-BOR | `paibor` | **No.** The paper's 24 feature labels and reverse-scored marks only; no module administers it | 24, text null, label kept | `docs/modules/borderline.md:117-146` |
| SL-TDI | — | **No.** Proprietary; item count and scale not in the repo | 0 | `docs/modules/anima-animus.md:135-158` |
| Anima / Animus stage item bank | — | **No.** No items specified | 0 | `docs/modules/anima-animus.md:87-117` |
| PASQ basic level | — | **No.** `pasq/pasqbques.js` was skipped by the knowledgebase builder | 0 | `knowledgebase/pasf/SKIPPED.md:22-23` |
| PASQ contact level | — | Not developed by the source | 0 | `knowledgebase/pasf/pasq/pasqc.htm.md` |
| Wechsler subtests (PAS) | — | Performance tests, not questions | 0 | `docs/modules/pas.md:35-47` |

What is missing for PASQ even though its wording is present: the scoring key (which PAS factor
an item reads, which option is which pole). PASQ construct tags are therefore read from the
wording and marked proposed (`modules/consistency/tags.py`).

`registry/items.json` is built by `python3 -m consistency build` from the documents above. A
test (`tests/test_registry.py`) checks that every registered text and option occurs verbatim
in its source file and that the file is current with the documents.

## 2. Item registry

One entry per question:

| Field | Meaning |
|---|---|
| `exam`, `item` | Exam id and item id (`"1"` … ; RAADS-R cover fields `cover.<name>`; routing fields by name) |
| `text` | The wording as in the source, or `null` when it is not in the repository |
| `text_kind` | `item wording`, `field description`, or `not in repository` |
| `options` | PASQ only: the (a) and (b) option texts |
| `label` | PAI-BOR only: the paper's feature label |
| `source` | `file:line` of the text |
| `response_scale` | `id`, `points`, `anchors`, `direction`, `values_in_repo` |
| `reverse_keyed` | As the instrument's key states (QCAE 17, 24, 25, 27; RAADS-R's 17 normative items; SOI-R 6; PAI-BOR RS items); `null` where the key is not in the repo |
| `scoring` | Subscale / facet the item is summed into, and keying |
| `time_frame` | Period the question asks about (SOI-R 1: past 12 months; RAADS-R: given by the answer; PASQ: read from the stem's wording) |
| `construct_tags` | `sourced` (documented subscale) and `proposed` (from wording and from the overlap groups the item is in) |

Items registered: qcae 31, raadsr 92 (80 items + 12 cover fields), soir 9, pasq 70,
anima_animus 6, jyotish 5, aacs 6 (text null), paibor 24 (text null); 243 in all, 213 with
text in the repository.

## 3. Overlap registry

One entry per group (`registry/overlaps.json`):

| Field | Meaning |
|---|---|
| `id` | Stable id; also the id of any divergence it produces |
| `construct` | What the members share |
| `relation` | `identical`, `near-identical`, `same construct`, `opposite pole` (the same statement worded in the opposite direction) |
| `members` | Two or more. Each: `exam`, `item`; optional `flip` (reverse this member's value so all members point the same way), `pole` (PASQ: the option that reads as agreement), `footing` (RAADS-R time reading), `map` (categorical value → 0–1, others not compared). A scale-level member has `items` and `keyed: true` (scored with the instrument's key) |
| `comparator` | `scale` (0–1 footing, default), `equal` (categorical, via `value_map`), `age_vs_birthdate` |
| `status` | `sourced` (the overlap itself is named in a project document), `proposed` (found here from the wording) or `dropped` (the overlap council found it is not a real overlap: never compared, never derived, and not counted in `confidence`; a dropped group cannot be `ask_once`) |
| `basis` | Why the members overlap |
| `decision` | `undecided`, `ask_once` or `ask_both`; set from the overlap council's rulings (section 12). `undecided` is checked like `ask_both` and never removes a question |
| `canonical` | Index of the member asked under `ask_once` |
| `ask_once` (optional) | What is asked when the decision is `ask_once`: `wording` (the replacement single-fit question, shown in place of the canonical item's text), `response_format`, `mapping_rule` (how the answer maps back to every member's scored value), optional `options` (PASQ replacement (a)/(b) texts) and optional `split: true` (split response, section 3.4). On an `ask_both` group it holds the fallback wording offered to the owner |
| `council` | The overlap council's record: `verdicts` (psychometric, linguistic, construct), `lexical_gap` and `semantic_gap` (each member's and the mean), `member_ranks`, `rank` (combined), `ruling`, `reason`; `open` when a merge is left to the owner; `relation_corrected` (`from`, `to`, `why`) where the council judged the relation misclassified |
| `level` (computed) | `wording` (every member's text is in the repo), `construct` (some member's text is not), `scale` (scale scores compared) |

`python3 -m consistency overlaps [--id ID]` prints each group with its level, threshold,
weight, whether it can be compared now, and, for every non-canonical member, the `ask_once`
derivation rule and its effect on scoring.

### 3.1 Common footing (normalisation to 0–1)

Every member is first put on 0–1 in the direction of its own wording (1 = the statement is
endorsed, or the higher-coded option), then flipped (`1 − v`) if the member has `flip`.

| Scale | Normalisation |
|---|---|
| QCAE 4-point | (x − 1) / 3 |
| SOI-R items 1–3 (count bands, coded 1–9) | (code − 1) / 8; a raw count is placed in its band first |
| SOI-R items 4–6 (agreement 1–9), 7–9 (frequency 1–9) | (x − 1) / 8; 5-point form (x − 1) / 4 |
| PASQ (a)/(b) | 1 if the member's `pole` option was chosen, else 0 |
| Presentation 1–7 | (x − 1) / 6 (7 = very feminine) |
| RAADS-R options | by footing, below |
| Categorical fields | only through a member's `map` or the `equal` comparator |
| AACS 11-point, PAI-BOR 4-point | not normalised: values and anchors not in the repository |

RAADS-R answers combine endorsement and period ("True now and when I was young", "True only
now", "True only when I was younger than 16", "Never true"). The footing says which period is
compared:

| Footing | now and young | only now | only young | never | Used when |
|---|---|---|---|---|---|
| `now` | 1 | 1 | 0 | 0 | partner is present-tense (default) |
| `young` | 1 | 0 | 1 | 0 | partner asks about school years / growing up |
| `both` | 1 | 0.5 | 0.5 | 0 | partner asks about growing up and now |
| `lifetime` | 1 | 1 | 1 | 0 | only when set on a member |
| `scored` | 1 | 2/3 | 1/3 | 0 | scale-level sides (the sheet's 3/2/1/0 coding) |

The footing is chosen from the other members' `time_frame` unless a member sets it
(`config.RAADS_FOOTING_BY_PARTNER_TIME`). RAADS-R against RAADS-R is compared on `now` and on
`young`, and the larger gap is kept. Scale-level sides use the instrument's scoring key
(normative RAADS-R items and QCAE reverse-scored items reversed), averaged over the answered
items; a side needs `SCALE_MIN_ANSWERED` of its items.

### 3.2 Divergence

For a compared group with member values v₁ … vₖ on the common footing:

**magnitude = max(vᵢ) − min(vᵢ)**  (for two members, |v₁ − v₂|), in 0–1.

`equal` and `age_vs_birthdate` give 0 (same) or 1 (different). The group is **flagged** when
magnitude ≥ the threshold for its relation (scale-level groups use the `scale` threshold).
Answers that were derived under `ask_once` are never compared.

What the thresholds mean on the current scales: at 0.5, two QCAE ratings two steps apart
(e.g. Strongly agree / Slightly disagree, 0.667) are flagged and one step apart (0.333) are
not; a QCAE rating against a two-level footing (RAADS-R, PASQ) is flagged when it sits on the
other side of the midpoint; SOI-R 9-point answers four or more steps apart are flagged. At
0.67 (`same construct`), two QCAE ratings must be three steps apart (Strongly agree / Strongly
disagree), and a QCAE rating must be at the far end against a two-level answer.

### 3.3 Scores

Over the compared groups G, with relation weight w_g and magnitude d_g:

- `consistency.score.total` = 1 − Σ w_g·d_g / Σ w_g
- `consistency.score.<exam>` = the same over the groups that contain an item of that exam
- `consistency.severity` = Σ_{flagged} w_g·d_g / Σ w_g (0 when nothing is flagged; 1 when
  every compared group is flagged at magnitude 1)
- observation `confidence` = compared groups / groups whose exams are all present in the
  responses (the rest lacked answers)

Explanations are stored with their divergence and do not change these values;
`consistency.unexplained` counts flagged divergences without one.

### 3.4 `ask_once`

For an `ask_once` group the canonical member is asked; if it was not answered, the first
answered member is the source. Each unanswered member gets a derived answer:

- `scale`: v = the source's 0–1 value; v = 1 − v if exactly one of the two members is flipped;
  the derived answer is the target scale's nearest point (`round(lo + v·(hi − lo))`; PASQ the
  `pole` option if v ≥ 0.5; RAADS-R the footing's `RAADS_DERIVE_TRUE` option if v ≥ 0.5,
  else "never");
- RAADS-R from RAADS-R: the four-option answer is carried as given. If exactly one of the two
  members is flipped, the endorsement is reversed and the period kept: now and young ↔ never,
  only now ↔ only young (`check.RAADS_PERIOD_FLIP`);
- split response (`ask_once.split`, a rated canonical item against a RAADS-R member): the
  canonical item is asked with the group's wording. Part A is its own rating (the QCAE 4-point
  scale, stored as the QCAE answer). Part B is "Was this true of you before you were 16?" Yes /
  No, stored on the same answer as `before_16`. The RAADS-R option is rebuilt from both: now =
  Part A on the agree side (3 or 4), young = Part B Yes; now and young → "True now and when I
  was young", now only → "True only now", young only → "True only when I was younger than 16",
  neither → "Never true" (`check.RAADS_FROM_PARTS`). If the RAADS-R member is flipped, both parts
  are reversed (now = Part A 1 or 2, young = Part B No). Without Part B nothing is derived;
- `equal`: the source value through `value_map`;
- `age_vs_birthdate`: whole years from the birth date to the RAADS-R cover date (a birth date
  is never derived from an age).

Members that are scale-level, several items, partially mapped categorical, or not comparable
are not derived. A derived answer is written with `derived: true`, `derived_from` and the
overlap id, listed in `consistency.asked_once`, and excluded from every comparison. If the
subject answers both members anyway, the group is also compared.

What `ask_once` does to scoring, as it stands in the code (`registry.Registry.ask_once_effects`):

- A derived RAADS-R item enters its subscale and the total with the derived option's score.
  When the source is not a RAADS-R item and the group has no split response, only the
  footing's "true" option or "never" can be written (on `now`: "True only now", symptom score
  2 / normative 1; never "True now and when I was young"). With a split response, or from
  another RAADS-R item, all four options can be written. The RAADS-R cut points, sensitivity/specificity and group means
  (`docs/modules/raads-r.md:156-183`) were obtained with every item answered by the subject.
- A derived QCAE item enters its subscale and Cognitive or Affective sum. From a two-level
  source only 1 or 4 can be derived. The QCAE validation used all 31 items answered.
- A derived SOI-R item enters its facet and the global score; the manual's alphas and the
  author's norms assume every item answered.
- A derived PASQ choice enters the PASQ algorithm, whose key is not in the repository.
- Within one instrument, a derived item agrees with its source by construction: the
  instrument's published internal consistency no longer describes the administration, and the
  source answer is counted twice when both items are in one subscale.
- RAADS-R cover fields have no scoring use (`docs/modules/raads-r.md:26-29`); deriving them
  changes no score.

## 4. Follow-up prompt

Each flagged divergence carries `prompt`: `text`, `ready` (false when a member's wording is not
in the repository; the text then holds a placeholder), and `input: "short_text"`.

Wording pattern (`modules/consistency/check.py:321-340`):

```
Two questions ask about {the same thing | nearly the same thing | closely related things |
the same thing, worded in opposite directions}, and your answers to them point different ways:

1. {exam label}, question {n}: “{item text}” [(a) … / (b) …]
   You answered: {answer label}

2. {exam label}, question {n}: “{item text}”
   You answered: {answer label}

[The two statements are worded in opposite directions.] [The first is about {period}; the
second is about {period}.]

In a few words, how do these two answers fit together for you?
```

Fields print their name instead of a quoted text ("RAADS-R, field: age"). A side of several
items lists each item with its answer. Scale-level groups say where each set of answers places
the subject as a percentage of the scale's range. The period note appears when both questions
have an explicit, different period (for RAADS-R the period is the one in the answer).

## 5. Profile namespace `consistency.*`

`python3 -m consistency check` writes one observation in the profile-snapshot shape
(`observation`, `values`, `extra`), matching the `consistency` entry of
`modules/visualizer/schema/profile.schema.json`.

| Key | Value |
|---|---|
| `consistency.divergences` | List, most divergent first. Each: `id`, `relation`, `level`, `construct`, `items` (exam, item, text, answer, answer_label, normalised value, flip, footing, at), `magnitude`, `threshold`, `prompt`, `explanation`, `explained_at`, `detected_at`, `interval_days`, `long_interval` |
| `consistency.count` | Number of flagged divergences |
| `consistency.unexplained` | Flagged divergences without an explanation |
| `consistency.severity` | 0–1 (section 3.3) |
| `consistency.asked_once` | Derived items: exam, item, answer, answer_label, derived_from (exam, item, answer), overlap |
| `consistency.compared` | Number of groups compared |
| `consistency.score.total` | 0–1, or null when nothing was compared |
| `consistency.score.<exam>` | 0–1 per exam that took part in a comparison |

`observation`: `instrument` "consistency", `instrument_version`, `observed_at`, `confidence`,
`retake_count` 0, `rater` and `source` "computed", `items_answered`, `items_total`.
`extra`: every comparison (flagged or not), the skipped groups with the reason, and the
responses with derived answers filled in.

Responses JSON: `exam → item → answer` or `exam → item → {"answer", "at", "before_16"}`
(`before_16`: Part B of a split response, Yes / No; kept in the filled responses and in
`derived_from`); an exam may carry
`_at` (default timestamp) and `_meta` (e.g. `{"form": "5-point"}` for SOI-R). Answers:
QCAE 1–4 or anchor text; RAADS-R `now_and_young`, `only_now`, `only_young`, `never` (or anchor
text, or 0–3); SOI-R codes, band labels or `{"count": n}`; PASQ `a`/`b`; routing fields their
values; dates ISO.

## 6. How the UI is expected to use it

- **Before the session:** call `plan` with the exams in order. Items listed under
  `suppressed` are not shown; `order` is what to ask. `count_saved` is the number removed.
  A question that stands for a merged group has `text_kind` "merged wording", `text` (the
  replacement wording), `source_text` (the item's own wording), `response_format`, `merged`
  (group ids), `answers_for` (the items it answers) and, for PASQ replacements, `options` with
  `source_options`. A split response adds `part_b` (`key` "before_16", `text`, `options`).
- **When to suppress:** only for groups whose `decision` is `ask_once`, and only when the
  source item is in the same plan. `undecided` and `ask_both` never suppress.
- **After answers are in:** call `check` on the responses. For each entry in
  `consistency.divergences` with `prompt.ready` true, show `prompt.text` with a short text box.
- **When the subject answers:** call `explain` with the divergence `id` and the text; the
  explanation and its time are stored with the divergence and `consistency.unexplained`
  drops by one.
- `long_interval` marks two answers more than `LONG_INTERVAL_DAYS` apart (for example a retake),
  so a reader can tell change over time from an inconsistency.

## 7. Command line

Run from `modules/`:

```sh
python3 -m consistency plan qcae raadsr soir pasq anima_animus jyotish [--decisions D.json] \
    [--preview-ask-once "identical,near-identical" [--cross-exam-only]] [--counts-only]
python3 -m consistency check responses.json [--decisions D.json] [--now ISO] [-o result.json] [--filled filled.json]
python3 -m consistency explain result.json --id qcae7-raadsr68 --text "..." [--at ISO] [-o out.json]
python3 -m consistency overlaps [--exam raadsr] [--id ID]
python3 -m consistency summary
python3 -m consistency build        # regenerate registry/items.json from the documents
```

`--decisions` is a JSON object `{overlap id: "ask_once" | "ask_both" | "undecided"}` (or
`{"decision": …, "canonical": n}`) applied over `overlaps.json` for that run.
`--preview-ask-once` treats undecided groups of the named relations as `ask_once` for that plan
only; since the council's rulings no group is undecided, so a preview needs `--decisions` that
set groups back to `undecided`.

Tests: `python3 -m unittest discover -s consistency/tests -t .` (from `modules/`).

## 8. Tuning table

| Name | File:line | Current value | Effect |
|---|---|---|---|
| `THRESHOLD_IDENTICAL` | `modules/consistency/config.py:6` | 0.5 | Magnitude at which an `identical` group is flagged |
| `THRESHOLD_NEAR_IDENTICAL` | `modules/consistency/config.py:7` | 0.5 | Same, `near-identical` |
| `THRESHOLD_OPPOSITE_POLE` | `modules/consistency/config.py:8` | 0.5 | Same, `opposite pole` (after the flip) |
| `THRESHOLD_SAME_CONSTRUCT` | `modules/consistency/config.py:9` | 0.67 | Same, `same construct`; higher means only extreme contrasts prompt |
| `THRESHOLD_SCALE` | `modules/consistency/config.py:10` | 0.5 | Same, scale-level cross-check (QCAE Cognitive against RAADS-R Social Relatedness) |
| `WEIGHT_IDENTICAL` | `modules/consistency/config.py:13` | 1.0 | Weight in `score.*` and `severity` |
| `WEIGHT_NEAR_IDENTICAL` | `modules/consistency/config.py:14` | 1.0 | As above |
| `WEIGHT_OPPOSITE_POLE` | `modules/consistency/config.py:15` | 1.0 | As above |
| `WEIGHT_SAME_CONSTRUCT` | `modules/consistency/config.py:16` | 0.5 | As above |
| `WEIGHT_SCALE` | `modules/consistency/config.py:17` | 0.5 | As above |
| `SCALE_MIN_ANSWERED` | `modules/consistency/config.py:20` | 0.8 | Fraction of a scale side's items needed before it is compared |
| `RAADS_FOOTINGS` | `modules/consistency/config.py:25-31` | Table in 3.1 | 0–1 value of each RAADS-R option per period |
| `RAADS_FOOTING_BY_PARTNER_TIME` | `modules/consistency/config.py:34` | growing up → `young`; growing up and now → `both` | Which RAADS-R period is compared with a partner's period |
| `RAADS_DERIVE_TRUE` | `modules/consistency/config.py:36` | now → only_now; lifetime → now_and_young; young → only_young; both → now_and_young | RAADS-R option written for a derived "true"; sets its score (2 vs 3 on a symptom item) |
| `LONG_INTERVAL_DAYS` | `modules/consistency/config.py:40` | 90 | When a divergence is marked `long_interval` (no effect on flagging) |
| `DECIMALS` | `modules/consistency/config.py:43` | 4 | Rounding of magnitudes and scores |
| PASQ period keywords | `modules/consistency/extract.py:187` | See `PASQ_TIME` | Period read from each PASQ stem; drives the RAADS-R footing and the period note |
| Overlap membership, relation, flips, poles | `modules/consistency/registry/overlaps.json` | 98 groups | Which answers are compared and in which direction |
| `decision`, `canonical` per group | `modules/consistency/registry/overlaps.json` | all `undecided`, canonical 0 (1 for the two field groups) | Which questions are removed and which one is asked |

## 9. Overlaps found

98 groups: 39 across exams, 59 within one exam. 92 wording-level, 5 construct-level, 1
scale-level. 1 sourced (the QCAE–RAADS-R cross-check, `docs/OBJECTIVE.md:229-230`), 97
proposed. 93 can be compared now; 5 cannot (AACS: wording, anchors and sign convention not in
the repository; PAI-BOR: not administered and wording not in the repository).

**By relation**

| Relation | Across exams: wording | Across exams: construct / scale | Within an exam: wording | Within an exam: construct | Total |
|---|---|---|---|---|---|
| identical | 1 | 0 | 0 | 0 | 1 |
| near-identical | 5 | 0 | 14 | 1 | 20 |
| opposite pole | 4 | 0 | 5 | 2 | 11 |
| same construct | 26 | 2 construct + 1 scale | 37 | 0 | 66 |
| **Total** | **36** | **3** | **56** | **3** | **98** |

**By exam pair**

| Exam pair | Wording-level | Construct-level | Scale-level | Total |
|---|---|---|---|---|
| qcae ↔ raadsr | 16 | 0 | 1 | 17 |
| pasq ↔ raadsr | 15 | 0 | 0 | 15 |
| pasq ↔ qcae | 2 | 0 | 0 | 2 |
| raadsr (cover) ↔ anima_animus | 1 | 0 | 0 | 1 |
| raadsr (cover) ↔ jyotish | 1 | 0 | 0 | 1 |
| anima_animus ↔ soir | 1 | 0 | 0 | 1 |
| anima_animus ↔ aacs | 0 | 1 | 0 | 1 |
| paibor ↔ pasq | 0 | 1 | 0 | 1 |
| raadsr (within) | 27 | 0 | 0 | 27 |
| pasq (within) | 15 | 0 | 0 | 15 |
| qcae (within) | 10 | 0 | 0 | 10 |
| soir (within) | 4 | 0 | 0 | 4 |
| paibor (within) | 0 | 3 | 0 | 3 |

**Questions saved, if undecided groups were set to `ask_once`** (`plan qcae raadsr soir pasq
anima_animus jyotish`, 213 questions; preview only, nothing is decided):

| Relations treated as `ask_once` | Across exams only | All groups |
|---|---|---|
| identical | 1 | 1 |
| + near-identical | 6 | 26 |
| + opposite pole | 8 | 31 |
| + same construct | 27 | 77 |

**Routing and demographic fields against questionnaire items**

- `raadsr_cover_gender-anima_gender_identity`: the RAADS-R cover page's "gender" against
  `gender_identity`. The sheet's options are not in the repository, and whether its "gender"
  means sex or gender identity is not stated.
- `raadsr_cover_age-jyotish_birth_date`: age is fully determined by the birth date and the
  cover date.
- `anima_orientation-soir_desire`: `orientation` = asexual against SOI-R Desire items 7–9;
  compared only when orientation is asexual.
- `anima_presentation-aacs_self`: `presentation` (1–7) against the AACS self-rating; not
  compared until the AACS wording and sign convention are in the repository.

**Cross-check named by the documents:** `qcae_cognitive-raadsr_social_relatedness` (QCAE
Cognitive Empathy as a fraction of its range against 1 − RAADS-R Social Relatedness as a
fraction of its range; `docs/OBJECTIVE.md:229-230`).

### 9.1 Full list

| ID | Relation | Level | Members | Construct |
|---|---|---|---|---|
| `qcae7-raadsr68` | near-identical | wording | qcae.7, raadsr.68 | detecting_said_vs_meant |
| `qcae8-raadsr44` | opposite pole | wording | qcae.8, raadsr.44 (flipped) | detecting_interest_or_boredom |
| `qcae19-raadsr6` | near-identical | wording | qcae.19, raadsr.6 | putting_self_in_others_shoes |
| `qcae17-raadsr6` | opposite pole | wording | qcae.17, raadsr.6 (flipped) | putting_self_in_others_shoes |
| `qcae19-raadsr15` | same construct | wording | qcae.19, raadsr.15 (flipped) | putting_self_in_others_shoes |
| `qcae26-raadsr38` | opposite pole | wording | qcae.26, raadsr.38 (flipped) | involvement_with_film_characters |
| `qcae24-raadsr38` | same construct | wording | qcae.24, raadsr.38 | involvement_with_film_characters |
| `qcae4-raadsr25` | same construct | wording | qcae.4, raadsr.25 (flipped) | understanding_others_feelings |
| `qcae27-raadsr25` | same construct | wording | qcae.27, raadsr.25 | understanding_others_feelings |
| `qcae6-raadsr28` | same construct | wording | qcae.6, raadsr.28 (flipped) | recognising_embarrassment |
| `qcae2-raadsr45` | same construct | wording | qcae.2, raadsr.45 (flipped) | reading_nonverbal_emotion |
| `qcae9-raadsr60` | same construct | wording | qcae.9, raadsr.60 (flipped) | conversational_turn_taking |
| `qcae3-raadsr3` | same construct | wording | qcae.3, raadsr.3 (flipped) | sensing_social_intrusion |
| `qcae10-raadsr37` | same construct | wording | qcae.10, raadsr.37 | being_understanding |
| `qcae29-raadsr37` | same construct | wording | qcae.29, raadsr.37 | being_understanding |
| `qcae29-raadsr48` | same construct | wording | qcae.29, raadsr.48 | responding_to_others_problems |
| `raadsr1-37-53` | same construct | wording | raadsr.1, raadsr.37, raadsr.53 | being_understanding |
| `raadsr6-15` | opposite pole | wording | raadsr.6, raadsr.15 (flipped) | putting_self_in_others_shoes |
| `raadsr33-62` | same construct | wording | raadsr.33, raadsr.62 | normal_speech_prosody |
| `raadsr62-49` | same construct | wording | raadsr.62, raadsr.49 (flipped) | normal_speech_prosody |
| `raadsr62-4` | same construct | wording | raadsr.62, raadsr.4 (flipped) | normal_speech_prosody |
| `raadsr36-57` | same construct | wording | raadsr.36, raadsr.57 | pain_from_sound |
| `raadsr19-29` | same construct | wording | raadsr.19, raadsr.29 | tactile_sensitivity |
| `raadsr34-46-71` | near-identical | wording | raadsr.34, raadsr.46, raadsr.71 | fluctuating_sensory_intensity |
| `raadsr23-47` | same construct | wording | raadsr.23, raadsr.47 | ease_meeting_people |
| `raadsr26-21` | opposite pole | wording | raadsr.26, raadsr.21 (flipped) | group_conversation |
| `raadsr26-72` | same construct | wording | raadsr.26, raadsr.72 | enjoying_shared_conversation |
| `raadsr43-72` | same construct | wording | raadsr.43, raadsr.72 | enjoying_shared_conversation |
| `raadsr11-77` | same construct | wording | raadsr.11, raadsr.77 | valuing_close_relationships |
| `raadsr61-69` | same construct | wording | raadsr.61, raadsr.69 | preference_for_solitude |
| `raadsr30-63` | near-identical | wording | raadsr.30, raadsr.63 | distress_at_change_in_routine |
| `raadsr24-56` | same construct | wording | raadsr.24, raadsr.56 | distress_at_interrupted_topic |
| `raadsr32-50` | same construct | wording | raadsr.32, raadsr.50 | compulsion_to_continue_topic |
| `raadsr7-66` | near-identical | wording | raadsr.7, raadsr.66 | idiom_comprehension |
| `raadsr27-7` | same construct | wording | raadsr.27, raadsr.7 | literal_interpretation |
| `raadsr68-27` | same construct | wording | raadsr.68, raadsr.27 (flipped) | literal_interpretation |
| `raadsr44-45` | same construct | wording | raadsr.44, raadsr.45 | reading_nonverbal_emotion |
| `raadsr25-28` | same construct | wording | raadsr.25, raadsr.28 | understanding_others_feelings |
| `raadsr58-23` | same construct | wording | raadsr.58, raadsr.23 | ease_meeting_people |
| `raadsr5-64` | same construct | wording | raadsr.5, raadsr.64 | social_know_how |
| `raadsr20-22-54` | same construct | wording | raadsr.20, raadsr.22, raadsr.54 | social_camouflaging |
| `raadsr18-48` | same construct | wording | raadsr.18, raadsr.48 | responding_to_others_problems |
| `raadsr73-67` | same construct | wording | raadsr.73, raadsr.67 | sensory_overload |
| `qcae17-19` | opposite pole | wording | qcae.19, qcae.17 (flipped) | putting_self_in_others_shoes |
| `qcae13-19` | same construct | wording | qcae.19, qcae.13 | putting_self_in_others_shoes |
| `qcae15-19` | same construct | wording | qcae.19, qcae.15 | putting_self_in_others_shoes |
| `qcae24-26` | opposite pole | wording | qcae.26, qcae.24 (flipped) | involvement_with_film_characters |
| `qcae25-26` | opposite pole | wording | qcae.26, qcae.25 (flipped) | involvement_with_film_characters |
| `qcae24-25` | near-identical | wording | qcae.24, qcae.25 | involvement_with_film_characters |
| `qcae21-23` | near-identical | wording | qcae.21, qcae.23 | anxiety_contagion |
| `qcae30-31` | same construct | wording | qcae.30, qcae.31 | distress_at_others_upset |
| `qcae11-16` | same construct | wording | qcae.11, qcae.16 | considering_other_viewpoints |
| `qcae14-18` | near-identical | wording | qcae.14, qcae.18 | anticipating_others_reactions |
| `soir4-5` | same construct | wording | soir.4, soir.5 | acceptance_of_casual_sex |
| `soir5-6` | same construct | wording | soir.5, soir.6 (flipped) | acceptance_of_casual_sex |
| `soir7-9` | near-identical | wording | soir.7, soir.9 | uncommitted_sexual_fantasy |
| `soir2-3` | same construct | wording | soir.2, soir.3 | uncommitted_sexual_partners |
| `pasq1-8-15-50` | near-identical | wording | pasq.1(a), pasq.8(a), pasq.15(a), pasq.50(a) | self_rated_intelligence |
| `pasq22-29-57` | near-identical | wording | pasq.22(a), pasq.29(a), pasq.57(a) | school_grades |
| `pasq13-27-41` | same construct | wording | pasq.13(a), pasq.27(a), pasq.41(a) | ease_with_unfamiliar_people |
| `pasq49-55-56` | same construct | wording | pasq.49(a), pasq.55(a), pasq.56(a) | fear_of_rejection |
| `pasq18-19-40` | near-identical | wording | pasq.18(a), pasq.19(a), pasq.40(a) | rules_vs_feelings |
| `pasq46-53-54` | same construct | wording | pasq.46(a), pasq.53(a), pasq.54(a) | rules_vs_feelings |
| `pasq16-45-51` | near-identical | wording | pasq.16(a), pasq.45(a), pasq.51(a) | outward_vs_inward_attention |
| `pasq30-52` | near-identical | wording | pasq.30(a), pasq.52(a) | social_energy |
| `pasq37-44` | same construct | wording | pasq.37(a), pasq.44(a) | emotional_disclosure |
| `pasq6-7-14-42` | same construct | wording | pasq.6(a), pasq.7(a), pasq.14(a), pasq.42(a) | sociability_with_strangers |
| `pasq21-28` | near-identical | wording | pasq.21(a), pasq.28(a) | social_adaptiveness_vs_being_oneself |
| `pasq35-69-70` | same construct | wording | pasq.35(a), pasq.69(a), pasq.70(a) | social_versatility |
| `pasq61-67` | near-identical | wording | pasq.61(a), pasq.67(a) | distractibility |
| `pasq47-68` | same construct | wording | pasq.47(a), pasq.68(a) | anger_arousal |
| `pasq26-39` | same construct | wording | pasq.26(a), pasq.39(a) | technical_vs_humanities_interest |
| `pasq34-raadsr76` | near-identical | wording | pasq.34(b), raadsr.76 | reading_social_expectations |
| `pasq35-raadsr76` | opposite pole | wording | pasq.35(a), raadsr.76 (flipped) | reading_social_expectations |
| `pasq13-raadsr23` | same construct | wording | pasq.13(a), raadsr.23 | ease_meeting_people |
| `pasq6-raadsr23` | same construct | wording | pasq.6(a), raadsr.23 | ease_meeting_people |
| `pasq52-raadsr69` | same construct | wording | pasq.52(b), raadsr.69 | preference_for_solitude |
| `pasq58-raadsr69` | same construct | wording | pasq.58(b), raadsr.69 | preference_for_solitude |
| `pasq37-raadsr77` | same construct | wording | pasq.37(a), raadsr.77 | valuing_close_relationships |
| `pasq44-raadsr43` | same construct | wording | pasq.44(a), raadsr.43 | emotional_disclosure |
| `pasq41-raadsr5` | same construct | wording | pasq.41(b), raadsr.5 | social_know_how |
| `pasq32-raadsr63` | same construct | wording | pasq.32(a), raadsr.63 | preference_for_sameness |
| `pasq62-raadsr21` | same construct | wording | pasq.62(b), raadsr.21 | speaking_to_groups |
| `pasq42-raadsr47` | same construct | wording | pasq.42(a), raadsr.47 | ease_meeting_people |
| `pasq48-raadsr22` | same construct | wording | pasq.48(a), raadsr.22 | social_camouflaging |
| `pasq33-raadsr9` | same construct | wording | pasq.33(a), raadsr.9 | attention_to_detail |
| `pasq33-raadsr37` | near-identical | wording | pasq.33(b), raadsr.37 | being_understanding |
| `pasq33-qcae29` | same construct | wording | pasq.33(b), qcae.29 | being_understanding |
| `pasq35-qcae3` | same construct | wording | pasq.35(a), qcae.3 | reading_social_expectations |
| `raadsr_cover_gender-anima_gender_identity` | near-identical | wording | raadsr.cover.gender, anima_animus.gender_identity | gender |
| `raadsr_cover_age-jyotish_birth_date` | identical | wording | raadsr.cover.age, jyotish.birth_date | age |
| `anima_orientation-soir_desire` | same construct | wording | anima_animus.orientation, soir.[7..9] | sexual_desire_presence |
| `anima_presentation-aacs_self` | same construct | construct | anima_animus.presentation, aacs.[1..6] | masculine_feminine_polarity |
| `qcae_cognitive-raadsr_social_relatedness` | same construct | scale | qcae.[1..19], raadsr.[1..80] (flipped) | cognitive_empathy_vs_autistic_social_traits |
| `paibor1-7` | opposite pole | construct | paibor.1, paibor.7 (flipped) | mood_instability |
| `paibor13-21` | near-identical | construct | paibor.13, paibor.21 | impulsivity |
| `paibor22-24` | opposite pole | construct | paibor.22, paibor.24 (flipped) | spending_control |
| `paibor10-pasq47` | same construct | construct | paibor.10, pasq.47(b) | anger_arousal |

## 10. Instruments whose item text is not in the repository

- **AACS** (6 items, 11-point): wordings, anchors, numeric range and sign convention.
  Registered with text null; its one overlap (`anima_presentation-aacs_self`) waits for them.
- **PAI-BOR** (24 items, 4-point): wordings and anchors belong to the PAI's publisher; the
  repository has the paper's feature labels. Registered with text null and the label; its four
  overlaps are construct-level, from the labels. No module administers it.
- **SL-TDI**: item set proprietary; not registered.
- **Anima / Animus stage item bank**: not specified; not registered.
- **PASQ basic level**: questions not in the knowledgebase (`pasqbques.js` skipped); not
  registered. **PASQ contact level**: not developed.
- **PASQ primitive level**: wording present, scoring key absent.
- **Wechsler subtests**: performance tests, not questions.

When any of these is added, `python3 -m consistency build` registers the items, and the
construct-level overlaps can be re-checked against the wording.

## 11. Open points

Observations, for the owner:

1. Every group's `decision` is `undecided`; nothing is removed from any exam until the owner
   sets `ask_once`.
2. All item-level overlaps are `proposed` (found here from the wording); only the QCAE–RAADS-R
   cross-check is named in a project document.
3. `canonical` is the first member except in the two field groups (where the routing field
   and the birth date are canonical).
4. The RAADS-R cover page's "gender" field has no stated options or meaning (sex or gender
   identity).
5. The QCAE item numbers are EMERGE's, not the published order (`docs/modules/qcae.md:9-23`).
6. `docs/index/dimensions.md` §3.6 still describes the earlier anima/animus routing inputs
   (attraction values, polarity band); this module uses the current inputs in
   `docs/modules/anima-animus.md:28-35`.
7. The fidelity metric has no formula yet (`docs/OBJECTIVE.md:257-258`); `consistency.score.*`
   and `consistency.severity` are the values it can read.
