# Anima / Animus scorer (modules/anima_animus)

> **2026-12-12, readings as keys** (docs/VISION.md, fifteenth and nineteenth statements). The direct
> readings that were in `extra` are keys: `anima_animus.<figure>.stage_mean.1..4` (raw 1–5 means),
> `anima_animus.<figure>.face_score` (F) and `anima_animus.polarity.observer_scores`. The integration
> value and its components, the routing summaries (eros, compensatory and classical figure and their
> steps, own gender, same-sex, plural) and the type ties are made from other values of the module and
> are no longer stored (`extra.integration`, `extra.stage`, `extra.type`, and those `extra.routing`
> fields removed). `extra` keeps `item_status`, `routing.step_order` and `routing.step_notes`,
> `polarity.observers` and `config` (provenance). Anima / Animus is not a Borderline feed any more
> (seventeenth statement). Where this page says `extra.stage`, `extra.type.ties` or
> `extra.integration`, read the above.

Code: `modules/anima_animus/` (Python 3 standard library; `jsonschema` only for `--validate`).
Tests: `modules/anima_animus/tests/`. The module document [`anima-animus.md`](anima-animus.md)
is the source of record. Items and scoring rules come from
[`../instruments/jungian.md`](../instruments/jungian.md) and
`modules/instruments/jungian.json`; the routing schools are set out in
[`../research/anima-animus-routing.md`](../research/anima-animus-routing.md). This page
describes the code. Where the code had to assume something, the assumption is marked
**proposed**.

## 1. Use

Run from `modules/`:

```
python3 -m anima_animus score FILE                     # print the modules.anima_animus entry
python3 -m anima_animus score FILE --profile           # wrap it in a profile snapshot
python3 -m anima_animus score FILE --profile --validate   # and check it against profile.schema.json
python3 -m anima_animus score NEW.json --previous OLD.json   # a retake: OLD becomes history
python3 -m anima_animus score FILE --config CFG.json --rulings R.json --out OUT.json
python3 -m anima_animus route FILE                     # the routing steps only
python3 -m anima_animus config                         # the settings in force, with their status
python3 -m unittest discover -s anima_animus/tests -t . -v   # tests (also a CI step)
```

Exit code 2 and a message on stderr for an invalid file (an input outside its values, an
answer outside the item's scale, an item that is not on the form).

## 2. Pending decisions and their settings

Each decision that was open when the scorer was written is a setting. A setting starts at a
default marked `proposed`. If `docs/audit/decisions-council/rulings.json` exists, the
council's ruling replaces the default and is marked `ruled`, with the council's own status
kept beside it (`council_status`: the council rules `proposed` or `ratify` until the owner
ratifies). A file passed with `--config` overrides both and is marked `override`.
`python3 -m anima_animus config` prints every setting with its value, status and source, and
every observation carries the same report in `extra.config`.

| Setting | Values | Default | Council ruling read from rulings.json |
|---|---|---|---|
| `c1` | `attitude`, `identity` | `attitude` | `formulas.anima_routing`: C1 = attitude-anchored (ratify) |
| `c2` | `eros_first`, `compensation_first`, `plural` | `eros_first` | `formulas.anima_routing`: C2 = eros-first (ratify) |
| `conscious_position` (the read used at routing step 2) | `presentation`, `polarity_self`, `polarity_observer` | `presentation` | `formulas.polarity.routing`: polarity does not route; presentation is used |
| `polarity_conscious_read` | `self`, `observer` | `self` | `formulas.polarity.conscious_position`: self-rated |
| `polarity_points` (TMF scale) | integer | 7 | `formulas.polarity.ruling`: TMF 7-point |
| `polarity_feminine_high` (sign) | true, false | true | `formulas.polarity.ruling`: 1 = very masculine, 7 = very feminine |
| `neutral_band` (normalised 0–1) | [low, high] | raw 3.5–4.5 = [0.4167, 0.5833] | `formulas.polarity.neutral_band` |
| `polarity_min_items` | integer | 5 | `formulas.polarity.parameters` |
| `integration_weights`, `integration_gap_full` | see section 7 | all 1.0; 0.5 | none (**proposed**) |

The council's file is read by the paths above. A flat file (`{"c1": "identity", ...}`) or a
list of `{"id", "ruling"}` entries is also accepted, under the ids `c1`, `c2`, `tmf_scale`,
`neutral_band`, `aacs_sign`, `polarity_rater`, `conscious_position` and `polarity_min_items`;
ids it does not know are listed under `unrecognized_rulings`.

## 3. Input

A JSON document:

```json
{
  "subject_id": "s-001",
  "observed_at": "2026-12-01T10:00:00Z",
  "source": "in_app",
  "inputs": {"sex_at_birth": "male", "sex_now": "male", "gender_identity": "man",
             "orientation": "heterosexual", "presentation": 3, "partner_presentation": "unknown"},
  "responses": {"tmf_1": 3, "aa_anima_s1_1": 2, "aa_type_IT_1": 5, "...": "..."},
  "observers": [{"observer_id": "friend", "observed_at": "2026-12-03T09:00:00Z",
                 "answers": {"aa_pol_obs_1": 2, "...": "..."}}],
  "integration_anchors": {"attachment": 0.7, "emotional_intelligence": 0.6, "ego_development": 0.5}
}
```

- `inputs`: the six routing inputs of the module document. A missing input is `unknown`.
- `responses`: the self form, keyed by item id: `tmf_1`…`tmf_6` (1–7), the 32 stage and face
  items (1–5) and the 24 type items (1–5). An answer may be an object with `answer`; `null`,
  `""` and `"skip"` are unanswered.
- `observers`: one entry per observer, each with the six `aa_pol_obs_*` items (1–7).
- `integration_anchors`: optional, each 0–1 (section 7).
- Optional: `retake_count`, `observation_id`, `synthetic`.

The exam form of `modules/consistency` (exam → item → answer, with `_at` and `_meta`) is also
read: exam `anima_animus` gives the inputs, an exam whose items are all `aa_pol_obs_*` is one
observer (`_meta.observer_id`), and any other exam's items are self-form items by id (`tmf_1`…`tmf_6`
under their own ids). An `aacs` exam is not read here: the AACS is its own module (`modules/aacs`,
`docs/modules/aacs.md`), a separate reading from the TMF (docs/VISION.md thirteenth statement).

Fixtures: `modules/anima_animus/tests/fixtures/straight_man.json` (native form, synthetic),
`exam_form.json` (exam form, synthetic).

## 4. Routing

As the module document's routing table, steps 1–6, every step's answer stored. The operative
figure is the first answer in the step order; no answer gives `both` with basis 7.

| `c1` / `c2` | Step order |
|---|---|
| attitude / eros_first (as written) | 1, 2, 3, 4, 5, 6 |
| identity / eros_first | 1, 3, 4, 2, 5, 6 |
| attitude / compensation_first | 2, 4, 1, 3, 5, 6 |
| identity / compensation_first | 4, 2, 1, 3, 5, 6 |
| plural | as eros_first; when the first eros answer (steps 1, 3) and the first compensatory answer (steps 2, 4) disagree, operative = `both`, basis = the lower of the two steps |

- `figure.divergent_steps` lists every step whose answer differs from the operative figure,
  not only the later ones. For the module document's "straight man, feminine" row this adds
  step 5 (sex now male) to the listed 3, 4, 6, as the trans rows do ("5 if male").
- With operative `both` from step 7 there is no divergence; with operative `both` under
  `plural`, the steps that differ from the first answer in the order are listed.
- `conscious_position` other than `presentation`: step 2 reads the named polarity score; below
  the neutral band → anima, above → animus, inside → no answer. A missing polarity score falls
  back to the presentation input (**proposed**).
- In `extra.routing`: the eros, compensatory and classical figures with the steps that gave
  them (research section 3.2), and `same_sex_figure`: true when the operative figure is of
  the subject's own gender (the subject's gender from identity, else sex now, else sex at
  birth; null when none is known or the operative figure is `both`).

## 5. Reads

| Read | Rule (jungian.md) | Output |
|---|---|---|
| Polarity | self = (mean `tmf_1..6` − 1) / (points − 1), 5 of 6 answered; observer the same on `aa_pol_obs_1..6`, the mean over observers who reach 5 of 6; gap = self − observer | `polarity.self`, `.observer`, `.gap` on 0–1, feminine high (flipped when `polarity_feminine_high` is false) |
| Stage | d_k = (mean of stage-k items − 1) / 4; stage.k = d_k / Σd; null if Σd = 0 or a stage has < 2 answers | `anima.stage.1..4`, `animus.stage.1..4`; raw stage means in `extra.stage` |
| Face | F = mean(positive) − mean(negative); positive if F > 0, negative if F < 0 | `anima.face`, `animus.face`; F in `extra.stage` |
| Type | (mean of the mode's three items − 1) / 4, 2 of 3 answered | `type.IS` … `type.EF` on 0–1 |
| Ranking | dense ranking of the eight scores; needs all eight | `type.dominant`, `.auxiliary`, `.inferior` |

- Ties: the schema holds one mode per rank, so the value is the first tied mode in the order
  IS, ES, IN, EN, IT, ET, IF, EF; every tied mode is listed in `extra.type.ties`
  (taken, O41). The auxiliary is the second distinct score.
- A read that cannot be scored leaves its keys out; the routing keys are always written.

## 6. Output

The `modules.anima_animus` entry of `modules/visualizer/schema/profile.schema.json`:
`observation`, `values`, `key_meta` (the observer polarity, `rater: observer`), `history`
(with `--previous`), `extra`, `answers` and `answer_sets`.

- `answers` (since step 0b of the essence change, 2026-12-13): the answers as given, the take's own
  essence. Routing and self form under `anima_animus`, the type-mode items under `type_modes`, as
  `modules/profile/uprofile/registry/items.json` files them. Unanswered items have no row.
- `answer_sets`: each observer's six answers, on an answer set whose `rater` is `observer` (TC3-22). The
  profile store links each to the take it came with. The observer polarity is worked out from them.
- `observation.readings_version`: the version of `anima_animus/readings.py` the take was scored under.

- What a new take stores (group 4 of the essence change, 2026-12-20; server/examrunner/pipeline.py
  `essence_only`): the answers, the provenance and `readings_version`. The four routing answers (`anima_animus.input.sex_now`,
  `orientation`, `presentation`, `partner_presentation`) were stored as values in group 4; since 2026-12-20 (X21,
  statement 28) their one home is the answer rows and `anima_animus.readings.work_out` makes the four again from them,
  so a new take stores no value at all. The 34 readings
  (the six routing steps and the figure, both figures' four stages and face, the three polarity values, the eight
  type scores and the three ranks) are worked out when the vessel is opened, equal to what the scorer made.
  The 13 removed keys (the two routing answers `sex_at_birth` and `gender_identity`, which are pointers to "About
  you"; the eight stage means; the two face scores; `anima_animus.polarity.observer_scores`) are not stored and are
  dropped from older takes when they are opened. The scorer's own document still makes all of them; only what is
  stored changed. A take stored before the change keeps its stored readings; when it is opened, only the 13 removed
  keys leave it. Nothing stored is rewritten. Anima / Animus
  feeds no Borderline signal (seventeenth statement), so the Borderline scorer is given nothing of it either way (a
  server test shows its result is the same with the readings given back).
- `values` holds the module document's profile dimensions and nothing else. These are the
  keys the insights rules (`modules/insights/rules/*.json`), the visualizer maps
  (`modules/visualizer/maps/*.json`, `familiar.json` included) and the UI prototype read; a
  test greps those files and checks the set is the same. `anima_animus.projection` and
  `anima_animus.stage` in those files are Borderline feeds, not this module's output.
- `observation`: `polarity_range` [0, 1], `polarity_feminine_high`, `type_range` [0, 1], which
  the insights engine needs to read the polarity and type scores; `items_answered` /
  `items_total` over the 62 self-form items; `confidence` = the share of the self form
  answered (taken, O41); `retake_count` = the number of earlier takes in `history`.
- `--profile` wraps the entry in a snapshot whose `as_of` is the latest date among the self
  and observer observations.

## 7. Integration axis

OBJECTIVE §2.6 names a third axis, projection → integration, anchored on attachment,
emotional intelligence and ego development; the module document uses it as the frame that
organises the stage read, and the council ruled it is that frame and not a separate scored
axis. It has no profile key, so the scorer writes it to `extra.integration` only
(**proposed**):

- `projection` = 1 − min(|polarity.gap| / `integration_gap_full`, 1): the self–observer gap
  is the module's projection signal.
- `stage` = the centroid of the operative figure's spread, (Σ k·stage.k − 1) / 3: 0 at Eve or
  physical power, 1 at Sophia or meaning. Both spreads averaged when the operative figure is
  `both`.
- `face` = (F + 4) / 8 for the operative figure.
- `attachment`, `emotional_intelligence`, `ego_development`: taken as given (0–1) from
  `integration_anchors`. The instruments named for them (ECR-S, TEIQue-SF, WUSCT;
  docs/instruments/borderline-and-pas.md section 5) are not scored here.
- `value` = the weighted mean of the components present (`integration_weights`).

## 8. Open for the owner

- Ratify the council's polarity and routing rulings (all `proposed` / `ratify`).
- The integration axis: keep it as `extra` only, give it a profile key, or drop it; and its
  formula and weights.
- Ties in the type ranking and the per-observation confidence: the defaults written in section 6 (the tie order and the confidence) are taken (resolution O41, delegated under statement 21; 2026-12-20). Change either by saying so.
- The insights thresholds `aa_stage_flat`, `aa_polarity_gap_large`, `aa_polarity_gap_small`
  and `aa_type_low` are still undefined, so four AA rules stay blocked; the ranges are now
  known (0–1 for polarity, gap −1 to 1, type 0–1).
