# Decisions council: psychometric position

Councilor: psychometrician. Remit: measurement properties, scoring rules, normalisation,
composite construction and the effect of each decision on reliability and on comparisons
between scores. Written independently of the other two positions.

Access marks follow `docs/instruments/borderline-and-pas.md` §1: **repo** (read in this
repository, with line numbers), **recall** (stated from knowledge of the published work, not
re-read here). Confidence: **high** (the evidence decides it), **medium** (a defensible choice
among close options), **low** (a placeholder until data exist).

## 1. Overlap leftovers

### A. Split-response merges (`qcae7-raadsr68`, `qcae8-raadsr44`, `qcae19-raadsr6`): keep both

- One answer scored into two scales creates **local item dependence** across instruments. The
  correlation between QCAE Cognitive and RAADS-R Social Relatedness is then inflated by shared
  method and shared content, not by the trait (Yen 1993, *J. Educ. Meas.* 30(3), 187-213,
  recall). The project reads that correlation as evidence in three places: the sourced
  cross-check, the clarity pair (`docs/visualizer/clarity-and-scene.md:142`) and the insights
  cross rules (repo, `docs/audit/overlap-council/resolution.md:48-55`).
- RAADS-R cut points (31/15/4/16, total 65) and their sensitivity/specificity were obtained
  with every item answered in its four time-framed options (Ritvo et al. 2011, recall;
  `docs/modules/consistency.md` §3.4, repo). A rebuilt option from a 4-point rating plus Yes/No
  is a different response process.
- The saving is three questions out of 243 (`docs/modules/consistency.md` §12.2, repo).
- **Vote: keep both; close.** Confidence: high.

### B. Psychometric-only merges (`qcae24-25`, `qcae21-23`, `pasq22-29-57`, `pasq30-52`): keep both

The overlap council's psychometric member proposed these. On review I withdraw the support.
Inside one subscale, a merged item is counted twice: Peripheral Responsivity and Emotion
Contagion each have four items (repo, `docs/modules/qcae.md:100-102`), so a merge removes a
quarter of the independent information and inflates alpha artificially (Spearman-Brown on a
duplicated item, recall: Nunnally & Bernstein 1994). For the PASQ the key is server-side and not
in the repository (repo, `modules/consistency/registry/items.json`, `exams.pasq.note`), so the
effect of one answer standing for three cannot be checked at all. **Vote: keep both; close.**
Confidence: high.

### C. Contested keeps

The decisive property is the response format. PASQ members are (a)/(b); a RAADS-R member on the
`now` footing is 0/1 (repo, `docs/modules/consistency.md` §3.1). Between two two-level members
the magnitude is 0 or 1, so the relation's threshold (0.5 or 0.67, §3.2) cannot separate a
mild from a sharp disagreement. If the implication between the items runs one way only, the
compatible direction is flagged as often as the incompatible one.

| Group | Formats | Vote | Reason | Confidence |
|---|---|---|---|---|
| `qcae3-raadsr3` | 4-point vs 0/1 (flipped) | drop | Sensing intrusion (self-monitoring) and being told one was rude (often about content) are distinct; the base rate of "surprised to be called rude" is not tied to monitoring | medium |
| `raadsr62-4` | 0/1 vs 0/1 (flipped) | drop | "Usually a normal tone" and "sometimes too loud or soft" are both true for most respondents; with the flip, endorsing both gives magnitude 1. Both items already sit in the Language subscale | high |
| `pasq52-raadsr69` | 0/1 vs 0/1 | drop | One-way: RAADS-R 69 implies (b), (b) does not imply 69; (b) is the modal answer | high |
| `pasq62-raadsr21` | 0/1 vs 0/1 | drop | Public-speaking anxiety is normative (the modal answer is (b)); multi-party conversation is another situation | high |
| `pasq33-qcae29` | 0/1 vs 4-point | drop | A forced choice between "logical" and "understanding" does not negate being confided in | high |

### D. `paibor10-pasq47`: drop stands

PAI-BOR is not administered and its wording is not in the repository (repo,
`docs/modules/borderline.md:157`). A group that can never be compared at wording level adds
nothing. Confidence: high.

### E. Relation corrections: ratify all five

`opposite pole` is defined as the same statement worded in the opposite direction (repo,
`docs/modules/consistency.md` §3). In each of the five groups the two statements can both be
true (repo, `docs/audit/overlap-council/resolution.md:130-145`), so the stricter threshold and
lower weight of `same construct` are the correct treatment. Confidence: high.

### F. PASQ 57 time frame: `school years / growing up`

The stem names no period; the options do ("in school subjects", "report cards"; repo,
`modules/consistency/registry/items.json`, PASQ 57). The period reader should fall back to the
options. Checked: only PASQ 57 changes under that rule. Confidence: high.

## 2. TMF, AACS, routing, polarity

- **TMF 7-point replaces AACS 11-point: accept.** The TMF has open item text, alpha .94 (pilot),
  a single factor, a one-year retest r = .75 and three samples (repo,
  `docs/instruments/jungian.md:58`); the AACS has one study and no item text (repo,
  `docs/instruments/jungian.md:57`). Normalising to 0-1 makes the point count irrelevant
  downstream (repo, `docs/instruments/jungian.md:129-134`). Confidence: high.
- **Neutral band:** raw mean 3.5-4.5 (0.417-0.583 normalised). The scale midpoint is 4; the
  published pilot means are 2.56 (men) and 5.28 (women), midpoint 3.92 (repo,
  `docs/instruments/jungian.md:92`). No SD is in hand, so a norm-referenced band (e.g. ±0.5 SD)
  cannot be computed yet. ±0.5 scale point is the band that rounds to the presentation input's
  "4 = neither" (repo, `docs/modules/anima-animus.md:34`). Parameterise it. Confidence: medium.
- **AACS wordings, norms, sign:** moot once TMF is adopted; the sign is fixed at
  1 = masculine, 7 = feminine (repo, `docs/instruments/jungian.md:87-89`). Agency/communion
  (Bakan 1966 via McKenzie 2016) are two dimensions, measured by instruments such as the PAQ
  and BSRI that score two separate scales (repo, `docs/instruments/jungian.md:59-60`); they do
  not give the single continuum the module defines. Do not adopt as the polarity read.
  Confidence: high.
- **Routing C1/C2:** outside my remit; I note only that the owner's ordered-fallback rule
  (repo, `docs/research/anima-animus-routing.md:800-809`) is deterministic and testable.
- **Polarity, conscious position:** self-rated. The observer form is drafted, unvalidated and
  may have more than one rater (repo, `docs/instruments/jungian.md:131-132`); the self form is
  the validated one. Confidence: medium.

## 3. Formulas

### SOI-R: average, 9-point

- **Average** (mean of items). Facets and global then share the 1-9 range, which the borderline
  feed `soir.desire_behavior_gap` (behaviour minus desire, repo, `docs/modules/borderline.md:180`)
  and the retest agreement on normalised values need. A mean also tolerates one missing item
  without changing the metric; a sum does not. The manual allows either (repo,
  `docs/modules/soi-r.md:40`). Minimum answered: 2 of 3 per facet, 7 of 9 for the global.
  Confidence: high.
- **9-point form** as default: it is the published primary form, with the alphas .85/.87/.86/.83
  (repo, `docs/modules/soi-r.md:42-47`); the 5-point form (alphas .81-.85, repo, :63-64) is
  accepted and normalised by (x − 1)/4. Record `observation.form`. Confidence: high.

### Borderline coordinate

A composite of unvalidated and validated parts has no criterion to fit weights to. The
literature on improper linear models shows that unit or rational a-priori weights predict about
as well as fitted ones when no criterion sample exists (Dawes 1979, *Am. Psychol.* 34(7),
571-582; Wainer 1976, *Psychol. Bull.* 83(2), 213-217; recall). So: a weighted mean of 0-1
components with rational weights, missing components dropped and weights renormalised, and
every weight a parameter. My weights: DSM criterion vector 0.30, PAI-BOR features 0.25 (the
only component with a validated cut-off, 38, AUC .95; repo, `docs/modules/borderline.md:131-134`),
AMPD 0.20, ICD-11 severity 0.15, Bollas 0.05, feeds 0.05. The drafted blocks (`dcs`, `bollas`)
have no reliability evidence yet (repo, `docs/instruments/borderline-and-pas.md:354-371`),
hence low weight on Bollas. Range 0-1. Confidence: low (weights), high (form).

### Fidelity formula: ratify the form

`F_m = C_m·(0.30R + 0.30K + 0.40Q)` (repo, `docs/visualizer/clarity-and-scene.md:59-71`).
Coverage multiplies, which is right: an incomplete scale is not a reliable scale. The additive
inner term is a rational weighting of the kind above. One defect: the QCAE / RAADS-R pair is
counted twice in `K_m`, once as the cross-module agreement `A_x` (:142) and once through the
consistency module's scale-level overlap group `qcae_cognitive-raadsr_social_relatedness`
(`A_div`, :136). Count it once: skip the `A_x` pair when the consistency observation compared
the same group. Confidence: medium.

### Self-harm items `dcs.5a`, `dcs.5b`

Scoring must not change: the answer enters `borderline.dsm.5` as drafted (repo,
`docs/instruments/borderline-and-pas.md:86`). Whatever the app shows must come **after** the
answer is recorded, so that it cannot change the answer (a reactive measurement effect).
Asking about suicidal ideation does not increase it (Dazzi et al. 2014, *Psychol. Med.* 44(16),
3361-3363, recall). I defer the choice of response to the clinical councilor. Confidence:
high (on the scoring constraint).

## 4. Key names

| Key | Vote | Reason | Confidence |
|---|---|---|---|
| `pas.formula` | ratify | One string, the published form | high |
| `pas.normal_level` | unrounded, one decimal | Rounding is a scoring step (repo, `docs/modules/pas.md:62-63, 280`); storing the rounded value loses information and the published cases print the unrounded NL (8.9, 11.5; :125-129) | high |
| `pas.digit_symbol` | l+ l m h h+ | The charts are the scoring table (repo, `docs/modules/pas.md:143`); the prose bands cut elsewhere (:206-213). The ladder is already what retest agreement uses (repo, `docs/visualizer/clarity-and-scene.md:133`) | high |
| `qcae.split` | (cog − 19)/57 − (aff − 12)/36 | A raw difference of totals mixes a 57-point and a 36-point range; normalise first (repo, `docs/modules/qcae.md:114-116`). Positive = cognitive higher | high |
| `borderline.cptsd.*` | ITQ names: `ptsd`, `affect_dysregulation`, `negative_self_concept`, `disturbed_relationships`, `impairment` | Name each key for the scale that produces it and in its scoring direction (higher = worse); `affect_regulation` reads in the wrong direction | high |
| `borderline.icd11.*` | `severity`, `pattern.1-9`, `pattern.count`, `pattern.score` | As the drafted scoring writes them (repo, `docs/instruments/borderline-and-pas.md:118-124`) | medium |
| `borderline.ampd.*`, `.features.*`, `.states.*` | ratify | Both proposals agree | high |
| `borderline.bollas.*` | short slugs (`turbulence`, `fullness_emptiness`, `screen_objects`) | Shorter; used by the item bank that produces the values | low (no measurement stake) |
| `journal.*` | the intake module's names | The producer's names; any other is a translation layer | high |
| `consistency.*` | the consistency module's names | Same | high |

## 5. OBJECTIVE.md against module documents

The module documents are the source of truth (wave brief). Where OBJECTIVE says "signed gap
between the two totals" (repo, `docs/OBJECTIVE.md:226`), the module's range-normalised gap is
the only one that is interpretable. No view on the other three.
