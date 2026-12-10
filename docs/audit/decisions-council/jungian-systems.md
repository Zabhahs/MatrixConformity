# Decisions council: Jungian / systems-design position

Councilor: Jungian and systems designer, who knows the visualizer maps, the symbol lexicon and
the insights engine. Remit: what each decision does to the anima/animus reads, to the
soul-image and to the insights, and which key names the rest of the system already reads.
Written independently of the other two positions.

Access marks: **repo** (read in this repository, with line numbers), **recall** (from knowledge
of the published work, not re-read here). Confidence: **high**, **medium**, **low**.

## 1. Overlap leftovers

### A. Split-response merges: keep both

The insights engine has a rule whose whole content is the gap between these two instruments:
good QCAE cognitive empathy with RAADS-R Social Relatedness over its cut, read as camouflaging
(repo, `modules/insights/rules/cross.json:82`). The clarity pair reads the same two scores
(repo, `docs/visualizer/clarity-and-scene.md:142`). One shared answer per item pulls the two
toward each other and mutes that reading. **Keep both; close.** Confidence: high.

### B. Psychometric-only merges: keep both

No design gain; the follow-up prompt already handles a within-instrument disagreement
(repo, `docs/modules/consistency.md` §4). **Keep both; close.** Confidence: medium.

### C. Contested keeps

A flagged divergence is not only a penalty on fidelity (`A_div`, repo,
`docs/visualizer/clarity-and-scene.md:136`); it also asks the subject for a few words, and an
explained divergence counts at half severity. A prompt that asks someone to reconcile two
answers they see as obviously compatible spends trust; a prompt that touches a real tension is
material for the write-up.

| Group | Vote | Reason | Confidence |
|---|---|---|---|
| `qcae3-raadsr3` | keep | The tension (I sense when I intrude, yet I am often told I was rude) is exactly the kind of self-image against mirror that the write-up can use | medium |
| `raadsr62-4` | drop | Both answers are commonly true together; the prompt would read as the app not listening | high |
| `pasq52-raadsr69` | keep | Withdrawal when tired against a standing wish for solitude touches Bollas's retreat and return (repo, `docs/modules/borderline.md:48`), and an explanation is cheap | low |
| `pasq62-raadsr21` | keep | Group speech against group conversation: a prompt here could surface whether the fear is of performance or of the room | low |
| `pasq33-qcae29` | drop | Choosing "logical" is a self-image, not a denial of being confided in; the prompt would misread a thinking type with good relationships as inconsistent | high |

### D. `paibor10-pasq47`: drop stands. Confidence: high.

### E. Relation corrections: ratify. Confidence: high.

### F. PASQ 57: school years. Confidence: high.

## 2. TMF, AACS, routing, polarity

- **TMF 7-point:** accept. Every map reads polarity on 0-1 (repo,
  `docs/visualizer/clarity-and-scene.md:851-852`: `observation.polarity_range`,
  `polarity_feminine_high`), so the point count changes nothing downstream as long as the
  observation records range [1, 7] and feminine-high true. Confidence: high.
- **Neutral band:** 3.5-4.5 raw. It should match the presentation input's "4 = neither"
  (repo, `docs/modules/anima-animus.md:34`), because the clarity cross-check compares polarity
  self with presentation (repo, `docs/visualizer/clarity-and-scene.md:143`). Confidence: medium.
- **Agency/communion:** not as the polarity coordinates. The whole lexicon of the figures is
  built on the masculine-feminine syzygy (anima, animus, syzygy, coniunctio, rebis; repo,
  `docs/modules/anima-animus.md:190-193`). Bakan's pair (Bakan 1966, *The Duality of Human
  Existence*, recall; via McKenzie 2016, repo `docs/research/anima-animus-routing.md:967-970`)
  would need its own symbols and a second axis in every map that reads polarity. Confidence:
  high.
- **C1 and C2:** settled by the owner on 2026-12-10 (repo,
  `docs/research/anima-animus-routing.md:800-809`): the ordered fallback makes C1
  attitude-anchored (step 2, own presentation, before step 4, identity) and C2 eros-first where
  a partner-presentation preference exists (step 1). This is Jung's compensation applied to the
  conscious attitude (CW 6, definition of "soul", recall) with Walker's Double given precedence
  when the subject states a preference. Both spreads are scored for everyone, so no reading is
  lost (repo, `docs/modules/anima-animus.md:54-56`). Ratify. Confidence: high.
- **Conscious position: self-rated.** The case for the observer is the persona: the face shown
  to others (repo, `docs/research/anima-animus-routing.md:971-974`). But the figure compensates
  the *ego's* attitude (CW 6, recall), and the ego's attitude is what the subject reports. The
  observer's read is the persona as seen; the self-observer gap is the projection signal, and
  the maps already read the gap (`polarity.gap` in `modules/visualizer/maps/forms.json`,
  `motion.json`, `familiar.json`, `style.json`; repo). Polarity no longer routes in any case
  (repo, `docs/modules/anima-animus.md:129-131`). Confidence: medium.

## 3. Formulas and the self-harm response

### SOI-R: average, 9-point

The SOI-R facets drive rhythm (repo, `docs/OBJECTIVE.md:270`; `modules/visualizer/maps/motion.json:138-140`).
Averages keep facets and global on one range, so one normalisation serves all four keys.
Confidence: high.

### Borderline coordinate

`borderline.coordinate` drives rhythm and form (repo, `modules/visualizer/maps/motion.json:77`,
`forms.json:32`). For the image it must be continuous, 0-1, without steps, and stable when a
component is missing (renormalised weights do this). On weights I would give Bollas more than
a draft scale usually earns: the essay is named as the conceptual frame (repo,
`docs/OBJECTIVE.md:105-109`), and its nine constructs carry the motion map's borderline
bindings (repo, `modules/visualizer/maps/motion.json:69-72`, `:1934`, `:1954`). My weights: DSM
0.25, PAI-BOR features 0.15, AMPD 0.15, ICD-11 0.10, Bollas 0.25, feeds 0.10. Confidence: low.

### Fidelity formula: ratify

The emergence stages are tuned against this formula's worked numbers (repo,
`docs/visualizer/clarity-and-scene.md:204-249`: birth data alone sits at stage 0, two exams at
stage 1-2, everything with retakes at stage 4). Any change of weights moves the stage a given
profile reaches, so keep the form and the weights in `tables`. Confidence: medium.

### Self-harm items

A support card after a positive answer, as a parameter, default on. Two design constraints:
the soul-image must not react to these two answers at the moment they are given (no scene
change mid-exam that could read as a judgement), and the card names no score. Confidence:
medium.

## 4. Key names

The decisive fact for the Bollas keys is the resolver's slug rule. The lexicon writes binding
conditions as construct names ("Turbulence as primary object: high", repo,
`modules/symbols/lexicon/alchemy.json:153`; "Screen objects and the contractual false self:
high", :2269; "Fullness and emptiness: high", :3085). The resolver maps such a label to
`borderline.bollas.<slug>` mechanically (repo, `docs/visualizer/clarity-and-scene.md:1013`).
The long slugs (`turbulence_as_primary_object`, `fullness_and_emptiness`,
`screen_objects_and_the_contractual_false_self`) come out of that rule; the short ones would
need an alias table in the resolver.

Who uses which today (repo, grep of `borderline.bollas.`):

| Long slugs | Short slugs |
|---|---|
| `modules/insights/rules/borderline.json`, `docs/modules/insights.md`, `modules/visualizer/samples/sample_full.json`, `ui/prototype/js/data.js`, `docs/visualizer/clarity-and-scene.md:839` | `modules/instruments/borderline_pas.json`, `docs/instruments/borderline-and-pas.md:143-145`, `modules/visualizer/maps/motion.json`, `docs/visualizer/motion.md` |

| Key | Vote | Reason | Confidence |
|---|---|---|---|
| `borderline.bollas.*` | long slugs | The slug rule; the module document's construct names are the source of truth (repo, `docs/modules/borderline.md:38-48`) | high |
| `borderline.cptsd.*` | ITQ names | `motion.json` already reads `borderline.cptsd.affect_dysregulation` | medium |
| `borderline.icd11.*` | `pattern.score` for the summary | A key cannot be both a leaf and a parent: the scene nests dotted keys (repo, `docs/visualizer/clarity-and-scene.md:879-880`), so `pattern` with `pattern.1` would collide | high |
| `borderline.states.*`, `.ampd.*`, `.features.*` | ratify | `forms.json` and `motion.json` already read these names | high |
| `pas.formula`, `pas.normal_level`, `pas.digit_symbol` | ratify; l+ l m h h+ | The clarity retest ladder is l+ l m h h+ (repo, `docs/visualizer/clarity-and-scene.md:133`) | high |
| `qcae.split` | cognitive minus affective | The clarity table already reads it so (repo, :858) | high |
| `journal.*` | `journal.words`, `journal.entries_count`, `journal.span_days` | The clarity map reads the journal through `tables.journal` precisely so a rename is a table edit (repo, :176-182) | high |
| `consistency.*` | the module's keys; clarity derives the checked modules from `consistency.score.<exam>` | No second source of the same fact | medium |

## 5. OBJECTIVE.md against module documents

- **Anima axes.** OBJECTIVE's three axes (polarity, carrier, integration; repo,
  `docs/OBJECTIVE.md:200-208`) and the module's three reads (stage, polarity, type; repo,
  `docs/modules/anima-animus.md:79-85`) are the same structure under two names: carrier is the
  type read's inferior mode (Beebe's model, repo :153-156), and integration is the AIIA frame
  that the module uses to organise the stage read (repo :167-170), not a separate score. Adopt
  the module's names; OBJECTIVE should also say TMF where it says AACS. Confidence: high.
- **RAADS-R "structure":** Circumscribed Interests; the forms map already does this (repo,
  `docs/visualizer/forms.md:1153`). Confidence: high.
- **Bollas 7 vs 9:** nine; the motion map binds the two extra constructs (repo,
  `modules/visualizer/maps/motion.json:1934`, `:1954`). Confidence: high.
- **QCAE split:** the module's normalised gap. Confidence: high.
