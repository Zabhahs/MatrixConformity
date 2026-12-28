# Clarity and the scene contract

The owner: "the higher the 'clarity' or fidelity of total inputs the better we can manifest it."
This document turns that into numbers. It defines the fidelity metric of OBJECTIVE section 3,
the `clarity.*` namespace that carries it into the soul-image (OBJECTIVE section 4, channel
*Clarity / resolution*), the profile snapshot the visualizer reads, the scene state the renderer
consumes, and the resolver that turns one into the other.

Five maps feed the scene, one namespace each, plus the render style:

| Namespace | Map | Design |
|---|---|---|
| `clarity.*` | `modules/visualizer/maps/clarity.json` | this document |
| `sky.*` | `modules/visualizer/maps/sky.json` | `docs/visualizer/skybox.md` |
| `metal.*` | `modules/visualizer/maps/metals.json` | `docs/visualizer/metals.md` |
| `form.*` | `modules/visualizer/maps/forms.json` | `docs/visualizer/forms.md` |
| `motion.*` | `modules/visualizer/maps/motion.json` | `docs/visualizer/motion.md` |
| `style.*` | `modules/visualizer/maps/style.json` | render style: PS1 low-poly, hologram, afterimage |

Files of this design:

| File | Content |
|---|---|
| `modules/visualizer/maps/clarity.json` | The clarity map: parameters, rules, and every number below in `tables` |
| `modules/visualizer/schema/profile.schema.json` | JSON Schema of the profile snapshot |
| `modules/visualizer/schema/scene.schema.json` | JSON Schema of the scene state |
| `modules/visualizer/samples/sample_jyotish_only.json` | Snapshot with the real Jyotish run of `docs/index/jyotish-and-tools.md` A5 |
| `modules/visualizer/samples/sample_full.json` | Synthetic snapshot with every module, retakes, journal and cross-exam data |

Every number here is a proposal for the owner to tune. The map's `tables` hold all of them, so
tuning is an edit to one JSON file.

---

## 1. The idea in one paragraph

Each module gets a fidelity in 0-1 from four ingredients: how much of it was answered
(coverage), how often and how far apart it was taken (retakes), whether the takes, raters,
cross-checking modules and redundant exam questions agree (consistency), and how much each
observation can be trusted (confidence). The total is an importance-weighted sum over all
modules, so a missing module pulls the total down instead of being filled with a default. The
total drives one response curve, and the curve drives every clarity multiplier: how far the form
resolves out of the blob, how many forms the soul attempts, how sharp the metal sheen is, how many
stars and how precise the sky, how saturated the colour, how focused the sound. Emergence is a struggle, not a fade-in: at the
bottom the soul is a membrane blob with someone inside punching to get out; with more clarity a
figure takes shape, melts halfway, shakes the melt off and regains focus; at the top it is a
defined figure that still wavers now and then. Fidelity sets the odds and durations of that
cycle; the person's demeanour (from `motion.*`) sets the manner. Six named stages run from
**membrane** to **manifest**. A module with no data contributes nothing to any channel.

---

## 2. Fidelity metric

### 2.1 Formula

For each module *m* with any data:

```
F_m = C_m · ( 0.30 · R_m + 0.30 · K_m + 0.40 · Q_m )
```

- `C_m` coverage, 0-1 (section 2.2). Coverage multiplies, so half a questionnaire gives at most
  half the fidelity, and no data gives exactly 0.
- `R_m` retakes, 0-1 (section 2.3).
- `K_m` consistency, 0-1 (section 2.4).
- `Q_m` confidence, 0-1 (section 2.5).

Ingredient weights: `tables.ingredient_weights` = retakes 0.30, consistency 0.30, confidence
0.40. Confidence weighs most because it is the only ingredient a single take already carries in
full.

Total:

```
F_total = Σ_m W_m · F_m        (sum over all modules; absent modules have F_m = 0)
```

The two birth-chart readings, Jyotish and Babylonian, complement each other (implementation_plan.md
D7: "complement; higher fidelity"). Their joint term is `W_jyotish · chart_fidelity()` (section 2.8),
with `chart_fidelity() = 1 − (1 − F_jyotish)(1 − F_babylonian)` (`tables.shared_weight`, proposed):
a single reading counts with its own fidelity, and two readings give a higher birth-chart fidelity
than either alone. For Da'at's consistency sum the two split `W_jyotish` in proportion to their
fidelity, `W_jyotish · F_m / (F_jyotish + F_babylonian)`.

### 2.2 Coverage `C_m`

| Module | Coverage |
|---|---|
| Jyotish | inputs present / 5 (date, clock time, time zone, latitude, longitude) |
| Babylonian | items answered / 3 (date, place, time) |
| PAS | weighted subtest scores present / 10 (Vocabulary is omitted, `docs/modules/pas.md`) |
| QCAE | items answered / 31 |
| RAADS-R | items answered / 80 |
| SOI-R | items answered / 9 |
| Anima / Animus | weighted parts: inputs 0.20 (six routing fields; `partner_presentation` counts as present when it is not asked), stage spreads 0.30 (eight values), polarity self 0.15, polarity observer 0.15, type 0.20 (eight modes). Each part scores the share of its keys present. |
| Journal | `1 − exp(−words / 20000)`: 5,000 words 0.22; 20,000 words 0.63; 48,000 words 0.91 |
| Borderline | feeds whose source module is present (or held `fixed`) / 13, counting `off` feeds as absent. 0 unless at least one non-timing feed (any feed other than `jyotish.dasha`, `jyotish.sade_sati`) has a source. |

`items_answered` / `items_total` come from the observation metadata; when they are absent the
module counts as fully covered if it has values.

### 2.3 Retakes `R_m`

```
n_eff = 1 + Σ_{i=2..n} min(1, Δt_i / T_m)
R_m   = 1 − exp(−n_eff / 2)
```

`Δt_i` is the number of days between take *i* and the take before it. A retake sooner than the
module's minimum meaningful interval `T_m` counts only in part, so ten takes in one afternoon do
not buy fidelity.

| | `T_m` (days) |
|---|---|
| PAS | 180 |
| QCAE | 14 |
| RAADS-R | 30 |
| SOI-R | 30 |
| Anima / Animus | 30 |
| Journal | 30 (n_eff = 1 + min(entries − 1, span_days / 30)) |

Jyotish is a computation, so a retake is an independent source for the birth time:
`n_eff = jyotish.observation.birth_time_sources` (a birth certificate and a family record = 2).

| n_eff | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| R | 0.393 | 0.632 | 0.777 | 0.865 | 0.918 |

### 2.4 Consistency `K_m`

Four agreements, each 0-1, each computed only when its data exists, combined with a prior that
keeps one agreement from swinging the value alone:

```
K_m = ( 0.2 · 0.5 + Σ_j w_j · A_j ) / ( 0.2 + Σ_j w_j )      over the A_j that exist
```

| Agreement | Weight `w_j` | Computation |
|---|---|---|
| Retest `A_rt` | 0.5 | Latest take against the take before it, over the module's `tables.retest_keys`. Numeric key: `max(0, 1 − |Δ| / 0.25)` on values normalised to their range. Ordinal symbol (PAS ladders E+ E I I+, R+ R F F+, A+ A U U+, u+ u c c+, l+ l m h h+): 1 same, 0.5 one step, 0 further. Other values: 1 equal, 0 not. Mean over keys. Jyotish compares lagna, Moon sign, janma nakshatra and Mahadasha between birth-time sources. |
| Self-observer `A_so` | 0.3 | Anima / Animus polarity: `max(0, 1 − |self − observer| / 0.5)` on the normalised polarity scale. Needs `observation.polarity_range`. |
| Cross-module `A_x` | 0.2 | Pairs in `tables.cross_checks`. Each key is normalised; for direction −1 the second is flipped; `A = 1 − |u − v|`; weighted mean over pairs. Both modules of a pair receive it. A pair whose `consistency_group` the consistency module also compares is counted once: it is skipped when `consistency.score.<exam>` is present for every exam in its `consistency_exams` (the shared evidence then enters only through `A_div`; decisions council, `docs/audit/decisions-council/resolution.md` §4, proposed). |
| Cross-exam `A_div` | 0.3 | `exp(−S_m / 3)`, `S_m` = sum of the `magnitude`s of the `consistency.divergences` whose `items[].exam` include module *m* (PASQ exams count for PAS); a divergence with an `explanation` counts at 0.5 of its magnitude. A module is checked when its exam carries `consistency.score.<exam>` (`docs/modules/consistency.md` §5; there is no `consistency.checked_modules`); a checked module with no divergence scores 1. |

Cross-check pairs:

| a | b | Direction | Normalisation | Weight | `consistency_group` | Basis |
|---|---|---|---|---|---|---|
| `qcae.cognitive` | `raadsr.social_relatedness` | −1 | a: (x − 19) / 57; b: x / (2 · 31), so the cut point sits at 0.5 | 1.0 | `qcae_cognitive-raadsr_social_relatedness` (exams qcae, raadsr) | OBJECTIVE 2.7: low cognitive empathy is the autistic signature and cross-checks RAADS-R |
| `anima_animus.polarity.self` | `anima_animus.input.presentation` | +1 | a: polarity range, feminine high; b: (p − 1) / 6 | 0.5 | none (the registry's `anima_presentation-aacs_self` pairs presentation with the AACS, its own module) | both are the self's masculine-feminine position (TMF self form) |

With no agreement available, `K_m` = 0.5.

`consistency.divergences` is the consistency module's list (`docs/modules/consistency.md` §5):
each divergence has `items` (with `exam`), `magnitude` 0-1 and, once given, `explanation`. A
summary `{count, severity}` is still read (then `S = count · severity` for every checked
module).

### 2.5 Confidence `Q_m`

`Q_m` is the latest observation's `confidence` times a recency factor. When a module does not
supply a confidence, the resolver uses `reliability × source factor` (× test-form factor for PAS).

```
Q_m = q_latest · 2^(−age_days / H_m)
```

| Module | Default `q` | Basis | Half-life `H_m` (days) |
|---|---|---|---|
| Jyotish | `1 − 0.6 · min(1, u / 120)`, u = birth-time uncertainty in minutes (default 15) | Lagna changes sign about every 2 hours | none |
| PAS | 0.80 × form factor (Wechsler-Bellevue, WAIS, WB/G 1.0; WAIS-R 0.95; later forms 0) | Couchon on NL29 for individual profiles; `docs/modules/pas.md` on later forms | 3650 |
| QCAE | 0.80 | proposed | 1095 |
| RAADS-R | 0.88 | mean of the subscale alphas .923, .905, .903, .789 | 3650 |
| SOI-R | 0.83 | global alpha | 730 |
| Anima / Animus | 0.80 (0.964 for an AACS-only observation) | AACS alpha .964; stage read has no instrument | 730 |
| Borderline | 0.70 | composite | 730 |
| Journal | 0.70 | proposed | 730 |

Source factor: in-app 1.0, transcribed from an earlier assessment 0.95, engine 1.0.

Recency makes the soul blur slowly when an instrument is not retaken: a SOI-R taken two years
ago keeps half its confidence.

### 2.6 Journal

The subject's own writing (journal entries, blog posts) is read through `journal.words`,
`journal.entries_count` and `journal.span_days`, the producer's names (`python3 -m intake stats
--journal`, `docs/modules/intake.md` §9.7; decisions council §6). The map reads them through
`tables.journal`, so a rename is a table edit. Journal fidelity uses coverage from word volume, retakes from the span of writing,
consistency 0.5, confidence 0.70.

### 2.7 Borderline

The Borderline composite has no instrument of its own, so its fidelity is inherited:

```
F_borderline = C_borderline · mean(F_source(f) over feeds f that are on) · Q_borderline
```

### 2.8 Importance weights `W_m`

From how many channels of OBJECTIVE section 4 each module drives and how much the others read it:

| PAS | Jyotish and Babylonian (shared) | Borderline | Anima / Animus | QCAE | RAADS-R | SOI-R | Journal | AACS |
|---|---|---|---|---|---|---|---|---|
| 0.173 | 0.134 | 0.134 | 0.134 | 0.106 | 0.106 | 0.096 | 0.077 | 0.04 |

The Babylonian reading has no weight of its own: it shares the Jyotish weight with the Jyotish
reading in proportion to fidelity (section 2.1). Da'at (`F_daat`, section 3.7.2) uses the same shares.

PAS carries texture and form (nine dimensions). Jyotish carries base colour, colour shift, sky and
metal. Borderline carries rhythm and sound and synthesises the rest. Anima / Animus carries sound
and the figures. QCAE, RAADS-R and SOI-R each carry one channel. Journal is supporting evidence.

AACS weight 0.04 was set on 2026-12-12 on the owner's instruction (VISION statement 14). The AACS yields
one dimension (`aacs.continuum`) from six direct questions, a single, direct surface on the
masculine-feminine line, where the other modules drive several channels each; 0.04 is about half the
journal's weight and under a third of the Anima / Animus form's. The other eight weights are each
scaled by 0.96 so the total stays 1 and their proportions to one another are unchanged.

### 2.9 Worked numbers

Computed with the formulas above and the values in `tables`, as of 2026-12-10.

**Case 1: birth data only** (`sample_jyotish_only.json`). Birth time self-reported, u = 15 min, one source.

| | C | R | K | Q | F |
|---|---|---|---|---|---|
| Jyotish | 1.0 | 0.393 | 0.5 (no agreement data) | 0.925 | **0.638** |

`F_total = 0.134 · 0.638 = 0.085`. Emergence stage 0, **membrane** (position 0.85, close to
struggle).

**Case 2: birth data plus QCAE and RAADS-R**, one complete take each (QCAE 2026-11-20, RAADS-R
2026-11-21; values as in the latest takes of `sample_full.json`).

| | C | R | K | Q | F |
|---|---|---|---|---|---|
| Jyotish | 1.0 | 0.393 | 0.500 | 0.925 | 0.638 |
| QCAE | 1.0 | 0.393 | 0.732 (cross-check 0.964) | 0.790 | 0.654 |
| RAADS-R | 1.0 | 0.393 | 0.732 (cross-check 0.964) | 0.877 | 0.688 |

Cross-check: QCAE cognitive 56 → (56 − 19) / 57 = 0.649; RAADS-R social relatedness 24 →
24 / 62 = 0.387, flipped 0.613; A = 1 − |0.649 − 0.613| = 0.964.

`F_total = 0.134 · 0.638 + 0.106 · 0.654 + 0.106 · 0.688 = 0.228`. Stage 1, **struggle**
(position 1.85). If the Borderline composite is run on these modules (5 of 13 feeds, mean source
fidelity 0.662, confidence 0.70): `F_borderline = 0.385 · 0.662 · 0.70 = 0.178`, and
`F_total = 0.252`, stage 2, **melt**.

**Case 3: everything, with retakes** (`sample_full.json`).

| | C | R (n_eff) | K | Q | F |
|---|---|---|---|---|---|
| Jyotish | 1.0 | 0.632 (2 sources) | 0.857 | 1.000 (u = 0) | 0.847 |
| PAS | 1.0 | 0.632 (2) | 0.875 | 0.773 | 0.761 |
| QCAE | 1.0 | 0.777 (3) | 0.819 | 0.790 | 0.795 |
| RAADS-R | 1.0 | 0.777 (3) | 0.853 | 0.877 | 0.840 |
| SOI-R | 1.0 | 0.777 (3) | 0.844 | 0.817 | 0.813 |
| Anima / Animus | 1.0 | 0.632 (2) | 0.891 | 0.788 | 0.772 |
| Journal | 0.909 | 1.000 | 0.500 | 0.694 | 0.662 |
| Borderline | 1.0 | – | – | 0.692 | 0.553 (source mean 0.799) |

`F_total = 0.725`. Stage 4, **figure** (position 4.37). The QCAE / RAADS-R cross-check is counted
once (§2.4 amendment): `sample_full.json` carries `consistency.score.qcae` and `.raadsr`, so the
pair enters only through `A_div`, which lowers K for QCAE (0.843 before) and RAADS-R (0.871 before)
and the total from 0.727. Values as `python3 -m visualizer.resolver` computes them. Reaching **manifest** (0.85) takes a
further retake of the slow instruments (PAS, Anima / Animus), the Borderline composite retaken,
or more writing.

The table is `sample_full.json` without its Babylonian reading. The sample now also carries the
full Babylonian reading of the same birth (the engine's real run, confidence 0.55, F 0.488)
beside Jyotish; the two complement each other (`tables.shared_weight`), so the birth chart's
fidelity is `1 - (1 - 0.847)(1 - 0.488) = 0.922` and `F_total = 0.725 + 0.134 · (0.922 - 0.847) =
0.735`. Jyotish keeps the higher fidelity and draws the sky.

### 2.10 What can be computed from the repository today

| Ingredient | Today |
|---|---|
| Coverage | Jyotish: computable from the engine's inputs (`modules/jyotish/jyotish.py`). QCAE, RAADS-R, SOI-R, PAS: item counts and keys are defined in the module documents; computable once scoring code exists. Anima / Animus: the input part only (no stage item bank; AACS and SL-TDI items not in hand). Borderline: feed coverage is computable from the feed table. Journal: once the journal pipeline emits counts. |
| Retakes | Needs the observation store (OBJECTIVE phase 1), which does not exist. Jyotish birth-time sources need a new input field. |
| Consistency | The QCAE / RAADS-R cross-check is computable from documented ranges and cut points as soon as both have values. Retest agreement needs the store. Self-observer needs AACS items. Divergences need the cross-exam check. |
| Confidence | No module emits a confidence. The defaults above use reliability figures the documents hold (RAADS-R, SOI-R, AACS alphas) and proposed values for the rest. Jyotish needs a birth-time uncertainty field; the engine takes minutes. |

---

## 3. Clarity gating

### 3.1 Parameters

All are set by `modules/visualizer/maps/clarity.json`. `curve = smoothstep(0.05, 0.85, total)`.

| Parameter | Formula | Meaning |
|---|---|---|
| `clarity.total` | Σ W_m · clarity.m, Jyotish and Babylonian through their shared weight (2.1) | Total fidelity |
| `clarity.<module>` | F_m | One per module: jyotish, babylonian, pas, qcae, raadsr, soir, anima_animus, journal, borderline |
| `clarity.symbol` | per active symbol: evidence, stored, value, trend | Section 3.5 |
| `clarity.gate.<module>` | coverage > 0 | Whether the module contributes at all |
| `clarity.components.<module>.{coverage,retakes,consistency,confidence}` | section 2 | For the explain view |
| `clarity.curve` | smoothstep(0.05, 0.85, total) | Shared response curve |
| `clarity.emergence` | piecewise linear over the stage thresholds, 0-5 | Continuous emergence position |
| `clarity.emergence_stage` | number of thresholds ≤ total | 0-5 |
| `clarity.emergence_name` | from `tables.emergence_stages` | membrane, struggle, melt, shake_off, figure, manifest |
| `clarity.struggle.*` | section 3.6 | The fidelity-driven struggle cycle: push events, membrane, forming, hold, melt, shake-off, slump, waver |
| `clarity.manner.*` | section 3.6 | The struggle shaped by the person's demeanour (compose phase) |
| `clarity.daat` | Σ W_m · gate_m · K_m | The Da'at row of the zone matrix: the cross-exam consistency check (section 3.7.2) |
| `clarity.zone.<zone>` | Σ_rows W[row][zone] · F_row | Fidelity of each of the 16 body zones (section 3.7) |
| `clarity.zone_matrix` | static matrix + kalapurusha boost | W[row][zone] as resolved for this chart (section 3.7.4) |
| `clarity.body_plan` | section 3.7.6 | The parts of the active body plan, each with zones, prominence, definition, resolve, held, sharpness and melt order (compose phase) |
| `clarity.struggle.push_targets` | prominence × push_affinity, normalised | Which part of the body plan presses out of the membrane (compose phase) |
| `clarity.form_resolution` | 0.15 + 0.85 · curve | How fully a form resolves |
| `clarity.haze` | 1 − form_resolution | Volumetric fog density around the form |
| `clarity.geometry_lod` | max(1, round(5 · form_resolution)) | Mesh subdivision level 1-5 |
| `clarity.vertex_snap` | round(64 · 2^(4 · curve)) | PS1 vertex snapping grid, 64 (coarse wobble) to 1024 |
| `clarity.translucency` | 1 − 0.85 · curve | Hologram translucency |
| `clarity.afterimage_persistence` | 0.9 − 0.7 · curve | Afterimage trail retention per frame |
| `clarity.attempt_limit` | clamp(1 + round(6 · total), 1, 7) | Maximum attempted forms shown |
| `clarity.attempt_floor` | 0.25 − 0.2 · total | Minimum normalised weight for an attempted form |
| `clarity.hold` | 0.15 + 0.75 · curve | Share of a cycle a form holds |
| `clarity.sheen_sharpness` | 0.1 + 0.9 · smoothstep(0.1, 0.9, total) | Metal sheen sharpness |
| `clarity.metal_identity` | clarity.jyotish | Certainty of which metal shows |
| `clarity.sky_detail` | 0.8 · the fidelity of the leading birth-chart reading (`chart_lead()`: clarity.jyotish, or clarity.babylonian when it is higher) + 0.2 · curve; 0.2 · curve with neither | Skybox detail |
| `clarity.star_count` | round(300 + 9700 · sky_detail²) | Stars in the skybox |
| `clarity.sky_jitter_deg.asc` | 0.2507 · u | Ascendant uncertainty in degrees |
| `clarity.sky_jitter_deg.moon` | 0.00915 · u | Moon uncertainty in degrees |
| `clarity.saturation` | 0.2 + 0.8 · curve | Global saturation multiplier |
| `clarity.sound_focus` | curve | Drone and noise (0) to focused pitched voices (1) |
| `clarity.lowpass_hz` | 300 · 2^(5.4 · sound_focus) | Master low-pass, 300 Hz to 12.7 kHz |
| `clarity.voice_count` | 1 + floor(4 · sound_focus) | Voices 1-5 |
| `clarity.detune_cents` | 25 · (1 − sound_focus) | Random voice detune |
| `clarity.pulse_jitter_ms` | 150 · (1 − curve) | Rhythm timing jitter |
| `clarity.delta` | total − previous total | Change since the previous snapshot |

Two helpers are available to every map's expressions:

- `local(m) = 0.6 · clarity.m + 0.4 · clarity.curve`: the clarity of an element that comes from
  module *m*. A namespace uses it where it knows the source module and the global multipliers
  elsewhere.
- `local_saturation(m) = 0.2 + 0.8 · local(m)`.

### 3.2 Emergence stages

Emergence is a struggle with behaviour. The stages are bands of `clarity.total`;
`clarity.emergence` gives the position inside a band, so the style map can cross-fade looks and
the cycle values (section 3.6) change continuously rather than in steps. The render look
(hologram, afterimage, PS1 fever dream) belongs to the style map; clarity supplies its fidelity
side through `translucency`, `vertex_snap` and `afterimage_persistence`.

| Stage | Name | From total | Behaviour | Measured in the cycle (section 3.6, neutral demeanour) |
|---|---|---|---|---|
| 0 | **membrane** | 0.00 | An amorphous membrane blob. Someone human-sized inside pushes against it: a fist, an elbow, a face pressing out and stretching the skin, then sinking back. Imprints are smears. Attempts to take shape are rare and collapse at once. | 88% of the time in blob, ~31 pushes/min, 1% held |
| 1 | **struggle** | 0.10 | The blob fights: pushes come harder, imprints become readable (knuckles, the line of a jaw), the membrane tears now and then and a hand or face shows defined before the tear closes. The first brief shapes rise and slump back. | 83% blob, ~33 pushes/min, ~1 tear/min, 2% held |
| 2 | **melt** | 0.25 | A figure takes shape out of the blob, holds a second or two, then melts: it drips, sags and mostly slumps back into the blob. Some recoveries. Parts from well-measured modules hold while the rest run. | at 0.30: 73% blob, 4% held, ~3 melts/min; at 0.40: 47% blob, 19% held, ~5 melts/min |
| 3 | **shake_off** | 0.45 | The figure holds for several seconds; melts go about halfway and are usually shaken off to regain focus. Partial holds are common: a defined head and hands over a torso still dripping. | at 0.50: 16% blob, 58% held, ~4 melts/min; at 0.60: 3% blob, 88% held |
| 4 | **figure** | 0.65 | A defined figure. Melts are rare, shallow and shaken off at once; a small waver now and then. | at 0.70: 97% held, one melt every 2 min |
| 5 | **manifest** | 0.85 | A defined, stable figure that still occasionally wavers. | 100% held, one shallow melt every 9 min, a waver about every 50 s |

The shares come from simulating the cycle of section 3.6 with the formulas as given.

Fidelity side of the render look at each band's start:

| From total | form_resolution | vertex_snap | translucency | afterimage_persistence | sheen | attempts |
|---|---|---|---|---|---|---|
| 0.00 | 0.15 | 64 | 1.00 | 0.90 | 0.10 | 1 |
| 0.10 | 0.16 | 66 | 0.99 | 0.89 | 0.10 | 2 |
| 0.25 | 0.28 | 99 | 0.87 | 0.79 | 0.18 | 3 |
| 0.45 | 0.58 | 256 | 0.57 | 0.55 | 0.47 | 4 |
| 0.65 | 0.87 | 664 | 0.28 | 0.31 | 0.79 | 5 |
| 0.85 | 1.00 | 1024 | 0.15 | 0.20 | 0.99 | 6 |

### 3.3 Channel by channel

**Form.** `form_resolution` sets how far each attempted form condenses out of the blob: below
0.3 the form is a point cloud or density field shaped like the form, from 0.3 to 0.6 a faceted
low-poly shell (`geometry_lod` 1-3), above 0.6 a continuous surface. A form from module *m*
resolves at `0.15 + 0.85 · local(m)` instead of the global value, so a well-measured module
shows sharper than a thin one inside the same soul.

**Attempted forms.** `form.*` lists weighted attempted forms. The scene shows the top
`attempt_limit` forms whose normalised weight is at least `attempt_floor`. Low fidelity shows one
or two dim attempts; high fidelity shows up to seven, each held for `hold` of the cycle.

**Metal sheen.** `sheen_sharpness` sets the specular lobe: roughness = 1 − 0.9 · sheen_sharpness
(0.91 soft glow at 0.1, 0.17 mirror edge at 0.92). `metal_identity` sets how certainly one metal
shows: below 0.4 the sheen is a neutral pewter tinted toward the metal by `metal_identity`; above
it, the metal's own colour.

**Sky.** `sky_detail` and `star_count` set the density and precision of the Jyotish skybox.
`sky_jitter_deg` is real astronomical uncertainty from the birth time: with u = 15 min the
ascendant is uncertain by 3.8° and the Moon by 0.14°, so the sky draws the ascendant as a
3.8°-wide smear and the Moon as a sharp disc. With a documented birth time both are 0.

**Colour.** Global saturation follows `saturation`; a colour from module *m* uses
`local_saturation(m)`. The Jyotish palette in the Jyotish-only case sits at 0.51 while the
global value is 0.21: the sky and metal carry colour while the soul is near grey.

**Sound.** `sound_focus` moves the sound from a filtered drone (low-pass near 300 Hz, one voice,
25 cents of detune) to pitched, harmonic voices (low-pass near 12.7 kHz, up to five voices,
detune near 0).

**Rhythm and motion.** `pulse_jitter_ms` blurs the rhythm at low fidelity; `hold` and
`afterimage_persistence` set how long forms stay and how long they smear when they go.
`delta` lets motion play emergence: a rise in total between snapshots plays as condensation, a
fall as dissolving.

### 3.4 Per-module gating

A module with no data contributes nothing. The gate is applied once, in the Yesod gather
(`modules/descent`, `yesod_gather()`): when `clarity.gate.<module>` is false, the vessel puts no
key in the gather and is listed under `closed`, so no map can read it. Map rules may keep their
`clarity.gate.*` conditions; they read surround keys and are harmless. When the gate is closed,
the parameters that module would set keep the map's `default`, and each map's defaults are the
null contribution (weight 0, no shape, no voice), not a typical value.

**The soul with Jyotish only** (`sample_jyotish_only.json`, total 0.085, stage membrane):

- **Sky:** present and fairly precise. `sky_detail` 0.51, 2,841 stars, the Kumbha Moon in
  Shatabhisha drawn sharp, the Meena ascendant smeared over 3.8°.
- **Metal:** the Saturn Mahadasha's lead and the Mars Antardasha's iron are identifiable
  (`metal_identity` 0.64), but the sheen is a broad soft glow (`sheen_sharpness` 0.10).
- **Form:** a membrane blob (`struggle.membrane` 1.0). About 36 pushes a minute at mean force
  0.35; the imprints are smears (`imprint_sharpness` 0.21), the membrane is stiff and wobbly
  (damping 0.25) and tears only at force 0.95. About once a minute it starts to take shape,
  holds half a second and collapses; 85% of those collapses slump straight back into the blob.
  Jyotish touches every body zone through the matrix floor and lifts its own: the right side of
  the head (Chokhmah) reaches zone fidelity 0.44, the feet 0.12 (Meena ascendant), the legs 0.08
  (Sun in Dhanu, Moon in Kumbha), the crown 0.08, and every other zone 0.03-0.07. In a hold the
  head is the most defined core part (held 0.17), the arms and belly the least (0.01); the
  planetary glyphs Jyotish called up (Saturn, lead, Moon, senex) hold best of all (0.22-0.31)
  because their own evidence is strong. At most two
  attempted forms, and they can come only from symbols called up by Jyotish keys: `nigredo`,
  `metal_lead`, `planet_saturn`, `senex`, `albedo` (Sade Sati setting phase), `luna`, `sol` and
  the others in the sample's `symbol.active`. Nothing from PAS, RAADS-R or the figures.
- **Colour:** the Saturn and Kumbha palette at saturation 0.51 on the sky and metal; the soul
  itself near grey (0.21).
- **Motion and rhythm:** only Jyotish timing: the Saturn–Mars–Saturn periods and the
  pratyantardasha window 2026-12-04 to 2027-02-06. No SOI-R or Borderline rhythm; pulses jitter
  by 149 ms.
- **Sound:** one filtered drone near 308 Hz.

### 3.5 Symbols

Each active symbol (`symbol.active`) gets:

- `evidence = clarity.<module that called it up> × status factor` (sourced 1.0, proposed 0.85);
- `stored` = its own `values.clarity` word as a number, from `tables.symbol_clarity_words`
  (very low 0.3, low 0.45, medium 0.65, high 0.85, very high 1.0, and the lexicon's other words;
  whole-word match, first listed phrase wins; no word = 0.65);
- `value = evidence × stored`, the clarity the symbol's contribution renders at;
- `trend` = +1 for words such as "increasing", "rising", "sharpening", −1 for "fading",
  "dissolving", 0 otherwise. Motion may animate it.

A symbol called up by several bindings takes its highest evidence.

### 3.6 The struggle cycle

Clarity owns the fidelity-driven cycle and its stages. The motion map owns emotion and
demeanour; the style map owns the render look. The split: **fidelity sets the odds** (whether a
shape holds, how often it melts, whether a melt is shaken off) and **demeanour sets the manner**
(how hard and how often the person pushes, how regular the pushes are, whether a melt is shaken
off with a jolt or a slow gathering).

`c` = `clarity.curve`.

**States.** One state machine runs for the soul (and one per attempted form when the form map
shows several):

```
blob ──emerge──▶ forming ──▶ hold ──(end of hold)──┬─ p = 1 − melt_prob ──▶ waver ──▶ hold
  ▲                                                └─ p = melt_prob ──▶ melt ──┬─ p = recover_prob ──▶ shake ──▶ hold
  └──────────────────────── slump ◀──────────────── p = 1 − recover_prob ──────┘
```

- **blob:** push events (below). Each second, leaves to `forming` with probability
  `manner.emerge_rate`.
- **forming:** `struggle.form_s` seconds from blob to figure.
- **hold:** duration drawn from an exponential with mean `struggle.hold_mean_s`. During a hold
  each part of the body plan is defined with probability `held` from `clarity.body_plan` (drawn
  once per hold); undefined parts keep melting (a partial hold, section 3.7.6).
- **melt:** over `struggle.melt_s` seconds the figure drips and sags down to `melt_depth` of its
  height (0.5 = halfway, 1 = back to the base).
- **shake:** over `manner.shake_s` seconds the melt is thrown off with a motion of
  `manner.shake_amplitude` (fraction of figure height); the figure regains focus and a new hold
  begins.
- **slump:** over `struggle.slump_s` seconds the melted figure sinks back into the blob.
- **waver:** in a hold, small displacements at `struggle.waver_rate` per second of size
  `struggle.waver_amplitude`; at the end of a hold that does not melt, a waver and a new hold.

**Cycle formulas.**

| Parameter | Formula | c = 0 | c = 0.5 | c = 1 |
|---|---|---|---|---|
| `struggle.membrane` | 1 − smoothstep(0.10, 0.35, total) | 1 | – | 0 |
| `struggle.emerge_rate` (/s) | 0.02 + 0.6 · c² | 0.02 | 0.17 | 0.62 |
| `struggle.form_s` | 2.5 − 1.5 · c | 2.5 | 1.75 | 1.0 |
| `struggle.hold_mean_s` | 0.5 + 11.5 · c³ | 0.5 | 1.9 | 12 |
| `struggle.melt_prob` | 0.02 + 0.95 · (1 − c)^1.2 | 0.97 | 0.43 | 0.02 |
| `struggle.melt_depth` | 0.5 + 0.5 · (1 − c) | 1.0 | 0.75 | 0.5 |
| `struggle.melt_s` | 1.2 + 1.0 · c | 1.2 | 1.7 | 2.2 |
| `struggle.recover_prob` | 0.15 + 0.85 · c² | 0.15 | 0.36 | 1.0 |
| `struggle.shake_s` | 1.2 − 0.9 · c | 1.2 | 0.75 | 0.3 |
| `struggle.slump_s` | 1 + (1 − c) | 2.0 | 1.5 | 1.0 |
| `struggle.waver_rate` (/s) | 0.02 + 0.5 · (1 − c) | 0.52 | 0.27 | 0.02 |
| `struggle.waver_amplitude` | 0.01 + 0.08 · (1 − c) | 0.09 | 0.05 | 0.01 |

Low fidelity: frequent melts, short holds, full-depth collapses that rarely recover. High
fidelity: rare melts, halfway at most, slow sags that are almost always shaken off quickly, and
long holds.

**Push events (blob state).**

| Parameter | Formula | Meaning |
|---|---|---|
| `struggle.push_rate` | 0.6 + 0.6 · c per second | The struggle intensifies as emergence nears |
| `struggle.push_force_mean`, `push_force_sd` | 0.35 + 0.4 · c; 0.25 | Force 0-1, normal, clamped |
| `struggle.push_rise_s`, `push_hold_s`, `push_sink_s` | 0.25; 0.5 × (0.5 + force); 0.6 + 0.6 · (1 − c) | Envelope: out, held, sinking back |
| `struggle.push_stretch` | 0.35 | Outward displacement at force 1, fraction of blob radius; displacement = force × push_stretch / membrane_stiffness, capped at 0.5 |
| `struggle.push_targets` | prominence × push_affinity over the body plan, normalised (section 3.7.7) | Which part presses out: a hand, a face, a horn, a wing edge, a claw |
| `struggle.push_form_prob` | c | Chance the push carries the silhouette of the top attempted form (`form.attempts`) instead of a body part |
| `struggle.imprint_sharpness` | 0.2 + 0.8 · c | How readable the pressed shape is |
| `struggle.membrane_stiffness` | 1 − 0.6 · c | The membrane thins as clarity rises |
| `struggle.rebound_damping` | 0.25 + 0.3 · c | Rebound after a push: underdamped spring, overshoot and wobble at low fidelity |
| `struggle.tear_threshold` | 0.95 − 0.5 · c | Force above which the membrane tears |
| `struggle.tear_glimpse_s`, `tear_heal_s` | 0.4; 1.5 | Through a tear the part shows defined for 0.4 s; the tear closes over 1.5 s |

**Location choice.** Each push picks a part from `push_targets` (or, with `push_form_prob`, the
top attempted form's silhouette). Its direction on the membrane is the previous push's direction
with probability `manner.location_persistence` (jittered by 20°), otherwise the part's own
direction: the share-weighted mean of its zones' `dir` vectors (`tables.body.zone_defs`),
jittered by 35°; a part on the envelope picks a direction uniformly over the sphere.
Intervals between pushes are drawn with mean `1 / manner.push_rate` and coefficient of variation
`manner.interval_jitter`.

**Membrane response.** Every push stretches the membrane. The surface around the contact point
follows a damped spring with damping ratio `rebound_damping`. A push above `tear_threshold` tears
the membrane along a slit of length proportional to (force − threshold); the part shows defined
for `tear_glimpse_s` and the slit heals over `tear_heal_s`.

**Partial holds.** Which parts hold, and which keep dripping, comes from the body plan of
section 3.7: each part has its own `held` probability from the fidelity of the body zones it
sits on and of the module that called up its symbol.

**Manner: how this person struggles.** Rules marked `"phase": "compose"` in the clarity map run
after the motion map and read four demeanour values the motion map provides, each 0-1 with 0.5
neutral (a missing value counts as 0.5):

| Demeanour input | Pole 0 | Pole 1 |
|---|---|---|
| `motion.demeanour.force` | hesitant | forceful |
| `motion.demeanour.urgency` | patient | impatient |
| `motion.demeanour.regularity` | frantic | methodical |
| `motion.demeanour.recovery` | slow gathering | jolt |

| Parameter | Formula |
|---|---|
| `manner.push_rate` | struggle.push_rate × (0.5 + urgency) |
| `manner.push_force_mean` | clamp(struggle.push_force_mean × (0.6 + 0.8 · force), 0, 1) |
| `manner.interval_jitter` | 0.8 − 0.7 · regularity |
| `manner.location_persistence` | 0.3 + 0.6 · regularity |
| `manner.emerge_rate` | struggle.emerge_rate × (0.6 + 0.8 · urgency) |
| `manner.shake_s` | struggle.shake_s × (1.6 − 1.2 · recovery) |
| `manner.shake_amplitude` | 0.05 + 0.25 · recovery |

Two people with the same fidelity as case 2 (total 0.228):

| | Impatient, forceful, frantic, jolts (0.9, 0.9, 0.2, 0.9) | Patient, hesitant, methodical, gathers (0.2, 0.2, 0.85, 0.1) |
|---|---|---|
| pushes per second | 0.96 | 0.48 |
| mean force | 0.54 | 0.31 |
| interval jitter | 0.66 (ragged) | 0.21 (even) |
| same spot again | 0.42 | 0.81 |
| shake-off | 0.56 s, amplitude 0.28 | 1.59 s, amplitude 0.08 |

Both melt and recover at the same odds: their fidelity is the same.

### 3.7 Body plan and body zones

The figure in the membrane is not a fixed human outline. Its body plan is built from the active
symbols' forms and their features (`docs/visualizer/forms.md`, `maps/forms.json`): a crescent
crown, wings, horns, a second head, a tail, a serpent coil, a glyph inscribed on the chest. Each
part sits on one or more **body zones**. Each zone corresponds esoterically to one station of the
Tree of Life on the body of Adam Kadmon, and through it to the module that occupies that station
in `docs/audit/tree-of-life.md`. Every module reaches every zone through a floor, so no module
ever stops mattering anywhere on the body; its own zones it carries strongly. As ruled
(`docs/audit/council/resolution.md` §5.1): the floor (0.04) and the `*` shares are the
surrounding light; they carry each vessel's fidelity, not its values. The owner shares are the
yosher figure. Every value reaches the body through the Yesod gather.

All of it is in `tables.body` of `maps/clarity.json`.

#### 3.7.1 Correspondence schemes

| Scheme | Source (lexicon `access`) | Status | Used for |
|---|---|---|---|
| Sefirot on the body (Adam Kadmon) | Tikkunei Zohar 17a, second introduction, *Patach Eliyahu* (full text; confirmed "mocha chokhmah", "Binah libba", "Malkhut peh"): Chesed right arm, Gevurah left arm, Tiferet the body, Netzach and Hod the two thighs, Yesod the sign of the covenant, Malkhut the mouth, Chokhmah the brain, Binah the heart; Cordovero, *Pardes Rimonim*. Kircher's figure is replaced (the Lurianic tree, owner decision 1) | sourced | The primary scheme: owners of every zone |
| Module stations | `docs/audit/tree-of-life.md`: Keter the subject's inputs, Chokhmah Jyotish, Binah PAS, Chesed QCAE, Gevurah RAADS-R, Tiferet Borderline (and the relay), Netzach SOI-R, Hod the Babylonian reading, chat and journal intake (and the text analysis), Yesod Anima / Animus (and the gather), Malkhut the rendered soul, Da'at the consistency check; the Universal Profile is the vessels, not Malkhut | sourced (project) | Maps each sefirah to a module row. The `journal` row is Hod (journal and chat intake); it is named `hod` if the owner accepts `docs/audit/architecture-council/resolution.md` §6 item 6 |
| Kalapurusha (Jyotish) | Brihat Parashara Hora Shastra ch. 4, the limbs of Kalapurusha (recall): Mesha head, Vrishabha face, Mithuna arms and shoulders, Karka heart, Simha belly, Kanya waist, Tula lower belly, Vrischika genitals, Dhanu thighs, Makara knees, Kumbha calves, Meena feet | sourced | Raises the Jyotish row in the zones its chart occupies (3.7.4) |
| Zodiacal melothesia | Manilius, *Astronomica* IV (recall) | sourced | Noted alternative, not used (3.7.3) |
| Planetary organs | Ptolemy, *Tetrabiblos* III.12 (recall): Saturn right ear, spleen, bladder, bones; Jupiter lungs, arteries, seed; Mars left ear, kidneys, veins, genitals; Sun eyes, brain, heart, right side; Venus liver, flesh; Mercury tongue, speech, bile, buttocks; Moon stomach, belly, womb, left side | sourced | Where a planetary or metal glyph is inscribed on the body (3.7.5) |

#### 3.7.2 The zones

Rows are the eight modules plus `daat`, the cross-exam consistency check (`consistency.*`):
`F_daat = Σ_m W_m · gate_m · K_m`, the importance-weighted consistency ingredient of the modules
present (case 1 0.067, case 2 0.231, case 3 0.785). `*` is a uniform share over all nine rows.
`dir` is the zone's direction from the body's centre, used to place pushes.

| Zone | Sefirah | Owners | Status | Basis |
|---|---|---|---|---|
| `crown` | Keter | `*` 1.0 | sourced | Keter the crown; its occupant is the subject's inputs to every module, so every row owns it equally |
| `head_right` | Chokhmah | jyotish 1.0 | sourced | Chokhmah the right brain of Adam Kadmon |
| `head_left` | Binah | pas 1.0 | sourced | Binah the left brain |
| `face` | Malkhut (mouth), with Hod | `*` 0.6, journal 0.4 | proposed | *Patach Eliyahu*: Malkhut the mouth, which receives every station through Yesod; speech is Hod's articulation (audit 3.1); Malkhut's aspect toward Netzach and Hod in the union (*Pardes Rimonim* 8:23, confirmed). Fidelity weights delivered through the gather |
| `throat` | Da'at | daat 1.0 | proposed | Da'at drawn at the throat or nape in later diagrams (recall) |
| `chest` | Tiferet, with Binah | borderline 0.7, pas 0.3 | sourced | *Patach Eliyahu*: Tiferet the body; "Binah is the heart" |
| `back` | Tiferet between Chesed and Gevurah | borderline 0.5, qcae 0.25, raadsr 0.25 | proposed | The back of the Tiferet torso; the shoulder blades join the two arms |
| `right_arm` | Chesed | qcae 1.0 | sourced | *Patach Eliyahu*: Chesed the right arm |
| `left_arm` | Gevurah | raadsr 1.0 | sourced | *Patach Eliyahu*: Gevurah the left arm |
| `belly` | Tiferet into Yesod | borderline 0.5, anima_animus 0.5 | proposed | Between the torso and Yesod on the middle pillar |
| `loins` | Yesod | anima_animus 1.0 | sourced | *Patach Eliyahu*: Yesod the sign of the covenant |
| `right_leg` | Netzach | soir 1.0 | sourced | *Patach Eliyahu*: Netzach the right thigh |
| `left_leg` | Hod | journal 1.0 | sourced | *Patach Eliyahu*: Hod the left thigh; the Babylonian reading stands in (row_stand_in) |
| `tail` | Yesod into Malkhut | anima_animus 0.6, `*` 0.4 | proposed | The base of the spine, where Yesod passes into Malkhut by the channel Tav (path 10); for tails, coils and roots |
| `feet` | Malkhut | `*` 0.6, soir 0.2, journal 0.2 | proposed | Malkhut the feet on the earth in Adam Kadmon diagrams; Malkhut's aspect toward Netzach and Hod in the union (*Pardes Rimonim* 8:23, confirmed; the Ari tree has no Netzach-Malkhut or Hod-Malkhut path). Fidelity weights delivered through the gather |
| `envelope` | Binah (the palace) and Malkhut | pas 0.4, `*` 0.6 | proposed | The space and walls around the body: vessel, halo, orbit, flames; Binah is the palace that gives form (audit 1.1) |

`tables.body.row_stand_in`: the Babylonian reading stands in for the `jyotish` row and the `journal`
row; each row takes the higher fidelity (tree-council-4, TC4-10 as corrected).

Malkhut, the rendered soul, is the whole figure; it shows in the zones as the uniform shares in
`crown`, `face`, `tail`, `feet` and `envelope`.

#### 3.7.3 Conflicts and the choices made

- **Binah: left brain or heart.** Adam Kadmon diagrams put Binah in the left brain;
  *Patach Eliyahu* says "Binah is the heart". Both are used: PAS owns `head_left` and takes 0.3
  of `chest` beside Tiferet's 0.7.
- **Malkhut: mouth or feet.** *Patach Eliyahu* has the mouth; the standing figure has the feet.
  Both are used, each as a uniform share: Malkhut receives every station through Yesod and faces
  all six (*Pardes Rimonim* 8:23).
- **Da'at's place.** Da'at has no limb in *Patach Eliyahu*; the throat is taken from later
  diagrams (proposed).
- **Kalapurusha against Manilius.** Manilius gives Taurus the neck, Leo the flanks and back,
  Virgo the belly and Libra the loins; BPHS gives Vrishabha the face, Simha the belly, Kanya the
  waist and Tula the lower belly. BPHS is used because the module is Jyotish and its signs are
  sidereal.
- **The two systems on one body.** The sefirot assign zones to modules; Jyotish then gains extra
  weight in the zones its own chart occupies. The sefirot are the frame; the kalapurusha adds to
  the Chokhmah row only.

#### 3.7.4 The zone matrix

`W[row][zone] = floor + (1 − floor · 9) · share(row, zone)`, floor 0.04, where `share` is the
row's owner share in that zone plus 1/9 of any `*` share. Each column sums to 1, so a zone's
fidelity is a weighted mean of the nine row fidelities:

`clarity.zone.<z> = Σ_row W[row][z] · F_row`.

Static matrix (`tables.body.matrix_static`):

| Row | crown | head_right | head_left | face | throat | chest | back | right_arm | left_arm | belly | loins | right_leg | left_leg | tail | feet | envelope |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| jyotish | 0.111 | 0.680 | 0.040 | 0.083 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.083 |
| pas | 0.111 | 0.040 | 0.680 | 0.083 | 0.040 | 0.232 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.339 |
| qcae | 0.111 | 0.040 | 0.040 | 0.083 | 0.040 | 0.040 | 0.200 | 0.680 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.083 |
| raadsr | 0.111 | 0.040 | 0.040 | 0.083 | 0.040 | 0.040 | 0.200 | 0.040 | 0.680 | 0.040 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.083 |
| soir | 0.111 | 0.040 | 0.040 | 0.083 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.680 | 0.040 | 0.068 | 0.211 | 0.083 |
| anima_animus | 0.111 | 0.040 | 0.040 | 0.083 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.360 | 0.680 | 0.040 | 0.040 | 0.452 | 0.083 | 0.083 |
| journal | 0.111 | 0.040 | 0.040 | 0.339 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.680 | 0.068 | 0.211 | 0.083 |
| borderline | 0.111 | 0.040 | 0.040 | 0.083 | 0.040 | 0.488 | 0.360 | 0.040 | 0.040 | 0.360 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.083 |
| daat | 0.111 | 0.040 | 0.040 | 0.083 | 0.680 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.068 | 0.083 | 0.083 |

Every module carries at least 0.04 of every zone; a module's own zone carries 0.68.

**Kalapurusha boost.** For each chart point the sign gives zone shares
(`tables.body.kalapurusha.signs`, e.g. Dhanu: right_leg 0.5, left_leg 0.5). Point weights: Asc 2,
Moon 2, Sun, Mars, Mercury, Jupiter, Venus, Saturn 1 each, Rahu and Ketu 0.5. The positions are
the gathered `jyotish.positions.*` (Chokhmah's route, Chet, Resh, Tav). Without
`jyotish.positions.*` the resolver falls back to `jyotish.lagna` for Asc and
`jyotish.moon_sign` for the Moon. Occupancy
`o(z)` is the weighted sum; the Jyotish row gains `0.12 · o(z) / max o`, then each column is
divided by its sum. For the sample chart (Asc Meena, Moon Kumbha, Sun Dhanu, Ketu Karka …) the
resolved Jyotish row is:

| crown | head_right | head_left | face | throat | chest | back | right_arm | left_arm | belly | loins | right_leg | left_leg | tail | feet | envelope |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.111 | 0.680 | 0.040 | 0.083 | 0.040 | 0.068 | 0.040 | 0.040 | 0.040 | 0.040 | 0.040 | 0.119 | 0.119 | 0.068 | 0.181 | 0.083 |

The resolved matrix is published as `clarity.zone_matrix`.

**Per-zone fidelity in the three cases.**

| Zone | 1 Jyotish only | 2 + QCAE, RAADS-R | 3 everything |
|---|---|---|---|
| crown | 0.078 | 0.246 | 0.760 |
| head_right | 0.437 | 0.497 | 0.816 |
| head_left | 0.028 | 0.088 | 0.761 |
| face | 0.058 | 0.183 | 0.735 |
| throat | 0.071 | 0.236 | 0.776 |
| chest | 0.046 | 0.104 | 0.673 |
| back | 0.028 | 0.303 | 0.715 |
| right_arm | 0.028 | 0.507 | 0.787 |
| left_arm | 0.028 | 0.529 | 0.815 |
| belly | 0.028 | 0.088 | 0.698 |
| loins | 0.028 | 0.088 | 0.768 |
| right_leg | 0.079 | 0.134 | 0.798 |
| left_leg | 0.079 | 0.134 | 0.709 |
| tail | 0.048 | 0.151 | 0.765 |
| feet | 0.120 | 0.232 | 0.764 |
| envelope | 0.058 | 0.183 | 0.760 |
| `F_daat` | 0.067 | 0.231 | 0.785 |

Case 1: every zone gets something from Jyotish (at least 0.028); its own Chokhmah zone and the
zones its chart occupies (feet, legs, crown) get more. Case 2: QCAE and RAADS-R light the arms
(0.51, 0.53) and the back they share (0.30). Case 3: every zone above 0.67; the chest is lowest
because Borderline (0.55) owns most of it.

#### 3.7.5 Part vocabulary

61 parts in `tables.body.parts`. Each has its zones with shares, a `push_affinity` and, for
parts that come from a form, a `detect` rule against `maps/forms.json`. 100 of the 252 forms
contribute at least one part.

| Group | Parts (zones) |
|---|---|
| **Core (12)**, always present | head (head_right, head_left), face, neck (throat), torso (chest, back), right_arm, left_arm, hands (both arms), belly, loins, right_leg, left_leg, feet |
| **Attributes (20)**, from a form's `attributes` | crown, half_crown (crown); crescent_crown, wreath (crown, head_right, head_left); veil (face, head, back); half_veil (face, head_left); halo (crown, envelope); wings (back, both arms); second_head (head_left, throat, crown); plinth (feet); lamp (right_arm, envelope); cowl (crown, back, head); mask (face); ribbon_cross (chest, back); collar (throat); cape (back, throat); eye (face, chest); blade (right_arm, back); double (back, envelope); thorns (envelope, back, chest) |
| **Glyph placements (5)**, from a form's `glyph` | glyph_inscribed (on the planet's Ptolemaic organ zones, below), glyph_orbit (envelope), glyph_plinth (feet), glyph_floor (feet), glyph_crown (crown) |
| **Constructions (20)**, matched in a form's `construction` text | horns (crown, head), tail (tail), serpent_coil (belly, loins, tail), mane (throat, back, crown), beak (face), feathers (back, arms), rays (crown, envelope), flames (crown, envelope), petals (envelope, chest), roots (feet, tail), branches (crown, arms), spikes (back, envelope), extra_limbs (arms, back), extra_eyes (face, chest, envelope), maw (face, chest), claws (arms), heart_core (chest), seed_core (belly), wings_built (back, arms), ring_band (envelope, belly) |
| **Form roles (4)** | vessel_wall (envelope), pas_shell (envelope, chest, back, head_left, belly), shadow_double (back, envelope), companion (envelope) |

Most used in the current forms map: glyph_inscribed 27 forms, glyph_orbit 13, vessel_wall 10,
flames 8, crown 6, wings 6, extra_limbs 6. Horns, rays, claws and thorns are in the vocabulary
for forms that add them.

**Glyph organ zones** (`tables.body.planet_organs`, Ptolemy):

| Glyph | Zones |
|---|---|
| saturn (and lead) | head_right 0.3 (right ear), belly 0.4 (spleen, bladder), back 0.3 (bones) |
| jupiter (tin) | chest 0.6 (lungs), loins 0.4 (seed) |
| mars (iron) | head_left 0.3 (left ear), back 0.3 (kidneys), loins 0.4 |
| sol (gold) | chest 0.5 (heart), head_right 0.3 (brain, eyes), right_arm 0.2 (right side) |
| venus (copper) | belly 0.5 (liver), face 0.3, chest 0.2 |
| mercury (quicksilver) | face 0.4 (tongue), throat 0.3 (speech), tail 0.3 |
| luna (silver) | belly 0.6 (stomach, womb), face 0.2, left_arm 0.2 (left side) |

#### 3.7.6 How a part resolves

The body plan is assembled in the compose phase from the form map's attempted forms: the 12
core parts at prominence 1, plus every part detected on each attempted base form at that form's
normalised weight, plus the attributes of other active figures scoring at least 0.3 of the
primary form (their prominence = score / primary score, capped at 1). A form that has both
`wings` and a winged construction contributes `wings` once.

For each part:

| Quantity | Formula |
|---|---|
| zone part | `Σ_z share_z · clarity.zone.<z>` over the part's zones |
| definition `d` | `(1 − β) · zone part + β · evidence(symbol)`, β = 0.4; core parts β = 0 |
| `resolve` | `0.15 + 0.85 · smoothstep(0, 0.8, d)`: how far the part condenses (point cloud → shell → surface, as in 3.3) |
| `held` | `min(1, d / 0.75)^1.5`: probability the part is defined in a hold |
| `sharpness` | `d · (0.5 + 0.5 · stored)`, with the symbol's stored clarity word (core parts 0.65) |
| `melt_order` | rank by `held`, lowest first: the first parts to drip in a melt and the last to come back in a shake-off |

`evidence(symbol)` is the evidence of section 3.5: the fidelity of the module that called the
symbol up × its status factor. So a part answers both to the modules that own its place on the
body and to the module that called its symbol.

**Example: Saturn's glyph, Jyotish only.** Zones head_right 0.3, belly 0.4, back 0.3: zone part
0.3 · 0.437 + 0.4 · 0.028 + 0.3 · 0.028 = 0.151. Evidence = F_jyotish 0.638 (sourced binding).
`d = 0.6 · 0.151 + 0.4 · 0.638 = 0.346`, held 0.31, resolve 0.49: the glyph surfaces on the
membrane more often than any limb.

**Example: wings from the rebis, everything measured.** Zones back 0.8, right_arm 0.1, left_arm
0.1: zone part 0.8 · 0.715 + 0.1 · 0.787 + 0.1 · 0.815 = 0.732. Evidence = F_anima_animus
0.772 × 0.85 (proposed) = 0.656. `d = 0.6 · 0.732 + 0.4 · 0.656 = 0.70`, held 0.90.

**Body plans of the three cases** (part@form, held):

- **Case 1:** core parts from 0.01 (arms, hands, belly, loins) through feet 0.06 to head 0.17;
  inscribed glyphs of planet_saturn and metal_lead 0.31, senex 0.26, luna 0.22. Attempted forms:
  planet_saturn 0.35, metal_lead 0.24, luna 0.21, senex 0.20.
- **Case 2:** arms and hands 0.56-0.59, head 0.24, neck 0.18, feet 0.17, torso and face 0.12,
  legs 0.08, belly and loins 0.04; the glyphs 0.35-0.42. A figure whose arms hold while the lower
  body drips.
- **Case 3:** 22 parts. Torso 0.88 and belly 0.90 melt first; heart_core@animus_figure,
  veil@cw_sleeping_venus, plinth and crescent_crown@white_queen 0.93-0.95; head, arms, hands,
  legs, lamp@animus_figure, crown, veil and halo@anima_figure and the Saturn and lead glyphs 1.0.
  Attempted forms: animus_figure 0.36, anima_figure 0.25, planet_saturn 0.19, metal_lead 0.19.

#### 3.7.7 Push targets

`clarity.struggle.push_targets[k] = prominence_k · push_affinity_k / Σ`, over the body plan's
parts (key `part` for core parts, `part@form` otherwise). Affinities run from 1.0 (hands) and
0.9 (horns, claws, blade, extra limbs) through 0.5 (face, arms) to 0.1 (neck, loins, plinth) and
0 (floor glyph, companion). Case 1 and 2: hands 0.21, face and each arm 0.10, head 0.08, each leg
0.07, torso 0.06. Case 3: hands 0.18, face and arms 0.09, crescent_crown@white_queen 0.07,
head 0.07, then the figures' crown, heart_core and lamp at about 0.02 each. A person whose forms
carry horns, claws or wings pushes them against the membrane.

---

## 4. Profile contract

Schema: `modules/visualizer/schema/profile.schema.json` (JSON Schema 2020-12).

### 4.1 Shape

```json
{
  "schema_version": "1",
  "snapshot_id": "...", "previous_snapshot_id": "...", "subject_id": "...",
  "as_of": "YYYY-MM-DD", "synthetic": true,
  "modules": {
    "<module>": {
      "observation": { "observed_at": "...", "confidence": 0.8, "retake_count": 2, "...": "..." },
      "values":      { "<full profile key>": "<value>" },
      "key_meta":    { "<full profile key>": { "observed_at": "...", "confidence": 0.95, "retake_count": 0 } },
      "history":     [ { "observation": { }, "values": { } } ],
      "extra":       { }
    },
    "subject": { },
    "journal": { },
    "intake": { },
    "consistency": { }
  }
}
```

- Modules: `jyotish`, `pas`, `qcae`, `raadsr`, `soir`, `anima_animus`, `borderline`, `symbol`,
  plus the open objects `subject` (Keter's inputs), `journal`, `intake` (owned by the Hod
  analyser, `docs/audit/architecture-council/resolution.md` §5.4) and `consistency`. Every module
  and every value is optional. This is the format of the Universal Profile store's
  `snapshot(subject, as_of)`; outputs read it only through the Yesod gather (section 6).
- `values` keys are the full dotted profile keys, as the Jyotish engine writes them under its
  `profile` key (`modules/jyotish/jyotish.py`).
- `observation` is the latest take; it requires `observed_at`, `confidence`, `retake_count` and
  takes `instrument`, `instrument_version`, `rater` (self, observer, computed), `source`,
  `items_answered`, `items_total`, plus module fields: Jyotish `birth_time_uncertainty_min`,
  `birth_time_sources`, `as_of`, `ayanamsa`; PAS `test_form`, `chart`; SOI-R `aggregation`
  (sum, average), `form` (9-point, 5-point); Anima / Animus `polarity_range`,
  `polarity_feminine_high`, `type_range`; Borderline `value_range`.
- `key_meta` holds metadata for a key observed apart from the module's main observation (the
  observer's polarity rating).
- `history` holds earlier takes, oldest first, with their values. Retakes and retest agreement
  read it.
- `extra` carries module output that is not a profile key (the engine's `current` block and Sade
  Sati cycles). The Jyotish `extra` is part of Chokhmah's vessel: the gather reads it as
  `jyotish.extra.*` (`jyotish.extra.current.pratyantardasha_window`, `jyotish.extra.mahadashas`
  …). Other modules' `extra` does not descend.
- The observation's scale fields (`aggregation`, `form`, `polarity_range`,
  `polarity_feminine_high`, `type_range`, `value_range`, `test_form`, `chart`,
  `birth_time_uncertainty_min`, `birth_time_sources`, `ayanamsa`, `as_of`; for Hod `model`,
  `codebook_version`, `coverage`) travel with the values as the gather's `measure`.
- `journal`, `intake` and `consistency` are open objects owned by their pipelines. The clarity
  map reads `journal.words`, `journal.entries_count`, `journal.span_days`,
  `consistency.divergences` and `consistency.score.<exam>`; the samples keep the same
  `observation` / `values` layout for them.

### 4.2 Keys and ranges in the schema

| Module | Keys (exact names from the module documents) | Ranges in the schema |
|---|---|---|
| Jyotish | `jyotish.lagna`, `.moon_sign` (12 signs), `.janma_nakshatra` (27), `.positions.<point>` (11 points, each `{lon, sign_pos, nakshatra, pada, retro}`), `.mahadasha`, `.antardasha`, `.pratyantardasha` (9 lords), `.sade_sati_phase`, `.dhaiya` | All enumerated from `jyotish.py` |
| PAS | `pas.{ei,rf,au}.primitive` (E+ E I I+ / R+ R F F+ / A+ A U U+), `.compensation`, `.modification` (u+ u c c+), `pas.digit_symbol`, `pas.normal_level`, `pas.formula` | Symbols enumerated |
| QCAE | `qcae.perspective_taking` 10-40, `.online_simulation` 9-36, `.cognitive` 19-76, `.emotion_contagion`, `.peripheral_responsivity`, `.proximal_responsivity` 4-16, `.affective` 12-48, `.total` 31-124, `.split` −1 to 1 | As documented |
| RAADS-R | `raadsr.social_relatedness` 0-117, `.circumscribed_interests` 0-42, `.language` 0-21, `.sensory_motor` 0-60, `.total` 0-240 | As documented |
| SOI-R | `soir.behavior`, `.attitude`, `.desire`, `.global` | none |
| Anima / Animus | `anima_animus.input.*` (six fields, enumerated; presentation 1-7 or unknown), `.figure.step.1-6`, `.figure.operative`, `.figure.basis`, `.figure.divergent`, `.figure.divergent_steps`, `.anima.stage.1-4`, `.anima.face`, `.animus.stage.1-4`, `.animus.face`, `.polarity.self`, `.observer`, `.gap`, `.type.<IS ES IN EN IT ET IF EF>`, `.type.dominant`, `.auxiliary`, `.inferior` | Enumerations only; numbers without range |
| Borderline | `borderline.coordinate`, `.dsm.1-9`, `.dsm.count` 0-9, `.ampd.*`, `.icd11.*`, `.cptsd.*`, `.bollas.*`, `.features.1-24`, `.states.*`, `.feeds.<feed ID>.state` (on, fixed, off), `.feeds.<feed ID>.value` | count only |
| Symbol | `symbol.active[]` = `{id, via: {dimension, condition, key}, status}` | status enumerated |

### 4.3 Names and ranges the documents leave open

Names proposed here and the decisions council's rulings on them (`docs/audit/decisions-council/resolution.md`
§6; every ruling is proposed until the owner ratifies it):

| Key | Name | Why |
|---|---|---|
| PAS formula string | `pas.formula`, `'<NL>(<nine symbols>)'` plus marks (ratified by the council) | `docs/modules/pas.md` names "the full PAS formula string" but no key |
| `borderline.ampd.*` | `identity`, `self_direction`, `empathy`, `intimacy`, `negative_affectivity`, `antagonism`, `disinhibition` (ratified) | Section III axes, no sub-key names |
| `borderline.icd11.*` | `severity`, `pattern.1` … `pattern.9`, `pattern.count`, `pattern.score` (ruled; `pattern.score` replaces `borderline_pattern`) | a leaf and a parent cannot share the name `pattern` in the scene nest |
| `borderline.cptsd.*` | the ITQ names: `ptsd`, `affect_dysregulation`, `negative_self_concept`, `disturbed_relationships`, `impairment` (ruled) | the International Trauma Questionnaire's own names |
| `borderline.bollas.*` | snake case of the nine construct names without a leading "The": `turbulence_as_primary_object`, `borderline_objects`, `widening_gyre`, `merger_through_affliction`, `fullness_and_emptiness`, `screen_objects_and_the_contractual_false_self`, `vertiginous_self`, `catastrophe_affinity`, `retreat_and_return`, plus `total` (ratified) | lexicon conditions use the construct names; the slug rule makes them match |
| `borderline.features.*` | `1` … `24`, numbered as in the module's feature table (ratified) | lexicon conditions start with the number ("4 Intense moods: high") |
| `borderline.states.*` | `anxiety`, `narcissistic`, `ptsd`, `cptsd`, `depressive`, `dissociative`, `autistic_overlap` (ratified) | examples in the document, no names |
| `journal.*` | the producer's names: `words`, `entries_count`, `span_days` and the rest of `docs/modules/intake.md` §9.7 (ruled) | the intake CLI emits them |
| `intake.*` | as `docs/audit/architecture-council/resolution.md` §5.4 | the Hod analyser |
| `consistency.*` | the module's names (`docs/modules/consistency.md` §5): `divergences` (with `magnitude`, `items[].exam`), `count`, `unexplained`, `severity`, `score.total`, `score.<exam>` …; no `checked_modules` (ruled) | the cross-exam check emits them |

Ranges left out of the schema (the resolver normalises them from observation metadata or from
`tables.key_ranges`):

| Key | Open point | How the resolver normalises |
|---|---|---|
| `soir.*` | ruled: average, 9-point by default (facet = mean of its three items, global = mean of nine; 5-point accepted and recorded) | `observation.aggregation` and `form`: average 1-9 or 1-5; sum facets 3-27 or 3-15, global 9-81 or 9-45 |
| `anima_animus.polarity.self`, `.observer` | ruled: TMF 1-7, feminine high (1 very masculine … 7 very feminine; normalised (mean − 1) / 6); neutral band raw 3.5-4.5 | `observation.polarity_range`, `polarity_feminine_high` |
| `anima_animus.polarity.gap` | as above | ± the polarity span |
| `anima_animus.type.*` | SL-TDI score range | `observation.type_range` |
| `anima_animus.anima.stage.*`, `.animus.stage.*` | spread scale | read as shares; normalised by the spread's sum |
| `borderline.coordinate`, `.dsm.1-9`, every vector and weight | ruled: coordinate = Σ w_k·s_k / Σ w_k over the components present, 0-1, higher = more borderline (weights in `docs/audit/decisions-council/rulings.json`) | `observation.value_range` [0, 1], else 0-1 |
| `pas.normal_level` | ruled: unrounded NL29 to one decimal; deviations read against `round_half_up` of it | number, not normalised |
| `pas.digit_symbol` | ruled: l+ l m h h+ (the charts); prose u/c not stored | string; ladder l+ l m h h+ for retest agreement |
| `qcae.split` | ruled: `(cog − 19)/57 − (aff − 12)/36`, positive = cognitive higher | −1 to 1 |

---

## 5. Scene contract

Schema: `modules/visualizer/schema/scene.schema.json`.

```json
{
  "schema_version": "1",
  "snapshot_id": "...", "previous_snapshot_id": "...", "as_of": "YYYY-MM-DD",
  "resolved_at": "...", "maps": { "clarity.json": "<hash>", "...": "..." },
  "sky": { }, "metal": { }, "form": { }, "motion": { }, "style": { },
  "clarity": { "total": 0.725, "curve": 0.934, "emergence": 4.37, "emergence_stage": 4, "emergence_name": "figure", "gate": { }, "...": "..." },
  "explain": { "<ns>.<param>": { "map": "...", "rule": 3, "status": "proposed", "basis": "...", "inputs": [ { "key": "...", "route": [17, 9, 10], "letters": ["Lamed", "Resh", "Tav"], "station": "chesed" } ], "value": 0 } },
  "symbols": [ { "id": "...", "via": { }, "status": "...", "values": { } } ],
  "unresolved": [ { "where": "...", "expression": "...", "reason": "..." } ]
}
```

- A parameter `<ns>.<a>.<b>` lives at `scene.<ns>.<a>.<b>`: the namespace prefix is dropped
  and the rest split on dots into nested objects.
- `sky`, `metal`, `form`, `motion`, `style` are open objects; each carries a `$comment`
  naming its map.
- `clarity` is fully specified, generated from the clarity map's parameter list.
- `explain` backs the "explain this colour/sound" view of OBJECTIVE section 4. Each entry of
  `explain[...].inputs` carries the key's `route` (channel numbers ending in 10, Tav), its
  `letters` and its `station`, from the gather (`Gather.route(key)`): Malkhut naming each
  station. Scene parameters read as inputs carry no route.
- `symbols` is `symbol.active` with each symbol's stored `values`.
- `unresolved` lists binding conditions and expressions the resolver could not evaluate, and the
  gather's refusals (a key whose namespace has no station, or a Malkhut namespace offered as a
  source).

### 5.1 The Tree of Life (`scene.tree`)

The scene carries the tree the renderer draws around the soul.

- `frame`: the coordinate frame, in words. x is to the viewer's right, y is up, z is towards the
  viewer. Malkhut is at y = 0 and Keter at y = 1.
- `spheres`: one `{id, position: [x, y, z], state}` for each station shown. The id is the station's
  id in `modules/structure/tree.json`. The state is `dark`, `kindled`, `revealed`, `whole` or
  `deepened`.
- Da'at is listed only once two different instruments have been compared.
- `paths`: the 22 paths, each `{joins: [id, id]}`.
- `figure`: `null`, or `{name, familiar, form, opens}`. `name` is the operative figure (`anima`,
  `animus` or `both`). `familiar` says the familiar is present. `form` says the soul's own form is
  that figure. Both open the station named in `opens`, Yesod.

The positions and the state thresholds are in `modules/structure/spheres.json`. The owner can change
them there. `GET /api/me/tree` gives the same states (`docs/modules/server.md`).

---

## 6. Resolver pipeline

### 6.1 Steps

The descent (`docs/audit/architecture-council/resolution.md` §2; `modules/descent`):
load (snapshot at as-of) → letters → **Da'at** (clarity main phase) → **Tiferet relay** →
**Yesod gather** → sky → metal → form → motion → familiar → clarity compose → style.

1. **Load the snapshot** at `as_of` from the Universal Profile store (`snapshot(subject, as_of)`,
   profile.schema.json format). The gather keeps only observations with `observed_at` on or
   before `as_of` (the timeline scrubber resolves the same profile at earlier dates) and refuses
   a snapshot dated after it.
2. **Letters: evaluate symbol bindings.** For every lexicon entry and binding whose dimension's
   module is present, evaluate the condition (section 6.4) against the snapshot. Matches become
   `symbol.active` with `via` and `status`. A computed list replaces a stored one. Each binding
   travels with the route of the station of its key (`via.key`).
3. **Da'at: the clarity main phase** (the masach) reads vessel metadata and sets
   `clarity.gate.*`, the fidelities and the other main-phase `clarity.*` keys.
4. **Tiferet relay** (`tiferet_relay()`): forwards `subject.*`, `consistency.*` and Da'at's
   `clarity.*` (Bet), `jyotish.*` and `jyotish.extra.*` (Chet), `pas.*` (Yod), `qcae.*` (Lamed),
   `raadsr.*` (Nun) and `borderline.*`, intact, never merged.
5. **Yesod gather** (`yesod_gather()`): as-of; gates applied once; adds `soir.*` (Tzadi),
   `intake.*` and `journal.*` (Qof), `anima_animus.*` and `symbol.active`; stamps each key's
   route (ending in Tav, 10); carries the scale fields as `measure`; refuses unknown and Malkhut
   namespaces. `descend()` runs steps 1-5 and is what every output calls.
6. **Apply the maps in fixed order:**
   **sky → metal → form → motion → familiar → clarity (compose phase) → style.**
7. **Assemble the scene,** record `explain` for every parameter set (with each input's route),
   and validate against `scene.schema.json`.

### 6.2 Why this order

- **Clarity first.** Its main phase is Da'at's: it reads only profile values, observation
  metadata and `symbol.active`, never another namespace, and every other namespace reads its
  gates and multipliers. Reading vessel metadata is the masach's reading, not a Malkhut read; its
  results reach the scene through the relay and the gather. Running it first means every map
  sees the final clarity values and the gates before it reads a module.
- **Sky** next: it reads Jyotish and clarity only, and its colours are the environment the metal
  reflects.
- **Metal** reads Jyotish, clarity and sky (the reflected environment).
- **Form** reads every module, the symbols, clarity and metal (which metal edges the forms).
- **Motion** reads the attempted-form list from form, plus clarity, to move between forms, and
  sets `motion.demeanour.*`.
- **Clarity, compose phase.** The clarity rules marked `"phase": "compose"` run now and may read
  motion: they shape the fidelity-driven struggle by the person's demeanour (`clarity.manner.*`),
  and build the body plan and push targets from the form map's attempted forms
  (`clarity.body_plan`, `clarity.struggle.push_targets`). The zone fidelities
  (`clarity.zone.*`, `clarity.daat`, `clarity.zone_matrix`) read only the profile and are set in
  the main pass. Fidelity values are never changed in this phase, so nothing upstream is
  invalidated.
- **Style** last: it shades the finished scene (low-poly, hologram, afterimage) from the
  emergence stage and every other section.

A map may read its own namespace and any namespace earlier in the order; a reference to a later
namespace is a load error. `previous.<ns>.<param>` reads the previous snapshot's scene.

A profile key is readable only as a gathered key. Any other access to `profile.modules[m]` is the
provenance view (`Provenance.of(namespace)`: `ruling.provenance_fields` of
`modules/structure/tree.json` plus station and route; it raises on anything else), and a key
with no route is listed in `scene.unresolved`.

### 6.3 Map semantics and expression grammar

**Parameters.** Before a map's rules run, each of its parameters is set to its `default`.

**Rules** run in listed order. For each rule:

- `when` is an expression. Missing, `true` or `"always"` means always. A `when` that evaluates
  to null (it reads a missing key) is false.
- `set` is an object `{ "<ns>.<param>": value }`, keys in the map's own namespace. A JSON number,
  boolean, array or object is used as is. A string is an expression if it parses as one and
  contains an operator, a function call or a dotted name; otherwise it is a literal string
  (`"lead"`, `"Saturn"`). In an expression, string literals are in single quotes.
- If a `set` expression evaluates to null, that parameter is left as it was. Later rules
  overwrite earlier ones.
- A wildcard parameter (`<module>`, `<n>`) in a `parameters` entry is expanded over the listed
  values.
- A rule with `"phase": "compose"` is skipped in the map's main pass and run in the compose pass
  after motion. Only the clarity map uses it.

**Grammar.**

```
expr    := or
or      := and ( "or" and )*
and     := not ( "and" not )*
not     := "not" not | cmp
cmp     := sum ( ( "==" | "!=" | "<" | "<=" | ">" | ">=" | "in" ) sum )?
sum     := prod ( ( "+" | "-" ) prod )*
prod    := unary ( ( "*" | "/" ) unary )*
unary   := "-" unary | postfix
postfix := atom ( "." name | "[" expr "]" )*
atom    := number | 'string' | true | false | null | list | dotted_name | call | "(" expr ")"
list    := "[" ( expr ( "," expr )* )? "]"
call    := name "(" ( expr ( "," expr )* )? ")"
```

- A dotted name is a gathered profile key (`jyotish.mahadasha`), a scene parameter (`clarity.total`,
  `sky.moon_colour`), `previous.<parameter>`, or a table path `tables.<name>....` of the map
  being run.
- Arithmetic on null gives null. Comparisons with null are false. `==` on strings is exact.
- Numbers are floats; integer parameters are rounded half up on assignment.

**Builtins.**

| Function | Returns |
|---|---|
| `abs, min, max, round, floor, ceil, sqrt, exp, log, pow(x, y)` | as usual |
| `clamp(x, lo, hi)`, `lerp(a, b, t)`, `smoothstep(e0, e1, x)` | as usual |
| `interp(x, xs, ys)` | piecewise-linear interpolation |
| `bucket(x, thresholds)` | number of thresholds ≤ x |
| `present(key)` | true if the key has a non-null value |
| `coalesce(a, b, …)` | the first non-null argument |
| `value(key)` | the value (same as the bare name) |
| `norm(key)` | value normalised to 0-1 by its range (section 4.3) |
| `band(key)` | 'low' (≤ 0.33), 'mid', 'high' (≥ 0.67) of `norm(key)` |
| `table('name', k)` | entry `k` of the map's table `name` |
| `count(list)`, `sum(list)`, `mean(list)` | over a list |
| `active('symbol_id')` | true if the symbol is in `symbol.active` |
| `symbol_values('symbol_id')` | the symbol's stored `values` |
| `coverage('m')`, `retakes('m')`, `consistency('m')`, `confidence('m')`, `fidelity('m')` | section 2 |
| `birth_time_uncertainty()` | the gather's `measure.jyotish.birth_time_uncertainty_min`, default 15 |
| `symbol_clarity()` | the `clarity.symbol` object (section 3.5) |
| `local('m')`, `local_saturation('m')` | section 3.1 |
| `daat()` | F_daat (section 3.7.2) |
| `chart_fidelity()` | the birth-chart term of section 2.1: 1 − (1 − F_jyotish)(1 − F_babylonian) |
| `chart_lead()` | the birth-chart reading with the higher fidelity, `'jyotish'` on a tie, `null` with neither |
| `zone_matrix()` | the static matrix with the kalapurusha boost, columns renormalised (3.7.4) |
| `zone_fidelity('z')` | Σ_row W[row][z] · F_row (3.7.4) |
| `body_plan()` | the part list of 3.7.6, from `form.attempts`, `symbol.active`, `tables.body` and `maps/forms.json`; compose phase only |
| `push_targets()` | the normalised push weights of 3.7.7; compose phase only |

### 6.4 Binding conditions

The lexicon writes binding conditions in words (`docs/modules/symbols.md` section 4). The
resolver reads them with this grammar, tried in order; all 153 bindings in the current lexicon
fall under it.

| Condition | Matches when |
|---|---|
| `any`, `the graha's position` | the key has a value |
| no condition, on `anima_animus.<fig>.stage.k` | stage k is the largest share of that spread |
| no condition, other keys | `band(key) == 'high'` |
| `true`, `false` | boolean equal |
| a stage name (`Eve`, `Helen`, `Mary`, `Sophia`, `Man of physical power` …) | that stage is the largest share of its spread |
| `high`, `low` on a stage key | the stage's share ≥ 0.4 / ≤ 0.165 |
| `high`, `low` on another key | `band(key)` |
| `large`, `small` on `polarity.gap` | \|gap\| / polarity span ≥ 0.3 / ≤ 0.1 (on another key: distance from mid-range) |
| `<Label>: high` / `low` on a wildcard dimension `x.*` | key `x.<n>` when the label starts with a number, else `x.<slug>` (lower case, leading "The " dropped, non-alphanumerics to `_`), then its band |
| `spread moving between observations` | L1 distance between the latest and previous spread ≥ 0.2 |
| `spread moving toward higher stages across observations` | the spread's mean stage rose by ≥ 0.25 |
| `both stage spreads flat or low, figure not yet differentiated` | the largest share of each spread ≤ 0.4 |
| `<figure>, with both stage spreads …` on `figure.operative` | operative equals the figure and stages 3 + 4 hold ≥ 0.5 of both spreads |
| `<n> (…)` | value equals n |
| `a, b or c` | value equals one of the listed options |

A condition that fits none of these is listed in `scene.unresolved` and does not activate its
symbol.

### 6.5 Pseudocode

```
resolve(store, subject, as_of, lexicon, maps, previous_scene=None):
    snapshot = store.snapshot(subject, as_of)            # profile.schema.json

    active, unresolved = [], []
    for entry in lexicon:
        for b in entry.bindings:
            if module_of(b.dimension) not in profile.modules: continue
            hit, key = eval_condition(b.dimension, b.condition, profile)
            if hit is None: unresolved.append((entry.id, b))
            elif hit: active.append({id: entry.id, via: {dimension, condition, key}, status: b.status})
    # active = bind(snapshot): the letters

    daat = clarity_main(snapshot)                        # Da'at: clarity.* (gates, fidelities)
    g = descend(snapshot, tree, lexicon, as_of)          # relay + gather (modules/descent)
    unresolved += g.unresolved
    scene = {sky: {}, metal: {}, form: {}, motion: {}, style: {}, clarity: daat, explain: {}}
    passes = [("sky", "main"), ("metal", "main"), ("form", "main"), ("motion", "main"),
              ("familiar", "main"), ("clarity", "compose"), ("style", "main")]
    for ns, phase in passes:
        m = maps[ns]
        if phase == "main":
            for p in expand_wildcards(m.parameters): put(scene, p.name, p.default)
        for i, rule in enumerate(m.rules):
            if rule.get("phase", "main") != phase: continue
            env = Env(g, scene, previous_scene, m.tables, readable=namespaces_up_to(ns))
            if not truthy(eval(rule.when or "true", env)): continue
            for name, rhs in rule.set.items():
                v = eval(rhs, env) if is_expression(rhs) else rhs
                if v is None: continue
                put(scene, name, coerce(v, param_type(m, name)))
                scene.explain[name] = {map: ns, rule: i, status: rule.status, basis: rule.basis,
                                       inputs: [{key: k, route: g.route(k)} for k in
                                                names_read(rhs) + names_read(rule.when)], value: v}

    scene.symbols = [a + {values: lexicon[a.id].values} for a in active]
    scene.unresolved = unresolved
    validate(scene, "scene.schema.json")
    return scene
```

The fidelity functions (section 2) used by `coverage()` … `fidelity()` are the clarity main
phase (Da'at) and read only `snapshot.modules[m].observation`, `values`, `key_meta`,
`history`, and `snapshot.modules.consistency` / `journal`. Every map after it reads the gather
`g`; vessel identity only through `g.provenance()`.

---

## 7. Samples

**`sample_jyotish_only.json`.** The Jyotish values are the real run printed in
`docs/index/jyotish-and-tools.md` A5 (birth 1990-01-01 12:00 America/Los_Angeles, 47.6 N,
122.3 W, as of 2026-12-10): lagna Meena, Moon sign Kumbha, janma nakshatra Shatabhisha, running
Saturn–Mars–Saturn, Sade Sati setting (2nd), no Dhaiya, and the four positions printed there
(Sun, Moon, Asc, KetuMean). Observation metadata (birth-time uncertainty 15 min, one source) is
added for the visualizer. `symbol.active` holds the 17 bindings (13 symbols) the resolver's
condition grammar activates against the lexicon.

**`sample_full.json`** (`"synthetic": true`). Same Jyotish run with a documented birth time and
two agreeing sources. Beside it, the full Babylonian reading of the same birth (the Babylonian
engine's real run with the built driver: date, time and place, confidence 0.55). PAS is PASF worked Case 1 (WAIS, NL 15, `15(EccFucAcc)`) with an earlier
take one year before that read `15(EccFuuAcc)`. QCAE, RAADS-R and SOI-R (average, 9-point) have
three takes each in 2026. Anima / Animus: a heterosexual man presenting at 3, operative figure
anima decided at step 2, both stage spreads, self and observer polarity on a 0-60 scale, eight
type scores, one earlier take. Borderline: every key family with values on 0-1 and all 13 feeds
on. Journal: 48,000 words in 120 entries over 900 days. Consistency: two divergences, one
explained. 37 bindings (23 symbols) are active.

Both samples validate against `profile.schema.json` with Python `jsonschema` 4.26 (Draft
2020-12, format checking on). A scene resolved from each sample with the clarity formulas (struggle and
manner included, neutral and two contrasting demeanours) and empty `sky` / `metal` / `form` /
`motion` / `style` sections validates against `scene.schema.json`.

---

## 8. The garden

The scene has a `garden` part when the server knows the days you signed in. It reads those days
and nothing else. The map is `modules/visualizer/maps/garden.json`. The code is
`modules/visualizer/resolver/garden.py`. A scene made without sign-in days has no garden, so the
sample scenes are as before.

- Each day adds one plant. There are five everyday kinds.
- Every third day also adds a rosebush. Every fifth and every seventh day add their own plant.
- Six small creatures arrive over the year, one of each kind: days 5, 7, 30, 91, 180 and 365.
- The place comes from your account and the day's number. A plant keeps it while the map's numbers and
  kinds are unchanged. Changing them re-places plants in gardens already grown.
- Every place is on the ground the camera's opening shot shows, right and left of the soul. The first
  days take the clearest places.
- Each kind has its own cap: 84 everyday plants and 12 of each special kind, 120 in all. Past its
  cap, a new day of that kind goes into an older plant of it, oldest first, and that plant grows.
  Rosebushes start merging at day 39 and everyday plants at day 85. A plant stops growing at 1.24 times
  its first size.
- `GET /api/me/scene?as_of=` still carries today's garden.

What the renderer receives:

| Field | Meaning |
|---|---|
| `days` | how many days the garden shows |
| `plants` | `id`, `kind`, `position`, `size`, `merged`, `day`, `date`, `last_day` |
| `creatures` | `kind`, `position`, `day`, `date` |
| `newest` | the plant of the latest day: `id`, `day`, `date`, `grew` |

`position` is `[x, z]` on the ground, with the plinth at the centre, as the opening shot sees it: `x`
to the right, `-z` away from the camera. The renderer turns the garden to face that shot. `day` is the day the plant
first appeared and `last_day` the latest day that added to it. `merged` counts the days in it.
`grew` is true when the latest day went into an older plant.
