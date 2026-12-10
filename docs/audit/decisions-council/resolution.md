# Decisions council: reconciliation record

Date 2026-12-10. Every ruling here is **proposed** until the owner ratifies it. The
machine-readable form is `docs/audit/decisions-council/rulings.json`; scorers read their
formulas and parameters from it, and every number below is a parameter there.

Councilors (positions written independently, then reconciled here; no agent tool was available,
so the chair wrote the three positions separately before reading them together):

- psychometric: `docs/audit/decisions-council/psychometric.md`
- clinical / construct: `docs/audit/decisions-council/clinical.md`
- Jungian / systems design: `docs/audit/decisions-council/jungian-systems.md`

Each position cites repository lines and published work, and states a confidence per vote.

## 1. How the positions were reconciled

1. A unanimous vote stands.
2. Two of three: the majority stands. The dissent is recorded with its reason.
3. A councilor who defers on a point (outside their remit) is not counted; the others decide.
4. Numbers (weights): the median of the three councilors' values, per component.
5. Owner decisions already in force are not reopened (C1-C3 of 2026-12-10, no scores on screen,
   no legal text, no unordained rules).

## 2. Overlap leftovers (applied to `modules/consistency/registry/overlaps.json`)

Votes: P psychometric, C clinical, J Jungian/systems. K keep (compared), D drop.

| Point | Groups | P / C / J | Ruling | Confidence |
|---|---|---|---|---|
| A | `qcae7-raadsr68`, `qcae8-raadsr44`, `qcae19-raadsr6` | K / K / K | Keep both (`ask_both`); closed | high |
| B | `qcae24-25`, `qcae21-23`, `pasq22-29-57`, `pasq30-52` | K / K / K | Keep both (`ask_both`); closed | high |
| C | `qcae3-raadsr3` | D / K / K | Keep (compared) | medium |
| C | `raadsr62-4` | D / D / D | Drop | high |
| C | `pasq52-raadsr69` | D / D / K | Drop | high |
| C | `pasq62-raadsr21` | D / D / K | Drop | high |
| C | `pasq33-qcae29` | D / D / D | Drop | high |
| D | `paibor10-pasq47` | D / D / D | Drop stands | high |
| E | `qcae17-raadsr6`, `raadsr26-21`, `pasq35-raadsr76`, `qcae17-19`, `qcae26-raadsr38` | ratify ×3 | `same construct`, flip kept | high |
| F | PASQ 57 | ratify ×3 | Time frame `school years / growing up` | high |

**A.** A shared answer puts one response into both QCAE Cognitive and RAADS-R Social
Relatedness. Three readings use the gap between those two scores as evidence: the cross-check,
the clarity pair (`docs/visualizer/clarity-and-scene.md:142`) and the camouflaging rule
(`modules/insights/rules/cross.json:82`). RAADS-R cut points and the QCAE validation assume every
item answered in its own format. The saving is three questions of 243. The split-response
machinery and the fallback wording stay in `ask_once` for reference.

**B.** A merged item inside one four-item subscale counts one answer twice and inflates the
subscale's internal consistency (`docs/modules/qcae.md:100-102`); the PASQ key is not in the
repository, so a merged PASQ answer's effect cannot be checked. The psychometric councilor, whose
discipline proposed these merges in the overlap council, withdrew the support.

**C.** The new argument, not raised in the overlap council: PASQ (a)/(b) and RAADS-R on the `now`
footing are two-level (`docs/modules/consistency.md` §3.1), so a disagreement between two such
members always has magnitude 1 and is flagged at any threshold. Where the two statements are
commonly true together (`raadsr62-4`), or the implication runs one way and the compatible
direction is the common answer (`pasq52-raadsr69`, `pasq62-raadsr21`), or neither pole denies the
other item (`pasq33-qcae29`), the flag reads a coherent profile as inconsistent and asks the
subject to explain it. Dissent (J, on `pasq52-raadsr69` and `pasq62-raadsr21`, low confidence):
the prompt could surface material for the write-up. `qcae3-raadsr3` is kept: its QCAE side is
4-point, so at the `same construct` threshold (0.67) only a far-end answer is flagged, and that
combination is a real tension (dissent: P, medium confidence).

**D-E.** As the overlap council found (`docs/audit/overlap-council/resolution.md:80, 130-145`).

**F.** PASQ 57's stem names no period; its options do ("in school subjects"). The period reader
(`modules/consistency/extract.py`, `pasq_time`) now falls back to the options when the stem
names none. Only PASQ 57 changes; `registry/items.json` was rebuilt.

What changed in the module:

- each group above carries a `decisions_council` record (`ruling`, `reason`, `record`, `date`,
  `status`); the overlap council's `open` notes were removed; the four C drops have
  `status: dropped`;
- the planner now compares 88 groups across the full exam list (84 across the six administered
  exams); questions saved stay at 2;
- `docs/modules/consistency.md` §3 (new field), §11, §12.1, §12.2, §12.5 and §12.6 were updated;
- tests: two `RaadsrFromRaadsr` tests moved from the now-dropped `raadsr62-4` to `raadsr62-49`
  (also RAADS-R against a flipped RAADS-R item); new tests
  `test_decisions_council_rulings_applied` and `test_pasq57_time_frame`. 70 tests pass.

## 3. Polarity, AACS, routing

| Decision | Ruling | Votes | Confidence |
|---|---|---|---|
| TMF 7-point in place of the AACS 11-point | Accept | unanimous | high |
| Sign convention | 1 very masculine … 7 very feminine; normalised (mean − 1)/6, feminine high | unanimous | high |
| Neutral band | raw mean 3.5-4.5 (0.417-0.583 normalised), parameter `anima_animus.polarity.neutral_band_raw` | unanimous | medium |
| AACS wordings and norms | Moot: AACS not adopted; kept as a convergent target if the paper is obtained | unanimous | high |
| Agency / communion coordinates (McKenzie 2016) | Not adopted as the polarity read | unanimous | high |
| Routing C1, C2 | Settled by the owner's ordered-fallback ruling of 2026-12-10; ratify, no change | unanimous | high |
| Conscious gender position | Self-rated; the observer read and the self-observer gap are kept | unanimous | medium |

Band basis: the TMF midpoint is 4, and the midpoint of the published pilot means (2.56 men, 5.28
women; `docs/instruments/jungian.md:92`) is 3.92. No SD is in hand, so a norm-referenced band
cannot be computed yet. ±0.5 around 4 matches the presentation input's "4 = neither"
(`docs/modules/anima-animus.md:34`), which the clarity cross-check compares with polarity.

C1 and C2: the owner's order (`docs/research/anima-animus-routing.md:800-809`,
`docs/modules/anima-animus.md:44-52`) makes C1 attitude-anchored (step 2, own presentation,
before step 4, identity) and C2 eros-first where a partner-presentation preference exists (step
1). The TODO line "Anima routing rules C1 and C2 await ratification" can be closed. Polarity does
not route (`docs/modules/anima-animus.md:129-131`), so the neutral band affects only the
compliance read and the write-up, not the operative figure.

## 4. Formulas (all parameterised)

### SOI-R: average, 9-point by default (unanimous, high)

Facet = mean of its three coded items; global = mean of all nine (item 6 reversed). Minimum 2 of
3 per facet, 7 of 9 for the global. The 5-point form is accepted and recorded as
`observation.form`. Reason: one range (1-9) for facets and global, which the borderline feed
`soir.desire_behavior_gap` and retest agreement need; a mean tolerates a missing item.

### Borderline coordinate (structure: unanimous; weights: median)

`coordinate = Σ w_k·s_k / Σ w_k` over the components that have a value; null when none has. Range
0-1, higher = more borderline; `observation.value_range` = [0, 1]. Q_borderline is scaled by the
sum of the weights present.

| Component | s_k | P | C | J | **Ruling (median)** |
|---|---|---|---|---|---|
| DSM-5-TR criteria | mean of `borderline.dsm.1-9` | 0.30 | 0.30 | 0.25 | **0.30** |
| PAI-BOR features | centrality-weighted mean of `borderline.features.1-24` (central 1, 4, 5, 12, 14, 21, 23 at 2.0, others 1.0) | 0.25 | 0.20 | 0.15 | **0.20** |
| AMPD | mean of `borderline.ampd.*` | 0.20 | 0.20 | 0.15 | **0.20** |
| ICD-11 severity | `borderline.icd11.severity`, normalised | 0.15 | 0.10 | 0.10 | **0.10** |
| Bollas | `borderline.bollas.total` | 0.05 | 0.10 | 0.25 | **0.10** |
| Feeds | mean of the normalised feeds with a borderline direction (PAS, SOI-R gap, QCAE, Anima/Animus) | 0.05 | 0.10 | 0.10 | **0.10** |

The medians sum to 1.00. The RAADS-R feeds (a differential) go to
`borderline.states.autistic_overlap` and the Jyotish feeds (timing) to the reading window; neither
enters the coordinate (clinical councilor; no objection). CPTSD stays out of the coordinate as its
own dimensions (`docs/OBJECTIVE.md:147-149`). Confidence: medium for the structure, low for the
weights; the owner is expected to revisit them once the scorer runs.

### Fidelity: ratify `F_m = C_m·(0.30R + 0.30K + 0.40Q)` (unanimous, medium)

Weights stay in `tables.ingredient_weights`. Amendment (psychometric, no objection): a pair in
`tables.cross_checks` that the consistency module also compares as an overlap group
(`qcae_cognitive-raadsr_social_relatedness`; `anima_presentation-aacs_self`) is counted once: the
`A_x` pair is skipped when the consistency observation compared that group. Proposed field
`cross_checks[].consistency_group`. The Jungian councilor notes that the emergence stages are
tuned to the worked numbers (`docs/visualizer/clarity-and-scene.md:204-249`), so a weight change
moves stage boundaries.

## 5. Response to positive answers on `dcs.5a`, `dcs.5b`

Parameterised; the owner picks the action.

| Parameter | Recommended default | Options |
|---|---|---|
| `safety.self_harm.action` | `support_card` | `none`, `support_card`, `support_card_and_pause` |
| `safety.self_harm.threshold` | 1 (Rarely or more, on 0-4) | any 1-4 |
| `safety.self_harm.when` | `after_answer` (once recorded, before the next item) | — |
| `safety.self_harm.once_per` | `session` | — |
| `safety.self_harm.resources` | table by the account's country; international directory as fallback | — |

Scoring is unchanged (`borderline.dsm.5`, `docs/instruments/borderline-and-pas.md:86`), the card
shows no score, and the soul-image does not react at that moment. Votes: C and J for
`support_card` by default; P deferred on the action and set the constraint that the card comes
after the answer is recorded. Basis: instruments that ask these questions pair them with a
response to a positive answer (C-SSRS screen, Posner et al. 2011; PHQ-9 item 9, Simon et al.
2013), and asking does not raise ideation (Dazzi et al. 2014). The proposed card text and example
table entries are in `rulings.json` `safety`; the entries are to be checked when the table is
filled.

## 6. Key names and OBJECTIVE.md

| Key | Ruling | Votes |
|---|---|---|
| `pas.formula` | Ratify; `'<NL>(<nine symbols>)'`, plus marks kept | unanimous |
| `pas.normal_level` | Unrounded NL29 to one decimal; deviations read against `round_half_up` of it | P, J; C deferred |
| `pas.digit_symbol` | l+ l m h h+ (the charts); prose u/c not stored | P, J; C deferred |
| `qcae.split` | `(cog − 19)/57 − (aff − 12)/36`, −1 to 1, positive = cognitive higher | unanimous |
| `borderline.ampd.*` | `identity`, `self_direction`, `empathy`, `intimacy`, `negative_affectivity`, `antagonism`, `disinhibition` | unanimous |
| `borderline.icd11.*` | `severity`, `pattern.1-9`, `pattern.count`, `pattern.score` (replaces `borderline_pattern`) | unanimous |
| `borderline.cptsd.*` | ITQ names: `ptsd`, `affect_dysregulation`, `negative_self_concept`, `disturbed_relationships`, `impairment` | unanimous |
| `borderline.bollas.*` | Long slugs from the slug rule: `turbulence_as_primary_object`, `borderline_objects`, `widening_gyre`, `merger_through_affliction`, `fullness_and_emptiness`, `screen_objects_and_the_contractual_false_self`, `vertiginous_self`, `catastrophe_affinity`, `retreat_and_return`, plus `total` | J (high); P short (low); C no view |
| `borderline.features.*` | `1` … `24` | unanimous |
| `borderline.states.*` | `anxiety`, `narcissistic`, `ptsd`, `cptsd`, `depressive`, `dissociative`, `autistic_overlap` | unanimous |
| `journal.*` | The intake module's names: `journal.words`, `journal.entries_count`, `journal.span_days` (and the rest of `docs/modules/intake.md` §9.7) | unanimous |
| `consistency.*` | The module's names (`docs/modules/consistency.md` §5). `consistency.checked_modules` is not emitted: readers take the modules of the exams that carry `consistency.score.<exam>`; a divergence's severity is its `magnitude` and its modules those of `items[].exam` | unanimous |

On the Bollas slugs, the decisive point is mechanical: the lexicon's binding conditions are
construct names ("Turbulence as primary object: high", `modules/symbols/lexicon/alchemy.json:153`)
and the resolver turns a label into `borderline.bollas.<slug>` by rule
(`docs/visualizer/clarity-and-scene.md:1013`). Short slugs would need an alias table.

OBJECTIVE.md against the module documents (the module document wins in each case):

| Point | Ruling | Votes |
|---|---|---|
| Anima axes | The module's three reads (stage, polarity, type). OBJECTIVE's "carrier" is the type read's inferior mode; "integration" is the AIIA frame that organises the stage read; polarity is the TMF, not the AACS | J (high); others no view |
| QCAE split | The range-normalised gap, not the gap between raw totals | unanimous |
| RAADS-R "structure" subscale | None exists; read as Circumscribed Interests (as `docs/visualizer/forms.md:1153` already does) | C, J |
| Bollas constructs | Nine, adding Catastrophe affinity and Retreat and return | C, J |

## 7. Renames and edits other files need (not made here)

This council edited only `docs/audit/decisions-council/`, `modules/consistency/` and
`docs/modules/consistency.md`. The owners of these files should apply:

| File | Change |
|---|---|
| `modules/visualizer/maps/clarity.json` | `tables.journal.word_count_key` → `journal.words`, `entry_count_key` → `journal.entries_count`; drop `consistency.checked_modules` from `inputs` and derive it from `consistency.score.<exam>`; read divergence severity as `magnitude`; add `consistency_group` to the two `cross_checks` |
| `docs/visualizer/clarity-and-scene.md` | §2.2, §2.6, §4.1, §4.3: journal names as above; §2.4: `A_div` reading and the cross-check amendment; §4.3: mark the `pas.formula`, `ampd`, `features`, `states`, `bollas` rows ratified, replace the `icd11` and `cptsd` rows, and fill the ranges table (SOI-R average 9-point; polarity TMF 1-7 feminine high; coordinate 0-1; `pas.normal_level` unrounded; `pas.digit_symbol` l-ladder; `qcae.split` formula) |
| `modules/visualizer/schema/profile.schema.json` | journal key names; `borderline.icd11.pattern.*`; ITQ `cptsd` names |
| `modules/visualizer/samples/sample_full.json` | journal names; `borderline.cptsd.affect_regulation` → `affect_dysregulation`, `relationship_difficulty` → `disturbed_relationships`; `borderline.icd11.borderline_pattern` → `pattern.score`; `consistency.checked_modules` removed |
| `modules/visualizer/maps/motion.json`, `docs/visualizer/motion.md` | `borderline.bollas.turbulence` → `turbulence_as_primary_object`, `fullness_emptiness` → `fullness_and_emptiness`, `screen_objects` → `screen_objects_and_the_contractual_false_self` |
| `modules/instruments/borderline_pas.json`, `docs/instruments/borderline-and-pas.md` §2.5 | the same three Bollas slugs (item `profile_key`s and the scoring text) |
| `modules/insights/rules/borderline.json`, `docs/modules/insights.md` | `borderline.cptsd.affect_regulation` → `affect_dysregulation`, `relationship_difficulty` → `disturbed_relationships` |
| `modules/insights/rules/writing.json`, `modules/insights/keys.py`, `modules/insights/tests/fixtures/profile_cross.json` | `journal.word_count` → `journal.words`, `journal.entry_count` → `journal.entries_count` |
| `modules/profile/uprofile/registry/axes.json` | all renames in `rulings.json` `key_renames`; drop `consistency.checked_modules` |
| `modules/structure/tree.json` | journal names; `checked_modules` wording at the Da'at reads |
| `ui/prototype/js/data.js`, `ui/prototype/js/app.js` | journal, `cptsd`, `icd11` renames; `consistency.checked_modules` |
| `docs/ARCHITECTURE.md`, `docs/ui/frutiger-aero.md`, `docs/audit/council/resolution.md` | journal names where cited |
| `docs/OBJECTIVE.md` | §2.5 nine Bollas constructs; §2.6 three reads and TMF; §2.7 normalised split; §4 "structure" → Circumscribed Interests |
| `docs/modules/anima-animus.md` §2 | polarity instrument: TMF 7-point (self) plus the drafted observer form, not AACS 11-point; the neutral band |
| `docs/research/anima-animus-routing.md` §3.2 (line 780), §4 items 1-2 | band set; questions 1-2 answered here |
| `docs/modules/soi-r.md`, `docs/modules/pas.md`, `docs/modules/qcae.md`, `docs/modules/borderline.md` | record the rulings in §4 and §6 (aggregation and form; `pas.normal_level`, `pas.digit_symbol`, `pas.formula`; the split formula; the coordinate and key members) |
| `modules/consistency` (later) | the `aacs` exam slots should become TMF items read from `docs/instruments/jungian.md` once the TMF is administered |
| `TODO.md` | tick the decisions this record settles (§2 "Exams and overlaps") |

The borderline scorer (`modules/borderline/rulings.py`) and the SOI-R config
(`modules/soir/config.py`) already read this council's `rulings.json`; both were checked against
it and resolve (coordinate `ruled`, SOI-R `average` / `9-point`).

## 8. Left to the owner

Everything above is proposed. The points where the council's own confidence is low, and where
the owner's revisit matters most: the coordinate weights (§4), the neutral band (§3), the
self-harm action (§5), and the four C drops (§2).
