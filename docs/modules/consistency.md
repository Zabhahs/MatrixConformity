# Consistency: overlapping questions across exams

> **2026-12-12** (docs/VISION.md, fifteenth statement): every comparison of a check (magnitude, flag,
> weight) is the key `consistency.comparisons`, no longer `extra.comparisons`; `combine` reads the key
> and, for a result stored before, `extra.comparisons` (`check.comparisons_of`). `extra` keeps `skipped`
> and `sources` (provenance) and `filled_responses` (the answers the scorers read; the RAADS-R scorer's
> standalone CLI reads them from there).
>
> **2026-12-13** (docs/design/essence.md section 5, corrections C20 and TC3-12): `check.run` still returns
> `filled_responses`, in memory, for the scorers. The exam runner no longer stores them. Each finished session's
> result is kept in the profile as a session record (role `record`: comparisons, divergences, ask-once record,
> the skipped overlaps). `readings.py` combines the records with `check.combine` (`readings.combined`) and works
> out the counts and scores (`readings.work_out`). The pipeline still stores the combined take in the profile,
> now without `filled_responses`. The exam runner's own copy of each
> session's check (`exam_session.consistency`) has no `filled_responses` either; it was written at the finish
> and is read only for a session finished before the profile kept session records. Since 2026-12-20 (X21, statement 28)
> a new finish leaves it empty, unless the profile could not keep the session's record, when it is the only copy.
>
> **2026-12-13, group 1 of the build plan** (docs/design/essence.md): a new combined take stores only
> `consistency.comparisons`, `consistency.divergences` and `consistency.asked_once` (values made where the
> exams meet, which stay stored while the owner's question Q4 is open), with its observation and `extra`.
> `consistency.count`, `consistency.unexplained` and every `consistency.score.*` are no longer stored: they are
> worked out from the combined take when Da'at's vessel is opened (`readings.work_out`), equal to what was
> stored. `consistency.severity` and `consistency.compared` are no longer stored and no longer read: nothing
> reads them, and the opening drops them from older takes too. `check.run` still computes all of them in
> memory (the trace on `check.run` and `python3 -m consistency check` show them). The session records are
> unchanged and stay out of the profile snapshot.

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
| AACS (self-rated polarity) | `aacs` | **No.** Six slots, 11 points, text null. The article's description of the items is kept beside them in `aacs_article` (below); the wordings, the numbers on the 11 points and which end is low are not printed in the article | 6, text null | `docs/modules/anima-animus.md` section 2; `docs/research/aacs/paper.md` |
| PAI-BOR | `paibor` | Yes, all 24, with anchors, subscales and RS items, from the Pittsburgh codebooks; the paper's feature labels kept beside them. Administered as the exam `paibor` | 24, label kept | `docs/research/pai-bor/source.md` §5; labels `docs/modules/borderline.md` §6 |
| SL-TDI | — | **No.** Item count and scale not in the repo | 0 | `docs/modules/anima-animus.md:135-158` |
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
| `origin` | PAI-BOR only: the codebook, the item's serial (19400-19423) and its page |
| `source` | `file:line` of the text |
| `response_scale` | `id`, `points`, `anchors`, `direction`, `values_in_repo` |
| `reverse_keyed` | As the instrument's key states (QCAE 17, 24, 25, 27; RAADS-R's 17 normative items; SOI-R 6; PAI-BOR RS items); `null` where the key is not in the repo |
| `scoring` | Subscale / facet the item is summed into, and keying |
| `time_frame` | Period the question asks about (SOI-R 1: past 12 months; RAADS-R: given by the answer; PASQ: read from the stem's wording) |
| `construct_tags` | `sourced` (documented subscale) and `proposed` (from wording and from the overlap groups the item is in) |

Items registered: qcae 31, raadsr 92 (80 items + 12 cover fields), soir 9, pasq 70,
anima_animus 6, jyotish 5, aacs 6 (text null), paibor 24; 243 in all, 237 with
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
| `decisions_council` (optional) | The decisions council's ruling on a group it was asked to settle: `ruling`, `reason`, `record` (section of `docs/audit/decisions-council/resolution.md`), `date`, `status`. Takes precedence over `council.ruling` where they differ (section 12.5) |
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
| AACS 11-point | not normalised: the ends and centre are known, the numbers on the points and which end is low are not |
| PAI-BOR 0–3 | x / 3 (3 = very true) |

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

What the profile keeps of these since group 1 of the build plan (2026-12-13): the combined take the exam
runner stores holds `consistency.divergences`, `consistency.asked_once` and `consistency.comparisons`. The
counts and scores are worked out from them when the vessel is opened. `consistency.severity` and
`consistency.compared` are not kept. The command's own output above is unchanged.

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
| `decision`, `canonical`, `status` per group | `modules/consistency/registry/overlaps.json` | Council rulings: 2 `ask_once` (the two field groups, canonical 1), 96 `ask_both`, 4 of them `dropped` | Which questions are removed, which one is asked, which groups are compared |
| `ask_once` per group | `modules/consistency/registry/overlaps.json` | 9 groups (2 applied, 7 fallbacks) | Wording, response format and mapping of the merged question |

## 9. Overlaps found

98 groups: 39 across exams, 59 within one exam. 96 wording-level, 1 construct-level, 1
scale-level. 1 sourced (the QCAE–RAADS-R cross-check, `docs/OBJECTIVE.md:229-230`), 93
proposed, 4 dropped by the overlap council. 93 can be compared now; 5 cannot (4 dropped; AACS:
point numbers and sign convention not in the repository). The PAI-BOR groups became
wording-level and comparable when the wordings came in (`docs/research/pai-bor/source.md`).

**By relation** (after the council's five relation corrections, section 12.4)

| Relation | Across exams: wording | Across exams: construct / scale | Within an exam: wording | Within an exam: construct | Total |
|---|---|---|---|---|---|
| identical | 1 | 0 | 0 | 0 | 1 |
| near-identical | 5 | 0 | 15 | 0 | 20 |
| opposite pole | 1 | 0 | 5 | 0 | 6 |
| same construct | 30 | 1 construct + 1 scale | 39 | 0 | 71 |
| **Total** | **37** | **2** | **59** | **0** | **98** |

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
| paibor ↔ pasq | 1 | 0 | 0 | 1 |
| raadsr (within) | 27 | 0 | 0 | 27 |
| pasq (within) | 15 | 0 | 0 | 15 |
| qcae (within) | 10 | 0 | 0 | 10 |
| soir (within) | 4 | 0 | 0 | 4 |
| paibor (within) | 3 | 0 | 0 | 3 |

**Questions saved** under the council's rulings: 2 (section 12.2).

**Routing and demographic fields against questionnaire items**

- `raadsr_cover_gender-anima_gender_identity`: the RAADS-R cover page's "gender" against
  `gender_identity`. Owner decision: the cover-page "gender" means the gender the subject
  identifies with, so it is the same field; it is asked once, as the Anima / Animus field.
- `raadsr_cover_age-jyotish_birth_date`: age is fully determined by the birth date and the
  cover date.
- `anima_orientation-soir_desire`: `orientation` = asexual against SOI-R Desire items 7–9;
  compared only when orientation is asexual.
- `anima_presentation-aacs_self`: `presentation` (1–7) against the AACS self-rating; not
  compared until the `aacs` slots have wording, numbered points and a confirmed direction
  (`docs/instruments/jungian.md` 1.6).

**Cross-check named by the documents:** `qcae_cognitive-raadsr_social_relatedness` (QCAE
Cognitive Empathy as a fraction of its range against 1 − RAADS-R Social Relatedness as a
fraction of its range; `docs/OBJECTIVE.md:229-230`).

### 9.1 Full list

| ID | Relation | Level | Members | Construct |
|---|---|---|---|---|
| `qcae7-raadsr68` | near-identical | wording | qcae.7, raadsr.68 | detecting_said_vs_meant |
| `qcae8-raadsr44` | opposite pole | wording | qcae.8, raadsr.44 (flipped) | detecting_interest_or_boredom |
| `qcae19-raadsr6` | near-identical | wording | qcae.19, raadsr.6 | putting_self_in_others_shoes |
| `qcae17-raadsr6` | same construct (was opposite pole) | wording | qcae.17, raadsr.6 (flipped) | putting_self_in_others_shoes |
| `qcae19-raadsr15` | same construct | wording | qcae.19, raadsr.15 (flipped) | putting_self_in_others_shoes |
| `qcae26-raadsr38` | same construct (was opposite pole) | wording | qcae.26, raadsr.38 (flipped) | involvement_with_film_characters |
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
| `raadsr26-21` | same construct (was opposite pole) | wording | raadsr.26, raadsr.21 (flipped) | group_conversation |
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
| `qcae17-19` | same construct (was opposite pole) | wording | qcae.19, qcae.17 (flipped) | putting_self_in_others_shoes |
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
| `pasq35-raadsr76` | same construct (was opposite pole) | wording | pasq.35(a), raadsr.76 (flipped) | reading_social_expectations |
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
| `pasq33-raadsr9` | same construct | wording | pasq.33(a), raadsr.9 | attention_to_detail (dropped) |
| `pasq33-raadsr37` | near-identical | wording | pasq.33(b), raadsr.37 | being_understanding |
| `pasq33-qcae29` | same construct | wording | pasq.33(b), qcae.29 | being_understanding |
| `pasq35-qcae3` | same construct | wording | pasq.35(a), qcae.3 | reading_social_expectations (dropped) |
| `raadsr_cover_gender-anima_gender_identity` | near-identical | wording | raadsr.cover.gender, anima_animus.gender_identity | gender |
| `raadsr_cover_age-jyotish_birth_date` | identical | wording | raadsr.cover.age, jyotish.birth_date | age |
| `anima_orientation-soir_desire` | same construct | wording | anima_animus.orientation, soir.[7..9] | sexual_desire_presence (dropped) |
| `anima_presentation-aacs_self` | same construct | construct | anima_animus.presentation, aacs.[1..6] | masculine_feminine_polarity |
| `qcae_cognitive-raadsr_social_relatedness` | same construct | scale | qcae.[1..19], raadsr.[1..80] (flipped) | cognitive_empathy_vs_autistic_social_traits |
| `paibor1-7` | opposite pole | wording | paibor.1, paibor.7 (flipped) | mood_instability |
| `paibor13-21` | near-identical | wording | paibor.13, paibor.21 | impulsivity |
| `paibor22-24` | opposite pole | wording | paibor.22, paibor.24 (flipped) | spending_control |
| `paibor10-pasq47` | same construct | wording | paibor.10, pasq.47(b) | anger_arousal (dropped) |

## 10. Instruments whose item text is not in the repository

- **AACS**: no longer without text. Exam `aacs` (module `aacs`) holds the six adopted wordings from
  `modules/instruments/aacs.json` on 0–10 (`aacs11`: 0 extremely masculine, 5 equally masculine and
  feminine, 10 extremely feminine), ruled by the owner (docs/VISION.md, eleventh to thirteenth
  statements; `docs/modules/aacs.md`). The article's own record stays beside them in the top-level
  `aacs_article` of `items.json`: each item's content as the article describes it, the Table 1
  variable names and loadings, the ends and centre of the continuum, the observer frame, α and
  variance. The TMF keeps its own ids (`tmf_1`…`tmf_6`) in the anima_animus exam; no ask-once or merge
  overlap joins the AACS to the TMF or to the BPD exams (`paibor`, `borderline_pas`).
- **SL-TDI**: item set not in hand; not registered.
- **Anima / Animus stage item bank**: not specified; not registered.
- **PASQ basic level**: questions not in the knowledgebase (`pasqbques.js` skipped); not
  registered. **PASQ contact level**: not developed.
- **PASQ primitive level**: wording present, scoring key absent.
- **Wechsler subtests**: performance tests, not questions.

When any of these is added, `python3 -m consistency build` registers the items, and the
construct-level overlaps can be re-checked against the wording.

## 11. Open points

Observations, for the owner:

1. Every group's `decision` is set from the overlap council's rulings (section 12); the
   points it left open were settled by the decisions council (12.5).
2. All item-level overlaps are `proposed` (found here from the wording) or `dropped`; only the
   QCAE–RAADS-R cross-check is named in a project document.
3. `canonical` is the first member except in the two field groups (where the routing field
   and the birth date are canonical).
4. The RAADS-R cover page's "gender" field: owner decision, it means the gender the subject
   identifies with. Its options on the sheet are still not in the repository; it is filled
   from the Anima / Animus answer.
5. PASQ 57 ("As far as my intelligence is concerned, I have had ... A's and B's in school
   subjects") is tagged `school years / growing up`: the period reader falls back to the
   options when the stem names no period (decisions council, 12.5 F).
6. The QCAE item numbers are EMERGE's, not the published order (`docs/modules/qcae.md:9-23`).
7. `docs/index/dimensions.md` §3.6 still describes the earlier anima/animus routing inputs
   (attraction values, polarity band); this module uses the current inputs in
   `docs/modules/anima-animus.md:28-35`.
8. The fidelity metric (`docs/visualizer/clarity-and-scene.md` §2) reads
   `consistency.divergences` (severity = `magnitude`, modules from `items[].exam`) and the
   `consistency.score.<exam>` keys (decisions council, `docs/audit/decisions-council/rulings.json`
   `keys.consistency`).

## 12. Overlap council rulings

The owner asked to "determine which of the 98 can be merged without losing definition or
clarity on the outcome; rank lexical and semantic gaps between redundancies to best word the
replacement single-fit question." Three members reviewed all 98 groups independently from
different disciplines: psychometric, linguistic and construct. Their opinions are in
`docs/audit/overlap-council/{psychometric,linguistic,construct}.md` and
`modules/consistency/council/*.json`. The reconciliation record is
`docs/audit/overlap-council/resolution.md`. The rulings are applied in
`registry/overlaps.json` (`decision`, `status`, `ask_once`, `council`).

How the rulings were reached:

- a unanimous verdict stands;
- with two of three, the majority stands, unless the dissent names a concrete downstream loss
  that the majority did not address. Then both items are kept (`ask_both`), and the ruling says
  so;
- where all three differ, both items are kept (no group fell here).

Gaps are the mean of the members' gaps. The construct member gave no lexical gap for the
PAI-BOR groups, which had labels only when the council sat, and no member gave one for the AACS and scale-level
groups. The combined rank orders the groups by the mean of the three members' ranks (each
member ranked by how safely a group merges), with ties broken by the mean of the two gaps.
1 is the safest merge.

### 12.1 Counts

| | merge | merge-with-split-response | keep-both | drop-overlap |
|---|---|---|---|---|
| psychometric | 6 | 3 | 84 | 5 |
| linguistic | 2 | 3 | 87 | 6 |
| construct | 2 | 0 | 91 | 5 |
| **Ruling** | **2** | **0** | **92** | **4** |

85 groups were unanimous. In 10 the majority stood. In 3 (`qcae7-raadsr68`,
`qcae8-raadsr44`, `qcae19-raadsr6`) two members voted for a split-response merge, and the
groups were kept because the construct member's dissent names a loss the majority did not
address. One shared answer would sit in both QCAE Cognitive and RAADS-R Social Relatedness. The
sourced cross-check (`qcae_cognitive-raadsr_social_relatedness`), the clarity pair
`qcae.cognitive` / `raadsr.social_relatedness` (`modules/visualizer/maps/clarity.json:1498-1500`)
and the insights cross rules (`modules/insights/rules/cross.json`) read those two scores as
independent instruments.

Merged (`ask_once`): `raadsr_cover_gender-anima_gender_identity` and
`raadsr_cover_age-jyotish_birth_date`. Dropped (`status: dropped`, not compared):
`pasq33-raadsr9`, `pasq35-qcae3`, `anima_orientation-soir_desire`, `paibor10-pasq47`, and, by
the decisions council (12.5), `raadsr62-4`, `pasq52-raadsr69`, `pasq62-raadsr21`,
`pasq33-qcae29`. All other groups: `ask_both`.

| Group | Question asked | Response format | Mapping rule |
|---|---|---|---|
| `raadsr_cover_gender-anima_gender_identity` | What gender do you identify with? (asked as `anima_animus.gender_identity`) | Single choice: Man / Woman / Non-binary / Not sure or prefer not to say (stored as man, woman, non-binary, unknown). | anima_animus.gender_identity = the answer; raadsr.cover.gender = the same value through value_map; unknown leaves the cover field blank. |
| `raadsr_cover_age-jyotish_birth_date` | What is your date of birth? (asked as `jyotish.birth_date`) | Date (day, month, year). | jyotish.birth_date = the answer; raadsr.cover.age = whole years from the birth date to raadsr.cover.date, else to the time the birth date was answered. A birth date is never derived from an age. |

### 12.2 Questions saved

`python3 -m consistency plan qcae raadsr soir pasq anima_animus jyotish aacs paibor`:

| Exam | Under the rulings | If the owner adopts every open merge in 12.5 |
|---|---|---|
| RAADS-R | 2 (cover `gender`, cover `age`) | 5 (also items 68, 44, 6) |
| QCAE | 0 | 2 (items 25, 23) |
| PASQ | 0 | 3 (items 29, 57, 52) |
| SOI-R, Anima / Animus, Jyotish, AACS, PAI-BOR | 0 | 0 |
| **Total** | **2** (243 → 241; the six administered exams 213 → 211) | **10** |

Under the rulings the planner compares 88 groups across the full list, 84 across the six
administered exams (92 and 88 before the decisions council dropped four groups, 12.5). The
"open merge" column is kept for reference: the decisions council closed those merges.

### 12.3 What the merges change in the published instruments' administered wording

- `raadsr_cover_gender-anima_gender_identity`: The RAADS-R cover page's 'gender' line is not asked; it is filled from the Anima / Animus answer. The cover page has no scoring use (docs/modules/raads-r.md:26-29), so no RAADS-R item wording, norm or cut point changes. The Anima / Animus field is asked in this wording with its documented values.
- `raadsr_cover_age-jyotish_birth_date`: The RAADS-R cover page's 'age' line is not asked; it is computed from the birth date. The cover page has no scoring use, so no RAADS-R item wording, norm or cut point changes. The derived age is exact.

No scored item of QCAE, RAADS-R, SOI-R or PASQ changes wording or response format under the
rulings.

### 12.4 Relation corrections

The registry defines `opposite pole` as the same statement worded in the opposite direction. In
five groups, at least two members judged that the two statements can both be true, so the pair
is not a negation. Their relation is now `same construct`. The flip is kept, because the members
still point in opposite directions. The threshold moves from 0.5 to 0.67 and the weight from 1.0
to 0.5.

| Group | From | To | Why |
|---|---|---|---|
| `qcae17-raadsr6` | opposite pole | same construct | All three: 'sometimes find it difficult' does not negate 'can put myself in other people's shoes' (linguistic: 'the relation is same construct, not opposite pole'). |
| `raadsr26-21` | opposite pole | same construct | All three: liking group conversation and finding it intimidating can both be true; the items are not complements. |
| `pasq35-raadsr76` | opposite pole | same construct | All three: the implication runs one way only; PASQ 35(b) 'don't change between groups' does not imply RAADS-R 76. |
| `qcae17-19` | opposite pole | same construct | Psychometric and linguistic: 'sometimes difficult' is compatible with 'easy', so the opposite-pole flip overstates the conflict. |
| `qcae26-raadsr38` | opposite pole | same construct | Psychometric and linguistic: disagreeing with 'often deeply involved' does not entail 'do not connect and cannot feel'. |

### 12.5 Decisions council rulings on the open points (proposed)

The points this section left open were settled by the decisions council
(`docs/audit/decisions-council/resolution.md` §2, machine-readable in
`docs/audit/decisions-council/rulings.json`). Each affected group carries a
`decisions_council` record (`ruling`, `reason`, `record`, `date`, `status`) in
`registry/overlaps.json`; where it differs from `council.ruling`, it takes precedence. The
overlap council's `open` notes were removed.

| Point | Groups | Ruling |
|---|---|---|
| A | `qcae7-raadsr68`, `qcae8-raadsr44`, `qcae19-raadsr6` | Keep both (`ask_both`); closed |
| B | `qcae24-25`, `qcae21-23`, `pasq22-29-57`, `pasq30-52` | Keep both (`ask_both`); closed |
| C | `qcae3-raadsr3` | Keep (compared) |
| C | `raadsr62-4`, `pasq52-raadsr69`, `pasq62-raadsr21`, `pasq33-qcae29` | Dropped (`status: dropped`) |
| D | `paibor10-pasq47` | Drop stands |
| E | the five groups in 12.4 | Relation corrections ratified |
| F | PASQ 57 | Time frame `school years / growing up`: `extract.pasq_time` reads the options when the stem names no period, and PASQ 57's school frame is in its options |

The drops in C share one reason: both members are two-level (PASQ (a)/(b), RAADS-R on the
`now` footing) or the pair is endorsed together by most people, so any disagreement has
magnitude 1 and the common, coherent combination is flagged whatever the threshold.

The material below is the overlap council's record of the open points, kept for reference. The
`ask_once` field of the A and B groups still holds the fallback wording; to adopt a merge
anyway, set the group's `decision` to `ask_once`, and the code applies it, including the split
response. To drop a group, set `status` to `dropped`.

**A. Split-response merges, two of three members for.** These are kept under the ruling
(12.1). If adopted, one answer feeds both QCAE Cognitive and RAADS-R Social Relatedness: the
cross-check, the clarity pair and the insights cross rules then read one shared answer per
merged item. Response format: Part A: Strongly disagree / Slightly disagree / Slightly agree / Strongly agree (QCAE 1-4). Part B: 'Was this true of you before you were 16?' Yes / No.

| Group | Fallback wording | Mapping rule | Change to administered wording |
|---|---|---|---|
| `qcae7-raadsr68` | I can tell when someone says one thing but means something else. | QCAE 7 = A (1-4, forward). RAADS-R 68 (normative 0/1/2/3): now = A >= 3, young = B Yes; now and young -> now_and_young (0), now only -> only_now (1), young only -> only_young (2), neither -> never (3). | QCAE 7 is administered in RAADS-R 68's wording ('pick up quickly if ... means another' becomes 'tell when ... means something else') with Part B added. RAADS-R 68 is answered as a 4-point agreement plus Yes/No instead of its four time-framed options. QCAE norms and reliabilities (Reniers et al., 2011) and RAADS-R cut points, sensitivity/specificity and alphas (Ritvo et al., 2011) were obtained on the original wordings and formats. |
| `qcae8-raadsr44` | I can tell whether someone is interested in, or bored by, what I am saying. | QCAE 8 = A (1-4, forward). RAADS-R 44 (symptom 3/2/1/0, stated in the negative): now = A <= 2, young = B No; now and young -> now_and_young (3), now only -> only_now (2), young only -> only_young (1), neither -> never (0). | QCAE 8 loses 'easily' and 'else'. RAADS-R 44's negative wording ('I cannot tell') is replaced by a positive stem and scored by reversal, and its four time-framed options by the two parts. Both instruments' published norms, cut points and reliabilities were obtained on the original wordings and formats. |
| `qcae19-raadsr6` | I can "put myself in other people's shoes" (imagine how things look from their point of view). | QCAE 19 = A (1-4, forward). RAADS-R 6 (normative 0/1/2/3): now = A >= 3, young = B Yes; options as for qcae7-raadsr68. | QCAE 19 ('I find it easy to put myself in somebody else's shoes') is administered in RAADS-R 6's wording with a gloss added; RAADS-R 6 gains the gloss and is answered in the two parts. Published norms, cut points and reliabilities were obtained on the original wordings and formats. |

**B. Merges proposed by the psychometric member only** (linguistic and construct: keep both).

| Group | Fallback wording | Response format | Mapping rule | Change to administered wording |
|---|---|---|---|---|
| `qcae24-25` | When I watch a film or play, I usually stay emotionally detached and don't get caught up in it. | QCAE 4-point agreement (1-4). | QCAE 24 = QCAE 25 = the rating; both are reverse-scored by the QCAE key (5 - rating). | QCAE 24 and 25 are replaced by one statement. Peripheral Responsivity then rests on 3 independent answers, one counted twice; the published alphas and factor structure were obtained on 4 separately answered items. |
| `qcae21-23` | I get worried or nervous when the people around me seem worried, nervous or panicky. | QCAE 4-point agreement (1-4). | QCAE 21 = QCAE 23 = the rating (both forward). | QCAE 21 and 23 are replaced by one statement. Emotion Contagion then rests on 3 independent answers, one counted twice; the published alphas and factor structure were obtained on 4. |
| `pasq22-29-57` | In school, my grades and test scores were usually (a) above average, mostly A's and B's. (b) about average, mostly C's. | PASQ forced choice (a) / (b). | PASQ 22 = PASQ 29 = PASQ 57 = the chosen option ((a) above average; (b) average). | Three posted PASQ stems and their options become one. The PASQ has no published norms or cut points; its scoring key is not in the repository. |
| `pasq30-52` | After an active day with people, or when I am tired, I usually (a) feel better staying involved with the people and things around me. (b) withdraw and want to be left alone. | PASQ forced choice (a) / (b). | PASQ 30 = PASQ 52 = the chosen option. | Two posted PASQ stems become one, and 30(b)'s 'enjoy reading' is dropped. The PASQ has no published norms; its scoring key is not in the repository. |

**C. Kept groups where one member voted to drop** (four now dropped, see the table above).

- `qcae3-raadsr3` (psychometric): sensing intrusion is not being surprised at feedback about
  rudeness.
- `raadsr62-4` (linguistic): "usually normal tone" and "sometimes too loud or soft, not aware of
  it" are compatible, so with the flip a consistent pair is flagged.
- `pasq52-raadsr69` (linguistic): withdrawing when tired is near-universal.
- `pasq62-raadsr21` (linguistic): public-speaking nerves are normative, and the situations
  differ.
- `pasq33-qcae29` (construct): no pole of PASQ 33 denies QCAE 29, so a flag reads a coherent
  profile as inconsistent.

**D. Dropped group with one member for keeping it.** `paibor10-pasq47` (linguistic: keep).
The PAI-BOR is now administered (exam `paibor`); the group is dropped, so PAI-BOR 10 and PASQ 47
are both asked and not compared.

**E. The five relation corrections in 12.4** (ratified by the decisions council).

### 12.6 Ruling table

Votes: P psychometric, L linguistic, C construct. K keep-both, M merge, S
merge-with-split-response, D drop-overlap. The gaps are the members' means (– where no member
gave one). The full per-member record is in `docs/audit/overlap-council/resolution.md`.

| # | ID | Items | Lexical gap | Semantic gap | Votes (P / L / C) | Ruling | Final wording (merged groups) | Rank |
|---|---|---|---|---|---|---|---|---|
| 1 | `qcae7-raadsr68` | qcae.7, raadsr.68 | 0.18 | 0.38 | S / S / K | keep-both (2 of 3 split; dissent's loss unaddressed) |  | 4 |
| 2 | `qcae8-raadsr44` | qcae.8, raadsr.44 (flipped) | 0.32 | 0.45 | S / S / K | keep-both (2 of 3 split; dissent's loss unaddressed) |  | 6 |
| 3 | `qcae19-raadsr6` | qcae.19, raadsr.6 | 0.20 | 0.37 | S / S / K | keep-both (2 of 3 split; dissent's loss unaddressed) |  | 5 |
| 4 | `qcae17-raadsr6` | qcae.17, raadsr.6 (flipped) | 0.55 | 0.52 | K / K / K | keep-both |  | 54 |
| 5 | `qcae19-raadsr15` | qcae.19, raadsr.15 (flipped) | 0.62 | 0.60 | K / K / K | keep-both |  | 82 |
| 6 | `qcae26-raadsr38` | qcae.26, raadsr.38 (flipped) | 0.55 | 0.50 | K / K / K | keep-both |  | 59 |
| 7 | `qcae24-raadsr38` | qcae.24, raadsr.38 | 0.55 | 0.52 | K / K / K | keep-both |  | 57 |
| 8 | `qcae4-raadsr25` | qcae.4, raadsr.25 (flipped) | 0.63 | 0.52 | K / K / K | keep-both |  | 65 |
| 9 | `qcae27-raadsr25` | qcae.27, raadsr.25 | 0.60 | 0.62 | K / K / K | keep-both |  | 76 |
| 10 | `qcae6-raadsr28` | qcae.6, raadsr.28 (flipped) | 0.63 | 0.50 | K / K / K | keep-both |  | 63 |
| 11 | `qcae2-raadsr45` | qcae.2, raadsr.45 (flipped) | 0.72 | 0.55 | K / K / K | keep-both |  | 79 |
| 12 | `qcae9-raadsr60` | qcae.9, raadsr.60 (flipped) | 0.67 | 0.52 | K / K / K | keep-both |  | 71 |
| 13 | `qcae3-raadsr3` | qcae.3, raadsr.3 (flipped) | 0.78 | 0.63 | D / K / K | keep-both |  | 92 |
| 14 | `qcae10-raadsr37` | qcae.10, raadsr.37 | 0.65 | 0.52 | K / K / K | keep-both |  | 68 |
| 15 | `qcae29-raadsr37` | qcae.29, raadsr.37 | 0.65 | 0.57 | K / K / K | keep-both |  | 80 |
| 16 | `qcae29-raadsr48` | qcae.29, raadsr.48 | 0.68 | 0.58 | K / K / K | keep-both |  | 84 |
| 17 | `raadsr1-37-53` | raadsr.1, raadsr.37, raadsr.53 | 0.45 | 0.32 | K / K / K | keep-both |  | 14 |
| 18 | `raadsr6-15` | raadsr.6, raadsr.15 (flipped) | 0.60 | 0.55 | K / K / K | keep-both |  | 91 |
| 19 | `raadsr33-62` | raadsr.33, raadsr.62 | 0.38 | 0.33 | K / K / K | keep-both |  | 12 |
| 20 | `raadsr62-49` | raadsr.62, raadsr.49 (flipped) | 0.68 | 0.45 | K / K / K | keep-both |  | 73 |
| 21 | `raadsr62-4` | raadsr.62, raadsr.4 (flipped) | 0.67 | 0.47 | K / D / K | keep-both; dropped by the decisions council |  | 77 |
| 22 | `raadsr36-57` | raadsr.36, raadsr.57 | 0.52 | 0.30 | K / K / K | keep-both |  | 25 |
| 23 | `raadsr19-29` | raadsr.19, raadsr.29 | 0.58 | 0.32 | K / K / K | keep-both |  | 33 |
| 24 | `raadsr34-46-71` | raadsr.34, raadsr.46, raadsr.71 | 0.43 | 0.23 | K / K / K | keep-both |  | 9 |
| 25 | `raadsr23-47` | raadsr.23, raadsr.47 | 0.62 | 0.40 | K / K / K | keep-both |  | 48 |
| 26 | `raadsr26-21` | raadsr.26, raadsr.21 (flipped) | 0.58 | 0.42 | K / K / K | keep-both |  | 47 |
| 27 | `raadsr26-72` | raadsr.26, raadsr.72 | 0.58 | 0.42 | K / K / K | keep-both |  | 45 |
| 28 | `raadsr43-72` | raadsr.43, raadsr.72 | 0.57 | 0.37 | K / K / K | keep-both |  | 38 |
| 29 | `raadsr11-77` | raadsr.11, raadsr.77 | 0.63 | 0.37 | K / K / K | keep-both |  | 41 |
| 30 | `raadsr61-69` | raadsr.61, raadsr.69 | 0.63 | 0.38 | K / K / K | keep-both |  | 44 |
| 31 | `raadsr30-63` | raadsr.30, raadsr.63 | 0.48 | 0.25 | K / K / K | keep-both |  | 13 |
| 32 | `raadsr24-56` | raadsr.24, raadsr.56 | 0.57 | 0.33 | K / K / K | keep-both |  | 36 |
| 33 | `raadsr32-50` | raadsr.32, raadsr.50 | 0.63 | 0.38 | K / K / K | keep-both |  | 51 |
| 34 | `raadsr7-66` | raadsr.7, raadsr.66 | 0.45 | 0.18 | K / K / K | keep-both |  | 26 |
| 35 | `raadsr27-7` | raadsr.27, raadsr.7 | 0.62 | 0.32 | K / K / K | keep-both |  | 60 |
| 36 | `raadsr68-27` | raadsr.68, raadsr.27 (flipped) | 0.63 | 0.48 | K / K / K | keep-both |  | 89 |
| 37 | `raadsr44-45` | raadsr.44, raadsr.45 | 0.65 | 0.37 | K / K / K | keep-both |  | 52 |
| 38 | `raadsr25-28` | raadsr.25, raadsr.28 | 0.48 | 0.32 | K / K / K | keep-both |  | 21 |
| 39 | `raadsr58-23` | raadsr.58, raadsr.23 | 0.63 | 0.45 | K / K / K | keep-both |  | 83 |
| 40 | `raadsr5-64` | raadsr.5, raadsr.64 | 0.60 | 0.32 | K / K / K | keep-both |  | 34 |
| 41 | `raadsr20-22-54` | raadsr.20, raadsr.22, raadsr.54 | 0.57 | 0.33 | K / K / K | keep-both |  | 37 |
| 42 | `raadsr18-48` | raadsr.18, raadsr.48 | 0.63 | 0.38 | K / K / K | keep-both |  | 49 |
| 43 | `raadsr73-67` | raadsr.73, raadsr.67 | 0.60 | 0.37 | K / K / K | keep-both |  | 43 |
| 44 | `qcae17-19` | qcae.19, qcae.17 (flipped) | 0.52 | 0.32 | K / K / K | keep-both |  | 23 |
| 45 | `qcae13-19` | qcae.19, qcae.13 | 0.50 | 0.35 | K / K / K | keep-both |  | 24 |
| 46 | `qcae15-19` | qcae.19, qcae.15 | 0.62 | 0.33 | K / K / K | keep-both |  | 35 |
| 47 | `qcae24-26` | qcae.26, qcae.24 (flipped) | 0.52 | 0.30 | K / K / K | keep-both |  | 27 |
| 48 | `qcae25-26` | qcae.26, qcae.25 (flipped) | 0.55 | 0.30 | K / K / K | keep-both |  | 32 |
| 49 | `qcae24-25` | qcae.24, qcae.25 | 0.35 | 0.15 | M / K / K | keep-both |  | 3 |
| 50 | `qcae21-23` | qcae.21, qcae.23 | 0.50 | 0.18 | M / K / K | keep-both |  | 15 |
| 51 | `qcae30-31` | qcae.30, qcae.31 | 0.58 | 0.27 | K / K / K | keep-both |  | 28 |
| 52 | `qcae11-16` | qcae.11, qcae.16 | 0.57 | 0.28 | K / K / K | keep-both |  | 16 |
| 53 | `qcae14-18` | qcae.14, qcae.18 | 0.42 | 0.25 | K / K / K | keep-both |  | 7 |
| 54 | `soir4-5` | soir.4, soir.5 | 0.72 | 0.28 | K / K / K | keep-both |  | 50 |
| 55 | `soir5-6` | soir.5, soir.6 (flipped) | 0.72 | 0.35 | K / K / K | keep-both |  | 62 |
| 56 | `soir7-9` | soir.7, soir.9 | 0.43 | 0.22 | K / K / K | keep-both |  | 18 |
| 57 | `soir2-3` | soir.2, soir.3 | 0.45 | 0.30 | K / K / K | keep-both |  | 29 |
| 58 | `pasq1-8-15-50` | pasq.1(a), pasq.8(a), pasq.15(a), pasq.50(a) | 0.45 | 0.33 | K / K / K | keep-both |  | 11 |
| 59 | `pasq22-29-57` | pasq.22(a), pasq.29(a), pasq.57(a) | 0.48 | 0.28 | M / K / K | keep-both |  | 10 |
| 60 | `pasq13-27-41` | pasq.13(a), pasq.27(a), pasq.41(a) | 0.63 | 0.43 | K / K / K | keep-both |  | 46 |
| 61 | `pasq49-55-56` | pasq.49(a), pasq.55(a), pasq.56(a) | 0.72 | 0.47 | K / K / K | keep-both |  | 64 |
| 62 | `pasq18-19-40` | pasq.18(a), pasq.19(a), pasq.40(a) | 0.43 | 0.35 | K / K / K | keep-both |  | 20 |
| 63 | `pasq46-53-54` | pasq.46(a), pasq.53(a), pasq.54(a) | 0.72 | 0.45 | K / K / K | keep-both |  | 61 |
| 64 | `pasq16-45-51` | pasq.16(a), pasq.45(a), pasq.51(a) | 0.50 | 0.33 | K / K / K | keep-both |  | 19 |
| 65 | `pasq30-52` | pasq.30(a), pasq.52(a) | 0.48 | 0.23 | M / K / K | keep-both |  | 8 |
| 66 | `pasq37-44` | pasq.37(a), pasq.44(a) | 0.60 | 0.42 | K / K / K | keep-both |  | 39 |
| 67 | `pasq6-7-14-42` | pasq.6(a), pasq.7(a), pasq.14(a), pasq.42(a) | 0.63 | 0.42 | K / K / K | keep-both |  | 42 |
| 68 | `pasq21-28` | pasq.21(a), pasq.28(a) | 0.52 | 0.33 | K / K / K | keep-both |  | 17 |
| 69 | `pasq35-69-70` | pasq.35(a), pasq.69(a), pasq.70(a) | 0.67 | 0.45 | K / K / K | keep-both |  | 55 |
| 70 | `pasq61-67` | pasq.61(a), pasq.67(a) | 0.53 | 0.32 | K / K / K | keep-both |  | 22 |
| 71 | `pasq47-68` | pasq.47(a), pasq.68(a) | 0.63 | 0.48 | K / K / K | keep-both |  | 58 |
| 72 | `pasq26-39` | pasq.26(a), pasq.39(a) | 0.77 | 0.45 | K / K / K | keep-both |  | 67 |
| 73 | `pasq34-raadsr76` | pasq.34(b), raadsr.76 | 0.32 | 0.50 | K / K / K | keep-both |  | 31 |
| 74 | `pasq35-raadsr76` | pasq.35(a), raadsr.76 (flipped) | 0.55 | 0.53 | K / K / K | keep-both |  | 66 |
| 75 | `pasq13-raadsr23` | pasq.13(a), raadsr.23 | 0.58 | 0.45 | K / K / K | keep-both |  | 56 |
| 76 | `pasq6-raadsr23` | pasq.6(a), raadsr.23 | 0.65 | 0.47 | K / K / K | keep-both |  | 69 |
| 77 | `pasq52-raadsr69` | pasq.52(b), raadsr.69 | 0.65 | 0.53 | K / D / K | keep-both; dropped by the decisions council |  | 86 |
| 78 | `pasq58-raadsr69` | pasq.58(b), raadsr.69 | 0.65 | 0.47 | K / K / K | keep-both |  | 70 |
| 79 | `pasq37-raadsr77` | pasq.37(a), raadsr.77 | 0.65 | 0.47 | K / K / K | keep-both |  | 72 |
| 80 | `pasq44-raadsr43` | pasq.44(a), raadsr.43 | 0.57 | 0.45 | K / K / K | keep-both |  | 53 |
| 81 | `pasq41-raadsr5` | pasq.41(b), raadsr.5 | 0.67 | 0.48 | K / K / K | keep-both |  | 75 |
| 82 | `pasq32-raadsr63` | pasq.32(a), raadsr.63 | 0.67 | 0.50 | K / K / K | keep-both |  | 81 |
| 83 | `pasq62-raadsr21` | pasq.62(b), raadsr.21 | 0.62 | 0.52 | K / D / K | keep-both; dropped by the decisions council |  | 78 |
| 84 | `pasq42-raadsr47` | pasq.42(a), raadsr.47 | 0.65 | 0.48 | K / K / K | keep-both |  | 74 |
| 85 | `pasq48-raadsr22` | pasq.48(a), raadsr.22 | 0.68 | 0.53 | K / K / K | keep-both |  | 87 |
| 86 | `pasq33-raadsr9` | pasq.33(a), raadsr.9 | 0.72 | 0.65 | D / D / D | drop-overlap |  | 97 |
| 87 | `pasq33-raadsr37` | pasq.33(b), raadsr.37 | 0.32 | 0.52 | K / K / K | keep-both |  | 30 |
| 88 | `pasq33-qcae29` | pasq.33(b), qcae.29 | 0.68 | 0.58 | K / K / D | keep-both; dropped by the decisions council |  | 90 |
| 89 | `pasq35-qcae3` | pasq.35(a), qcae.3 | 0.73 | 0.62 | D / D / D | drop-overlap |  | 96 |
| 90 | `raadsr_cover_gender-anima_gender_identity` | raadsr.cover.gender, anima_animus.gender_identity | 0.27 | 0.05 | M / M / M | merge | What gender do you identify with? | 1 |
| 91 | `raadsr_cover_age-jyotish_birth_date` | raadsr.cover.age, jyotish.birth_date | 0.35 | 0.02 | M / M / M | merge | What is your date of birth? | 2 |
| 92 | `anima_orientation-soir_desire` | anima_animus.orientation, soir.[7..9] | 0.88 | 0.72 | D / D / D | drop-overlap |  | 98 |
| 93 | `anima_presentation-aacs_self` | anima_animus.presentation, aacs.[1..6] | – | 0.47 | K / K / K | keep-both |  | 93 |
| 94 | `qcae_cognitive-raadsr_social_relatedness` | qcae.[1..19], raadsr.[1..80] (flipped) | – | 0.53 | K / K / K | keep-both |  | 94 |
| 95 | `paibor1-7` | paibor.1, paibor.7 (flipped) | 0.60 | 0.28 | K / K / K | keep-both |  | 85 |
| 96 | `paibor13-21` | paibor.13, paibor.21 | 0.35 | 0.18 | K / K / K | keep-both |  | 40 |
| 97 | `paibor22-24` | paibor.22, paibor.24 (flipped) | 0.62 | 0.28 | K / K / K | keep-both |  | 88 |
| 98 | `paibor10-pasq47` | paibor.10, pasq.47(b) | 0.70 | 0.57 | D / K / D | drop-overlap |  | 95 |
