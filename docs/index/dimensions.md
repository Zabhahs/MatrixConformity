# Index: System Design and Measurement Modules

Technical index of what the documents specify for the system objective and the six measurement
modules (PAS, Borderline Status, QCAE, RAADS-R, SOI-R, Anima / Animus). Chat Intake and Jyotish
appear only where they connect to other modules; their internals are indexed separately.

Every statement below is taken from the documents cited. References are `file:line`, relative to
the repository root. "Specified" means described in a document; "implemented" means code exists
in `modules/` or `tools/`.

**Implementation status at the time of indexing.** The tracked code is `modules/intake/`
(chat intake), `modules/jyotish/` (Jyotish engine, which writes a `profile` key,
`modules/jyotish/jyotish.py:100`) and `tools/pasf_kb.py` (builds a text knowledgebase from a
local mirror of pasf.org, `tools/pasf_kb.py:1-5`, including the PASQ question set,
`tools/pasf_kb.py:101-103`). There is no code for PAS scoring, Borderline Status, QCAE, RAADS-R,
SOI-R, Anima / Animus, the Universal Profile store, the visualizer or the write-up engine. The
`knowledgebase/` output directory is not present in the repository.

---

## 1. System objective and final output

### 1.1 Objective

- README: "multiple effective measurements of personal dimensionality that displays a visual
  shape, rhythm, and write-up based on the inputs" (`README.md:2`).
- Original prompt: perform the operations, "write to a universal profile while ensuring these are
  stored on different dimensions, then represent the evolving fidelity of the image in various
  visualizer outputs that give a texture to the soul, a color or shifting colors, a rhythm of the
  shifting colors and sounds" (`docs/PROMPT.md:26`).
- Mission: each instrument result is written to a single Universal Profile "where every
  instrument keeps its own dimension (axis) and is never merged into one flat score"; the profile
  is rendered as a soul-image (texture, color, shifting color, rhythm, sound) that "gains
  fidelity" as instruments are completed and retaken (`docs/OBJECTIVE.md:5-10`).
- Each module is "an independent engine with its own input form, scoring logic, versioned output
  schema and write-up generator" (`docs/OBJECTIVE.md:31-32`).

### 1.2 Universal Profile (`docs/OBJECTIVE.md` §3, lines 239-247)

- One profile per user; one namespace per module: `pas.*`, `jyotish.*`, `soir.*`, `raadsr.*`,
  `borderline.*`, `anima_animus.*`, `qcae.*` (`docs/OBJECTIVE.md:241-242`).
- Every write is an immutable, timestamped observation: instrument, version, raw responses,
  derived scores, confidence value. Retakes append, never overwrite (`docs/OBJECTIVE.md:243-245`).
- **Fidelity metric:** grows with module coverage, number of retakes, cross-result consistency
  and per-instrument confidence (`docs/OBJECTIVE.md:246-247`). No formula is given.

### 1.3 Visual shape: the visualizer, "Texture of the Soul" (`docs/OBJECTIVE.md` §4, lines 249-270)

Each dimension drives a distinct channel "so the image stays readable and does not blur into a
single average" (`docs/OBJECTIVE.md:251-252`). The mapping is labelled "initial mapping, to be
tuned" (`docs/OBJECTIVE.md:254`).

| Channel | Driven by | Ref |
|---|---|---|
| Texture / form (grain, density, symmetry, fractal depth) | PAS levels; RAADS-R sensory and structure subscales | `docs/OBJECTIVE.md:256` |
| Base color / palette | Jyotish: current Mahadasha lord, Moon nakshatra, lagna | `docs/OBJECTIVE.md:257` |
| Color shifting (hue drift, blending) | Antardasha and Pratyantardasha transitions, Sade Sati phase | `docs/OBJECTIVE.md:258` |
| Rhythm (pulse rate, syncopation, tempo) | SOI-R facets; borderline-status coordinate | `docs/OBJECTIVE.md:259` |
| Sound (timbre, harmonic tension, drone vs. motif) | Anima/animus stage; borderline-state vector | `docs/OBJECTIVE.md:260` |
| Clarity / resolution | Profile fidelity metric | `docs/OBJECTIVE.md:261` |

Output modes: live animated canvas (WebGL / Canvas with WebAudio); exportable still image and
short audiovisual loop; timeline scrubber replaying the soul-image's evolution
(`docs/OBJECTIVE.md:263-267`). Every visual element links back to its source dimension through an
"explain this color/sound" view (`docs/OBJECTIVE.md:269-270`).

The README word "shape" (`README.md:2`) is not used in OBJECTIVE; the nearest channel is
"Texture / form" (`docs/OBJECTIVE.md:256`).

### 1.4 Rhythm

- As a visual/audio channel: pulse rate, syncopation, tempo, driven by SOI-R facets and the
  borderline-status coordinate (`docs/OBJECTIVE.md:259`).
- In the original prompt: "a rhythm of the shifting colors and sounds" (`docs/PROMPT.md:26`).

### 1.5 Write-up (`docs/OBJECTIVE.md` §5, lines 272-276)

A narrative report per module and for the whole profile, covering each dimension's reading, the
current dasha and Sade Sati context, the borderline composite with its contributing weights, and
changes since the last snapshot. Module-level write-up hints: in Anima / Animus the operative
figure's spread is primary in the write-up (`docs/modules/anima-animus.md:88-89`); PAS output
includes "a narrative that explains the interactions between dimensions"
(`docs/OBJECTIVE.md:65-67`).

### 1.6 Development phases (`docs/OBJECTIVE.md:278-288`)

1 Foundations (profile schema, observation store, plugin interface); 2 Deterministic modules
(SOI-R, RAADS-R, Jyotish); 3 Knowledgebase (PASF pages, Bollas essay, anima/animus literature);
4 Interpretive modules (PAS levels, anima/animus item bank); 5 Composite (Borderline); 6
Visualizer v1 (color, texture, rhythm), v2 (sound, timeline); 7 Write-up engine and exports.

### 1.7 Defined vs. open (system level)

| Item | State | Ref |
|---|---|---|
| Module list and namespaces | Defined | `docs/OBJECTIVE.md:20-29`, `:241-242` |
| Observation record fields | Defined (field list) | `docs/OBJECTIVE.md:243-245` |
| Confidence value per observation | Named; no computation given | `docs/OBJECTIVE.md:244` |
| Fidelity metric | Inputs named; no formula | `docs/OBJECTIVE.md:246-247` |
| Channel → dimension mapping | Initial mapping, "to be tuned"; no value-to-parameter functions | `docs/OBJECTIVE.md:254-261` |
| Write-up content | Topics listed; no templates | `docs/OBJECTIVE.md:274-276` |
| Universal Profile store, visualizer, write-up | Not implemented | (no code) |

---

## 2. Module catalogue

| Module | Measures | Instrument / source | Items | Input type | Scoring formula | Output values and ranges | Thresholds / cut-offs | Status |
|---|---|---|---|---|---|---|---|---|
| PAS | Personality structure on E-I, R-F, A-U at Primitive / Basic / Contact levels, plus Digit Symbol | Gittinger PAS; PASF pages; Krauskopf (1999) threshold charts; Couchon NL29 (`docs/modules/pas.md:3-9`, `:51-58`, `:257-264`) | 10 weighted Wechsler subtest scores (Vocabulary omitted) (`docs/modules/pas.md:268`) | Weighted WAIS / Wechsler-Bellevue subtest scores; WAIS-R accepted via Table 1 (`docs/modules/pas.md:64-68`, `:245-247`); indirect assessment named (`:248-253`) | NL29 = round((R3 + 6·R4 + 2·R5 + I + S − DSy − 2) ÷ 10); deviation = subtest − NL; symbol from chart (`docs/modules/pas.md:62-68`, `:278`) | Per dimension: primitive (E+/E/I/I+, R+/R/F/F+, A+/A/U/U+), compensation and modification (u+, u, c, c+); Digit Symbol (l+, l, m, h, h+ on charts); NL; formula string (`docs/modules/pas.md:77-90`, `:323-325`) | Chart columns ≤ −6 … ≥ +3 per row; note b A ≥ 12 (WAIS) / ≥ 11 (WAIS-R) never u (`docs/modules/pas.md:70-113`) | Spec only (knowledgebase builder `tools/pasf_kb.py` exists; no scoring code) |
| Borderline Status | Continuous borderline coordinate and adjacent-state vector | Bollas (1996); DSM-5-TR, DSM-5 Section III, ICD-11, ICD-11 CPTSD via BPD Foundation; Southward & Cheavens (2018) (`docs/modules/borderline.md:6-17`) | None of its own (`docs/modules/borderline.md:3-4`) | Other modules' profile values via 13 declared feeds (`docs/modules/borderline.md:162-176`) | Not specified (mapping is "first pass", "meant to be tuned", `docs/modules/borderline.md:150`) | Coordinate (one continuous value; range not given); DSM 1-9 + count; AMPD; ICD-11; CPTSD; Bollas vector (9); 24-feature network; weighted states; feed states (`docs/modules/borderline.md:182-199`) | DSM five-or-more count (`docs/modules/borderline.md:43`, `:58-59`); PAI-BOR ≥ 38 cited from the paper (`:121-123`) | Spec only |
| QCAE | Cognitive and affective empathy | Reniers et al. (2011); items/key from EMERGE (`docs/modules/qcae.md:3-10`) | 31 (`docs/modules/qcae.md:214`) | Self-report, 4-point Likert (`docs/modules/qcae.md:221`) | Subscale sums; items 17, 24, 25, 27 reversed 1↔4, 2↔3 (`docs/modules/qcae.md:282-293`) | PT 10-40, OS 9-36, Cognitive 19-76, EC 4-16, PerR 4-16, ProxR 4-16, Affective 12-48, Total 31-124; `qcae.split` (`docs/modules/qcae.md:282-303`) | None stated | Spec only |
| RAADS-R | Autism-spectrum traits | Ritvo et al. (2011), Appendix 1-2 (`docs/modules/raads-r.md:3-10`) | 80 (`docs/modules/raads-r.md:14`) | Self-report, 4 options (now and young / only now / only < 16 / never) (`docs/modules/raads-r.md:18-23`) | Symptom items 3/2/1/0; 17 normative items 0/1/2/3; subscale sums (`docs/modules/raads-r.md:18-23`, `:140-154`) | SR 0-117, CI 0-42, Language 0-21, Sensory Motor 0-60, Total 0-240 (`docs/modules/raads-r.md:150-154`) | SR 31, CI 15, Language 4, SM 16, Total 65 (≥ 65 consistent with ASD) (`docs/modules/raads-r.md:150-154`, `:177`) | Spec only |
| SOI-R | Sociosexual orientation: Behavior, Attitude, Desire | Penke & Asendorpf (2008); author's manual (`docs/modules/soi-r.md:3-7`) | 9 (`docs/modules/soi-r.md:207-217`) | Self-report: items 1-3 partner counts, 4-6 agreement 1-9, 7-9 frequency 1-9 (`docs/modules/soi-r.md:207-221`) | Code items 1-3 to 1-9; reverse item 6; sum or average (`docs/modules/soi-r.md:225-235`) | Behavior, Attitude, Desire, Global (`docs/modules/soi-r.md:264`); range depends on sum/average and 9- or 5-point version (not stated) | None: "no natural cut-off" (`docs/modules/soi-r.md:256-258`) | Spec only |
| Anima / Animus | Contrasexual figure stage, polarity, Jungian type; figure routing | Jung, von Franz, Emma Jung; AACS (Chow & Jeffery 2018); SL-TDI; Beebe; routing research (`docs/modules/anima-animus.md:3-16`) | AACS 6 items × 11-point (`:130`); SL-TDI (proprietary, not in hand, `:165`); stage items not specified | Demographic routing fields (sex at birth, gender identity, attraction to men/women 0-1); self and observer polarity ratings; type inventory (`docs/modules/anima-animus.md:26-31`, `:136-138`) | Routing rules (`docs/modules/anima-animus.md:35-61`); no numeric scoring formula for stage, polarity or type | Figures (classical, compensatory, eros, operative, divergent); stage spreads 1-4 per figure; face; polarity self/observer/gap; 8 type scores; dominant/auxiliary/inferior (`docs/modules/anima-animus.md:179-197`) | Neutral band on polarity (width unset, `docs/modules/anima-animus.md:47`) | Spec only |

Connected modules (internals out of scope): Jyotish, input birth date/time/zone/lat/long
(`docs/modules/jyotish.md:11`), profile keys `jyotish.*` (`docs/modules/jyotish.md:90-104`),
implemented (`modules/jyotish/`). Chat Intake, input chat exports, output per-speaker logs, a
synthesized sequence and analysis-reader chunks (`docs/modules/intake.md:20-62`), implemented
(`modules/intake/`).

---

## 3. Module specifications

### 3.1 PAS: Personality Assessment System (`docs/modules/pas.md`)

**Inputs.**
- Weighted Wechsler subtest scores only (`docs/modules/pas.md:45`): Digit Span (DS), Arithmetic
  (A), Information (I), Block Design (BD), Similarities (S), Comprehension (C), Picture
  Arrangement (PA), Picture Completion (PC), Object Assembly (OA), Digit Symbol (DSy); Vocabulary
  is omitted (`docs/modules/pas.md:268`, `:291`).
- Accepted forms: Wechsler-Bellevue, WAIS, WB/G; "Later versions of the Wechsler, especially newer
  than the WAIS-R are not suitable for PAS use" (`docs/modules/pas.md:245-247`). WAIS-R scored on
  WAIS-R norms uses Table 1 (`docs/modules/pas.md:64-68`).
- Indirect assessment named: PASQ questionnaire ("research in progress and not a validated
  tool"), interviews, and "reading about behavior and reading speeches" (`docs/modules/pas.md:248-253`).
  No scoring is specified for these.
- OBJECTIVE adds: scores entered from an existing assessment or gathered through in-app
  performance tasks "(a later phase)" (`docs/OBJECTIVE.md:68-69`).

**Structure.** Three dimensions × three levels (`docs/modules/pas.md:15-33`):

| Dimension | Primitive | Compensation (Basic) | Modification (Contact) |
|---|---|---|---|
| E-I | Digit Span | Arithmetic | Information |
| R-F | Block Design | Similarities | Comprehension |
| A-U | Picture Arrangement | Picture Completion | Object Assembly |

Digit Symbol is read separately as overall quality of functioning (`docs/modules/pas.md:37-43`).

**Scoring, step by step.**
1. **Normal Level, NL29** (Couchon) (`docs/modules/pas.md:266-281`):
   - Omit Vocabulary; rank the remaining ten weighted scores high to low; ties keep their scores.
   - R3 × 1 + R4 × 6 + R5 × 2; add Information and Similarities; subtract Digit Symbol and 2;
     divide by 10; round.
   - **NL29 = round((R3 + 6·R4 + 2·R5 + Information + Similarities − Digit Symbol − 2) ÷ 10)**
     (`docs/modules/pas.md:278`).
   - Rounding is half up (11.5 → 12), required by the worked cases (`docs/modules/pas.md:280-281`).
2. **Deviation** = weighted subtest score − rounded NL; always a whole number
   (`docs/modules/pas.md:62-63`, `:283-284`).
3. **Symbol** read from the chart for the test form: Table 2 (WAIS, "Winne") or Table 1 (WAIS-R,
   Krauskopf) (`docs/modules/pas.md:64-68`). Table 1 differs from Table 2 only in the S, I, C and
   OA rows (`docs/modules/pas.md:94-103`).

**Table 2, WAIS** (`docs/modules/pas.md:77-90`), columns are deviation from NL:

| Subtest | ≤ −6 | −5 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | ≥ +3 |
|---|---|---|---|---|---|---|---|---|---|---|
| Digit Span | E+ | E | E | E | I | I | I | I+ | I+ | I+ |
| Arithmetic | u+ | u | u | u | c | c | c | c+ | c+ | c+ |
| Information | u+ | u+ | u+ | u | u | u | c | c | c | c+ |
| Block Design | F+ | F+ | F+ | F | F | F | R | R | R | R+ |
| Similarities, R subject | u+ | u+ | u+ | u | u | u | c | c | c | c+ |
| Similarities, F subject | c+ | c+ | c+ | c | c | c | u | u | u | u+ |
| Comprehension | u+ | u+ | u+ | u | u | u | c | c | c | c+ |
| Picture Arrangement | U+ | U | U | U | A | A | A | A+ | A+ | A+ |
| Picture Completion, A subject | c+ | c | c | c | u | u | u | u+ | u+ | u+ |
| Picture Completion, U subject | u+ | u | u | u | c | c | c | c+ | c+ | c+ |
| Object Assembly | c+ | c+ | c | c | c | u | u | u | u+ | u+ |
| Digit Symbol | l+ | l+ | l | l | m | m | m | h | h | h+ |

**Table 1, WAIS-R rows that differ** (`docs/modules/pas.md:99-103`):

| Subtest | ≤ −6 | −5 | −4 | −3 | −2 | −1 | 0 | +1 | +2 | ≥ +3 |
|---|---|---|---|---|---|---|---|---|---|---|
| Information | u+ | u+ | u+ | u | u | c | c | c | c | c+ |
| Similarities, R subject | u+ | u+ | u+ | u | c | c | c | c | c | c+ |
| Similarities, F subject | c+ | c+ | c+ | c | u | u | u | u | u | u+ |
| Comprehension | u+ | u+ | u+ | u | u | c | c | c | c | c+ |
| Object Assembly | c+ | c+ | c | c | c | c | u | u | u+ | u+ |

**Branching inside the chart** (`docs/modules/pas.md:105-116`):
- Note a: "If D is 3 points below NL and A is 3 or more points below D, the formulation is Iu (or
  Iu+, if Arithmetic is u+)."
- Note b: weighted A ≥ 12 (WAIS) / A ≥ 11 (WAIS-R) "is never u"; replacement symbol not stated.
- Note c: Similarities row chosen by the Block Design reading (R or F).
- Note d: Picture Completion row chosen by the Picture Arrangement reading (A or U).
- Note e: referenced, not printed.
- Extreme columns read as open-ended (≤ −6, ≥ +3) by the document's own inference; "the charts
  themselves do not say so" (`docs/modules/pas.md:70-73`).

**Validation against worked cases** (`docs/modules/pas.md:118-134`, `:291-298`): three PASF case
studies reproduce letter-for-letter (e.g. Case 1, NL 15, `15(EccFucAcc)`). Alternative rounding
schemes fail the cases (`docs/modules/pas.md:131-134`).

**Reference-only prose bands** from the Wechsler page differ from the charts and are kept for
reference only; "The charts above are the scoring table" (`docs/modules/pas.md:136-213`).

**Digit Symbol reading** (`docs/modules/pas.md:215-229`): position relative to NL estimates
awareness of and inclination to interact with the environment; extremes (u+/c+) read as wide mood
swings and an "episodic" quality; under stress c+ intensifies Contact, u+ moves toward Basic.

**Trajectories** (`docs/modules/pas.md:231-241`): four per dimension (neither, both, Compensation
only, Modification only). Uncompensated = relaxed; compensated = tension ("driven, Type-A");
strong primitive plus intense compensation = repression.

**Outputs** (`docs/modules/pas.md:321-325`): for each of `pas.ei`, `pas.rf`, `pas.au`:
`primitive` (pole and strength), `compensation` (u+, u, c, c+), `modification` (u+, u, c, c+);
plus `pas.digit_symbol`, `pas.normal_level`, full PAS formula string. OBJECTIVE additionally lists
Compensation state as none / suppressed / repressed, the Contact presentation, and an interaction
narrative (`docs/OBJECTIVE.md:63-67`).

**Sources of numbers:** chart from Krauskopf (1999) p. 179 (`docs/modules/pas.md:51-58`); NL29
from Couchon and Winne (1966) (`docs/modules/pas.md:257-264`); worked cases from
https://www.pasf.org/cases.php (`docs/modules/pas.md:120`).

**Not in hand:** NL2001 method, PAS profile atlas, members' area (`docs/modules/pas.md:316-319`).

### 3.2 Borderline Status (`docs/modules/borderline.md`)

**Inputs.** No questionnaire; uses every other module's results (`docs/modules/borderline.md:3-4`;
`docs/OBJECTIVE.md:156-161`). Inputs are the 13 declared feeds (section 4 below).

**Feed control** (`docs/modules/borderline.md:152-160`, `:178-180`): each feed has an ID and per
scoring run a state:
- `on`: source module's current value (default);
- `fixed`: held at a stated value;
- `off`: not applied.
Each observation records `borderline.feeds.<feed ID>.state` and `.value`.

**Conceptual dimensions.**
- Bollas constructs, each a dimension (`docs/modules/borderline.md:25-37`): Turbulence as primary
  object; Borderline objects; Widening gyre; Merger through affliction; Fullness and emptiness;
  Screen objects and the contractual false self; The vertiginous self; Catastrophe affinity;
  Retreat and return (nine).
- DSM-5-TR nine criteria, each scored as its own severity dimension, plus the count against the
  five-or-more rule (`docs/modules/borderline.md:39-59`).
- DSM-5 Section III: identity, self-direction, empathy, intimacy; traits Negative Affectivity,
  Antagonism, Disinhibition (`docs/modules/borderline.md:61-69`).
- ICD-11 personality disorder (self and interpersonal functioning, ~2 years or more) and
  Borderline pattern with nine descriptors (`docs/modules/borderline.md:71-94`).
- ICD-11 CPTSD: PTSD plus affect regulation, negative self-concept, relationship difficulty
  (`docs/modules/borderline.md:96-103`).
- Overlap figures: CPTSD in ~50% of women with BPD; BPD in ~8% of CPTSD; PTSD in 60% of BPD
  (`docs/modules/borderline.md:105-109`); OBJECTIVE calls them "Comorbidity priors for the state
  vector" (`docs/OBJECTIVE.md:149-152`).
- Southward & Cheavens network (`docs/modules/borderline.md:111-146`): three core deficits
  (emotion dysregulation, interpersonal problems, self-identity disturbance); PAI-BOR, 24 items,
  4-point scale, subscales Affective Instability, Identity Disturbance, Negative Relationships,
  Self-Harm; High BPD = total ≥ 38 (sensitivity 88.0%, specificity 88.4%, AUC .95); central
  features listed; 24 features with RS items 7, 12, 14, 19, 20, 24. "The full PAI-BOR item
  wordings belong to the PAI's publisher and are not in the paper" (`:146`).

**Scoring.** No formula is given for the coordinate, the criterion severities, the Bollas
vector, or the state weights. The feature network places "the central features carrying the most
weight in the coordinate" (`docs/modules/borderline.md:190-191`); weights are not given.

**Outputs** (`docs/modules/borderline.md:182-199`): `borderline.coordinate` (one continuous value);
`borderline.dsm.1` … `.dsm.9`, `borderline.dsm.count`; `borderline.ampd.*`; `borderline.icd11.*`;
`borderline.cptsd.*`; `borderline.bollas.*`; `borderline.features.*`; `borderline.states.*`
(e.g. anxiety, narcissistic, PTSD and CPTSD, depressive, dissociative, autistic overlap, each
weighted); `borderline.feeds.<feed ID>.state|value`.

**Bridge to PAS:** Bollas's turbulence and fragmentation "map naturally onto PAS stress dynamics,
where the Contact layer collapses and repressed Compensation breaks through"
(`docs/OBJECTIVE.md:123-124`).

### 3.3 QCAE (`docs/modules/qcae.md`)

**Inputs.** 31 self-report items, 1 Strongly disagree · 2 Slightly disagree · 3 Slightly agree ·
4 Strongly agree (`docs/modules/qcae.md:219-221`). Item texts at `docs/modules/qcae.md:225-278`.

**Scoring** (`docs/modules/qcae.md:280-293`):

| Score | Items | Range |
|---|---|---|
| Perspective Taking | 1-10 | 10-40 |
| Online Simulation | 11-19 (17 reversed) | 9-36 |
| Cognitive Empathy | PT + OS | 19-76 |
| Emotion Contagion | 20-23 | 4-16 |
| Peripheral Responsivity | 24-27 (24, 25, 27 reversed) | 4-16 |
| Proximal Responsivity | 28-31 | 4-16 |
| Affective Empathy | three affective subscales | 12-48 |
| Total QCAE | Cognitive + Affective | 31-124 |

Reverse scoring: 1 ↔ 4, 2 ↔ 3 (`docs/modules/qcae.md:293`).

**Derived:** `qcae.split`, "the gap between the cognitive and affective scores, each first
expressed as a fraction of its own range"; a project addition (`docs/modules/qcae.md:301-303`).
OBJECTIVE describes it as "the signed gap between the two totals" with readings: high cognitive /
low affective = narcissistic / antagonistic signature; low cognitive / intact or high affective =
autistic signature, cross-checking RAADS-R; high affective contagion with unstable perspective
taking = borderline signature (`docs/OBJECTIVE.md:230-235`).

**Outputs** (`docs/modules/qcae.md:297-299`): `qcae.perspective_taking`, `qcae.online_simulation`,
`qcae.cognitive`, `qcae.emotion_contagion`, `qcae.peripheral_responsivity`,
`qcae.proximal_responsivity`, `qcae.affective`, `qcae.total`, plus `qcae.split`.

**Source of numbers:** item numbers, key and reversed items are EMERGE's and "have not yet been
checked against the item order and key printed in Reniers et al. (2011)"
(`docs/modules/qcae.md:208-210`).

### 3.4 RAADS-R (`docs/modules/raads-r.md`)

**Inputs.** 80 statements, one answer each (`docs/modules/raads-r.md:14-23`). Cover page collects
name, contact, date, age, gender, marital status, children, driver's license, education, prior
diagnoses, age at first speech (`docs/modules/raads-r.md:26-29`); no use of these in scoring is
specified.

**Response coding** (`docs/modules/raads-r.md:18-23`):

| Answer | Symptom items | Normative items (*) |
|---|---|---|
| True now and when I was young | 3 | 0 |
| True only now | 2 | 1 |
| True only when I was younger than 16 | 1 | 2 |
| Never true | 0 | 3 |

**Reverse-keyed (normative) items** (`docs/modules/raads-r.md:138-144`): 1, 6, 11, 18, 23, 26,
33, 37, 43, 47, 48, 53, 58, 62, 68, 72, 77 (17 items). The paper's text says 16; "The engine
keys the 17 items the sheet marks."

**Subscales** (`docs/modules/raads-r.md:146-154`); the item lists partition items 1-80 exactly
once (39 + 14 + 7 + 20 = 80):

| Subscale | Items | Count | Cut point | Max |
|---|---|---|---|---|
| Social Relatedness | 1, 3, 5, 6, 8, 11, 12, 14, 17, 18, 20, 21, 22, 23, 25, 26, 28, 31, 37, 38, 39, 43, 44, 45, 47, 48, 53, 54, 55, 60, 61, 64, 68, 69, 72, 76, 77, 79, 80 | 39 | 31 | 117 |
| Circumscribed Interests | 9, 13, 24, 30, 32, 40, 41, 50, 52, 56, 63, 70, 75, 78 | 14 | 15 | 42 |
| Language | 2, 7, 15, 27, 35, 58, 66 | 7 | 4 | 21 |
| Sensory Motor | 4, 10, 16, 19, 29, 33, 34, 36, 42, 46, 49, 51, 57, 59, 62, 65, 67, 71, 73, 74 | 20 | 16 | 60 |
| Total | 1-80 | 80 | 65 | 240 |

(Items listed here in ascending order; the document lists them in its own order.)

**Thresholds:** "A total of 65 or greater is consistent with a clinical diagnosis of ASD; 64 or
lower is not" (`docs/modules/raads-r.md:177`). Sensitivity/specificity at each cut point
(`docs/modules/raads-r.md:158-166`).

**Norms:** subscale means (SD) for autistic spectrum, Asperger, no DSM-IV diagnosis, other DSM-IV
diagnosis (`docs/modules/raads-r.md:168-175`). Reliability: α .789-.923; test-retest r = .987
(`docs/modules/raads-r.md:179-183`).

**Outputs** (`docs/modules/raads-r.md:185-188`): `raadsr.social_relatedness`,
`raadsr.circumscribed_interests`, `raadsr.language`, `raadsr.sensory_motor`, `raadsr.total`.
OBJECTIVE: each subscale "compared with its published threshold" (`docs/OBJECTIVE.md:99-100`).

**Source:** Ritvo et al. (2011), PMC3134766, Appendix 1 (scale) and Appendix 2 (scoring)
(`docs/modules/raads-r.md:3-10`).

### 3.5 SOI-R (`docs/modules/soi-r.md`)

**Inputs.** 9 items (`docs/modules/soi-r.md:207-217`): items 1-3 partner counts on 0, 1, 2, 3, 4,
5-6, 7-9, 10-19, 20 or more; items 4-6 agreement 1-9; items 7-9 frequency 1-9 (never … at least
once a day, `docs/modules/soi-r.md:219-221`).

**Scoring** (Short Manual, `docs/modules/soi-r.md:223-239`):
1. Code items 1-3: 0 = 1, 1 = 2, 2 = 3, 3 = 4, 4 = 5, 5-6 = 6, 7-9 = 7, 10-19 = 8, 20+ = 9.
2. Reverse-code item 6.
3. Aggregate by sum or average: Behavior 1-3 (α .85), Attitude 4-6 (α .87), Desire 7-9 (α .86),
   Global 1-9 (α .83).
- Open-response format for items 1-3: recode to 1-9 first; original SOI total can then be
  computed by adding original items 2, 4, 7 (`docs/modules/soi-r.md:237-239`).

**5-point version** (`docs/modules/soi-r.md:241-252`): Behavior 0; 1; 2-3; 4-7; 8+ coded 1-5;
Attitude 1-5; Desire never … nearly every day coded 1-5. α (n = 8,549): .83 total, .81 B, .82 A,
.85 D.

**Thresholds:** none. "There is no natural cut-off … I strongly recommend that you analyze SOI-R
data dimensionally" (`docs/modules/soi-r.md:256-258`). Norms for both versions are PDFs on the
author's page (`docs/modules/soi-r.md:260`); not reproduced in the document.

**Outputs** (`docs/modules/soi-r.md:262-264`): `soir.behavior`, `soir.attitude`, `soir.desire`,
`soir.global`. Ranges are not stated; they follow from the aggregation choice (sum of 9-point
items: facets 3-27, global 9-81; average: 1-9).

### 3.6 Anima / Animus (`docs/modules/anima-animus.md`, `docs/research/anima-animus-routing.md`)

**Inputs** (`docs/modules/anima-animus.md:24-31`):

| Input | Values |
|---|---|
| `sex_at_birth` | male, female, intersex, unknown |
| `gender_identity` | man, woman, non-binary, unknown |
| Partner preference | attraction to men (0-1), attraction to women (0-1), or unknown; sexual attraction, romantic when sexual is absent |
| Gender-role compliance | derived: signed position of self-rated polarity toward the pole of the gender identity (positive = conforming) |

Plus the polarity read (self and observer) and the type read.

**Routing: three determinations** (`docs/modules/anima-animus.md:33-41`; research
`docs/research/anima-animus-routing.md:341-349`):
- **Classical:** opposite of `sex_at_birth`: male → anima, female → animus, intersex/unknown →
  undetermined.
- **Compensatory:** opposite of the conscious gender position: masculine → anima, feminine →
  animus, no single position → both.
- **Eros:** gender of desired partner: men → animus, women → anima, both → both (weighted by the
  two attraction values), none → none.

**Conscious gender position** (`docs/modules/anima-animus.md:43-47`):
1. Self-rated polarity outside the neutral band → the side it lies on.
2. Inside the band or missing → gender identity (man → masculine, woman → feminine, non-binary →
   no single position).
3. Polarity and gender identity both missing → `sex_at_birth`, basis recorded as `sex_at_birth`.
Band width "is set when the AACS items and norms are in hand".

**Operative figure** (`docs/modules/anima-animus.md:49-61`):
1. Compensatory = eros → that figure.
2. Compensatory "both" or undetermined → eros figure if any, otherwise both.
3. Diverge → compensatory, eros stored, `divergent` set. *Proposed, pending owner ratification*
   (alternatives: eros-first, Walker/Hopcke; plural school).
- Compensatory figure follows the conscious attitude when compliance crosses the band (flips for
  non-conforming subjects). *Proposed, pending owner ratification* (alternative: identity-anchored,
  Young-Eisendrath/Colman).
- The classical figure never decides the operative figure except as the presumptive default
  (`docs/research/anima-animus-routing.md:374-376`).

Case table: `docs/modules/anima-animus.md:63-81`; full table with sources and unknown-input
cases: `docs/research/anima-animus-routing.md:411-441`. School choices C1-C3:
`docs/research/anima-animus-routing.md:381-409`.

**Reads** (`docs/modules/anima-animus.md:86-92`):
1. **Stage** — four-stage spread per figure, both spreads stored for every subject, operative
   spread primary in write-up. Anima: Eve, Helen, Mary, Sophia; Animus: physical power, action,
   word, meaning (`docs/modules/anima-animus.md:94-120`). Positive or negative face recorded per
   figure (`:122-124`). No item bank or scoring rule for stage is given; OBJECTIVE lists the
   "anima/animus item bank" as phase 4 (`docs/OBJECTIVE.md:285`).
2. **Polarity** — AACS, 6 items, 11-point scale, unidimensional (86% variance), α .964; validated
   as an observer rating (n = 245) (`docs/modules/anima-animus.md:126-140`). Taken self-rated and
   observer-rated; gap stored. Item wordings "not yet in hand" (`:140`).
3. **Jungian type** — SL-TDI, eight modes (IS, ES, IN, EN, IT, ET, IF, EF) scored independently;
   ranking gives dominant, auxiliary, least-deployed; least-deployed (inferior) carries the
   anima/animus (Beebe) (`docs/modules/anima-animus.md:142-163`). Item set proprietary, "not yet in
   hand" (`:165`).

**Combination** (`docs/modules/anima-animus.md:167-177`): stage = how far developed; polarity =
balance and projection (self-observer gap); type = through which function. AIIA used as
organizing frame for the stage read; no published instrument found.

**Outputs** (`docs/modules/anima-animus.md:179-197`): `anima_animus.input.*`;
`anima_animus.compliance` (null if polarity or gender identity missing);
`anima_animus.figure.classical|compensatory|compensatory_basis|eros|operative|divergent`;
`anima_animus.anima.stage.1-4`, `.anima.face`; `anima_animus.animus.stage.1-4`, `.animus.face`;
`anima_animus.polarity.self|observer|gap`; `anima_animus.type.<8 modes>`;
`anima_animus.type.dominant|auxiliary|inferior`.

---

## 4. Cross-module feeds

### 4.1 Declared Borderline feeds (`docs/modules/borderline.md:162-176`)

Each feed can be `on`, `fixed` or `off` per run (`docs/modules/borderline.md:152-160`).

| Feed ID | From | To | Value passed | Informs | Declared |
|---|---|---|---|---|---|
| `pas.contact` | PAS | Borderline | `pas.ei/rf/au` modification | Stability of Contact level | `docs/modules/borderline.md:164` |
| `pas.compensation` | PAS | Borderline | `pas.ei/rf/au` compensation | Repressed vs suppressed Compensation | `docs/modules/borderline.md:165` |
| `pas.digit_symbol` | PAS | Borderline | `pas.digit_symbol` | "Episodic" reading for mood swings | `docs/modules/borderline.md:166` |
| `pas.regression` | PAS | Borderline | `pas.ei/rf/au` primitive against modification | Regression toward Primitive under stress | `docs/modules/borderline.md:167` |
| `soir.behavior` | SOI-R | Borderline | `soir.behavior` | Sex area of DSM criterion 4 | `docs/modules/borderline.md:168` |
| `soir.desire_behavior_gap` | SOI-R | Borderline | `soir.desire` against `soir.behavior` | Target not named | `docs/modules/borderline.md:169` |
| `raadsr.social_relatedness` | RAADS-R | Borderline | `raadsr.social_relatedness` | Autistic overlap / differential | `docs/modules/borderline.md:170` |
| `raadsr.sensory_motor` | RAADS-R | Borderline | `raadsr.sensory_motor` | Autistic overlap / differential | `docs/modules/borderline.md:171` |
| `qcae.contagion_vs_perspective` | QCAE | Borderline | `qcae.emotion_contagion` against `qcae.perspective_taking` | Empathy and intimacy axes | `docs/modules/borderline.md:172` |
| `anima_animus.projection` | Anima / Animus | Borderline | `anima_animus.figure.*`, `.anima.face`, `.animus.face` | Projection onto partners (idealisation / devaluation) | `docs/modules/borderline.md:173` |
| `anima_animus.stage` | Anima / Animus | Borderline | `anima_animus.anima.stage.*`, `.animus.stage.*` | Stage of the contrasexual figure | `docs/modules/borderline.md:174` |
| `jyotish.dasha` | Jyotish | Borderline | `jyotish.mahadasha`, `.antardasha`, `.pratyantardasha` | Timing window | `docs/modules/borderline.md:175` |
| `jyotish.sade_sati` | Jyotish | Borderline | `jyotish.sade_sati_phase` | Timing window | `docs/modules/borderline.md:176` |

### 4.2 Other declared dependencies

| From | To | Value | Declared |
|---|---|---|---|
| PAS levels, SOI-R, RAADS-R, QCAE empathy split, anima/animus stage, "optional supplementary screeners" | Borderline (synthesis) | Module results | `docs/OBJECTIVE.md:156-161` |
| PAS stress dynamics (Contact collapse, repressed Compensation) | Borderline (Bollas turbulence) | Conceptual bridge | `docs/OBJECTIVE.md:123-124` |
| QCAE | Borderline | AMPD empathy and intimacy axes | `docs/OBJECTIVE.md:236-237` |
| QCAE | Visualizer, Sound channel | Not specified | `docs/OBJECTIVE.md:236-237` |
| QCAE (low cognitive / high affective) | RAADS-R | Cross-check of autistic signature | `docs/OBJECTIVE.md:233-234` |
| Anima / Animus polarity (self) | Anima / Animus routing | Compliance and conscious gender position → compensatory figure | `docs/modules/anima-animus.md:31`, `:43-47`, `:136-138` |
| Anima / Animus type (inferior mode) | Anima / Animus | Carrier function of the operative figure | `docs/modules/anima-animus.md:160-163` |
| Anima / Animus operative figure | Write-up | Primary stage spread | `docs/modules/anima-animus.md:88-89` |
| Comorbidity priors (BPD/CPTSD/PTSD) | Borderline state vector | 50% / 8% / 60% | `docs/OBJECTIVE.md:149-152`; `docs/modules/borderline.md:105-109` |
| PAS levels; RAADS-R sensory and structure subscales | Visualizer, Texture / form | — | `docs/OBJECTIVE.md:256` |
| Jyotish Mahadasha lord, Moon nakshatra, lagna | Visualizer, Base color | (`jyotish.mahadasha`, `jyotish.janma_nakshatra`, `jyotish.lagna`, `docs/modules/jyotish.md:96-100`) | `docs/OBJECTIVE.md:257` |
| Jyotish Antardasha, Pratyantardasha, Sade Sati phase | Visualizer, Color shifting | (`jyotish.antardasha`, `.pratyantardasha`, `.sade_sati_phase`, `docs/modules/jyotish.md:101-103`) | `docs/OBJECTIVE.md:258` |
| SOI-R facets; Borderline coordinate | Visualizer, Rhythm | — | `docs/OBJECTIVE.md:259` |
| Anima/animus stage; Borderline state vector | Visualizer, Sound | — | `docs/OBJECTIVE.md:260` |
| Fidelity metric (coverage, retakes, consistency, confidence) | Visualizer, Clarity | — | `docs/OBJECTIVE.md:246-247`, `:261` |
| All modules; dasha and Sade Sati; Borderline composite with weights; change since last snapshot | Write-up | — | `docs/OBJECTIVE.md:274-276` |
| Chat Intake synthesized sequence / chunks | "the analysis tool" (not named) | `chunk_NNN.txt` + `manifest.json` | `docs/modules/intake.md:3`, `:13`, `:36-38`, `:61-62` |
| pasf.org mirror (incl. PASQ questions) | PAS knowledgebase (text) | `knowledgebase/pasf/` | `tools/pasf_kb.py:1-5`, `:101-103`; `docs/OBJECTIVE.md:70-72` |

### 4.3 Multi-axis syntheses

- **Anima / Animus three axes** (OBJECTIVE): Polarity (self and observer; gap = projection
  signal), Carrier (SL-TDI; least-deployed mode and its score), Integration (projection →
  integration, anchored on attachment style, emotional intelligence and ego-development stage)
  (`docs/OBJECTIVE.md:204-215`). The module document's three reads are Stage, Polarity, Type
  (`docs/modules/anima-animus.md:86-92`, `:167-173`).
- **Borderline composite:** coordinate plus criterion, Bollas, feature-network and state vectors
  from all feeds (`docs/modules/borderline.md:182-193`).
- **Universal Profile / fidelity:** coverage × retakes × consistency × confidence, no formula
  (`docs/OBJECTIVE.md:246-247`).

---

## 5. Tuning points for accuracy

| Name | Ref | Current value | What changing it does | Outputs that move |
|---|---|---|---|---|
| NL29 rank coefficients | `docs/modules/pas.md:271-272`, `:278` | R3 × 1, R4 × 6, R5 × 2 | Shifts the Normal Level baseline | `pas.normal_level`, every deviation and symbol |
| NL29 additive terms and divisor | `docs/modules/pas.md:273-278` | + I + S − DSy − 2, ÷ 10 | As above | As above |
| Wechsler-page NL variant | `docs/modules/pas.md:286-289` | Not used (R5 × 5, no ÷ 10) | Alternative baseline; fails worked cases | As above |
| NL rounding | `docs/modules/pas.md:62`, `:280-281`, `:131-134` | Round half up, before deviations | Alternatives (truncate deviation, unrounded NL) change symbols at boundaries | All PAS symbols |
| Vocabulary omission | `docs/modules/pas.md:268` | Omitted from ranking | Changes R3-R5 | NL, all symbols |
| Table selection by test form | `docs/modules/pas.md:64-68` | Table 2 for WAIS/WAIS-norms; Table 1 for WAIS-R on WAIS-R norms | Different thresholds for S, I, C, OA | Compensation of R-F, modification of E-I, R-F, A-U |
| Chart thresholds per subtest | `docs/modules/pas.md:77-90`, `:99-103` | As tabulated | Moves symbol bands | `pas.*.primitive/compensation/modification`, `pas.digit_symbol`, formula string |
| Open-ended extreme columns | `docs/modules/pas.md:70-73` | ≤ −6 and ≥ +3 read as open | Defines symbols beyond printed range | Extreme symbols |
| Note a (Iu override) | `docs/modules/pas.md:107-108` | D 3 below NL and A ≥ 3 below D → Iu / Iu+ | Overrides E reading | `pas.ei` |
| Note b (A never u) | `docs/modules/pas.md:109-110` | A ≥ 12 (WAIS), ≥ 11 (WAIS-R) | Blocks u on Arithmetic; replacement unstated | `pas.ei.compensation` |
| Notes c, d row selection | `docs/modules/pas.md:111-112` | S row by BD (R/F); PC row by PA (A/U) | Inverts compensation reading | `pas.rf.compensation`, `pas.au.compensation` |
| Prose bands (reference only) | `docs/modules/pas.md:136-213` | Not used for scoring | Would replace the charts | All PAS symbols |
| NL method choice | `docs/modules/pas.md:302-319` | NL29 (NL2001 not in hand) | Different baseline | All PAS outputs |
| Borderline feed states | `docs/modules/borderline.md:152-160` | `on` by default; `fixed`/`off` per run | Ablation / benchmark per feed | Coordinate, all vectors |
| Borderline feed mapping (13 feeds) | `docs/modules/borderline.md:150`, `:162-176` | "first pass … meant to be tuned" | Changes which source informs which construct | Coordinate, criterion/Bollas/state vectors |
| DSM five-or-more rule | `docs/modules/borderline.md:43`, `:58-59`; `docs/OBJECTIVE.md:127-128` | Count ≥ 5, reported as one reading | Categorical reading | `borderline.dsm.count` |
| PAI-BOR High/Low cut | `docs/modules/borderline.md:121-123` | ≥ 38 (from the paper) | Group split for central features | Feature network weights (if used) |
| Central-feature weighting | `docs/modules/borderline.md:125-133`, `:190-191` | Central features weigh most; values not given | Coordinate composition | `borderline.coordinate`, `borderline.features.*` |
| Comorbidity priors | `docs/modules/borderline.md:105-109`; `docs/OBJECTIVE.md:149-152` | 50%, 8%, 60% | State vector priors | `borderline.states.*`, `borderline.cptsd.*` |
| ICD-11 duration | `docs/modules/borderline.md:80` | e.g. 2 years or more | Persistence criterion | `borderline.icd11.*` |
| QCAE reverse-scored items | `docs/modules/qcae.md:208`, `:285-293` | 17, 24, 25, 27; 1↔4, 2↔3 | Subscale values | `qcae.online_simulation`, `qcae.peripheral_responsivity`, totals, split |
| QCAE item-to-subscale key | `docs/modules/qcae.md:208-210`, `:282-291` | EMERGE key (unchecked vs Reniers) | Subscale composition | All `qcae.*` |
| QCAE split normalisation | `docs/modules/qcae.md:301-303`; `docs/OBJECTIVE.md:230` | Each score as fraction of own range, then gap | Sign and scale of split | `qcae.split`, Borderline empathy axes |
| QCAE signature readings | `docs/OBJECTIVE.md:231-235` | High C/low A, low C/high A, high contagion/unstable PT | Interpretation labels | Write-up, RAADS-R cross-check |
| RAADS-R response coding | `docs/modules/raads-r.md:18-23` | 3/2/1/0 symptom; 0/1/2/3 normative | Item values | All `raadsr.*` |
| RAADS-R normative item set | `docs/modules/raads-r.md:138-144` | 17 items (sheet), vs 16 (paper text) | One item flips direction | Subscale containing it, total |
| RAADS-R subscale membership | `docs/modules/raads-r.md:150-153` | As tabulated | Subscale composition | `raadsr.*` subscales |
| RAADS-R cut points | `docs/modules/raads-r.md:150-154`, `:177` | SR 31, CI 15, L 4, SM 16, Total 65 | Threshold flags | Threshold comparisons |
| SOI-R items 1-3 coding | `docs/modules/soi-r.md:225-226`, `:237-238` | Count bands → 1-9 | Behavior values | `soir.behavior`, `soir.global` |
| SOI-R item 6 reversal | `docs/modules/soi-r.md:227` | Reversed | Attitude values | `soir.attitude`, `soir.global` |
| SOI-R aggregation | `docs/modules/soi-r.md:228` | "sum or average" (not chosen) | Scale of all scores | All `soir.*`, Rhythm channel |
| SOI-R form version | `docs/modules/soi-r.md:203-252` | 9-point; 5-point alternative | Response bands and ranges | All `soir.*` |
| SOI-R norms | `docs/modules/soi-r.md:260` | Author PDFs, not in document | Normed scores | All `soir.*` |
| Neutral band width (polarity) | `docs/modules/anima-animus.md:47`; `docs/research/anima-animus-routing.md:363`, `:468-469` | Unset | Who counts as conforming / non-conforming | Compensatory, operative, divergent |
| C1 attitude- vs identity-anchored compensatory | `docs/modules/anima-animus.md:58-61`; `docs/research/anima-animus-routing.md:383-393` | Attitude-anchored (proposed) | Flips figure for non-conforming subjects | `figure.compensatory`, `.operative`, `.divergent` |
| C2 operative on divergence | `docs/modules/anima-animus.md:53-56`; `docs/research/anima-animus-routing.md:395-406` | Compensation-first (proposed) | Eros-first or plural alternatives | `figure.operative`, primary write-up spread |
| C3 both spreads scored | `docs/research/anima-animus-routing.md:408-409` | Yes | — | Stage spreads |
| Self vs observer polarity for conscious position | `docs/research/anima-animus-routing.md:470-473` | Self read | Changes compliance basis | `compliance`, compensatory chain |
| Eros weighting | `docs/modules/anima-animus.md:41` | "weighted by the two attraction values"; no formula | Bisexual eros figure weighting | `figure.eros` |
| Romantic-for-sexual substitution | `docs/modules/anima-animus.md:30` | Romantic used when sexual attraction absent | Eros for asexual subjects | `figure.eros` |
| Fallback to sex at birth | `docs/modules/anima-animus.md:45-46` | When polarity and identity missing | Presumptive compensatory | `figure.compensatory(_basis)` |
| Inferior = least-deployed | `docs/modules/anima-animus.md:160-163` | Beebe's model | Carrier function | `type.inferior` |
| Visualizer channel mapping | `docs/OBJECTIVE.md:254-261` | "initial mapping, to be tuned" | Which dimension drives which channel | Soul-image |
| Fidelity metric inputs | `docs/OBJECTIVE.md:246-247` | Coverage, retakes, consistency, confidence | Clarity of image | Clarity channel |
| Jyotish ayanamsa / node / year length (feeds only) | `docs/OBJECTIVE.md:78`; `docs/modules/jyotish.md:15-17`, `:51` | Lahiri; mean node for dashas; 365.25-day year | Shifts dasha dates and phases | `jyotish.*` feeds to Borderline and Color channels |

---

## 6. Open questions and inconsistencies

Observations only, with references.

**System**
1. Fidelity metric and per-observation confidence have no formula or range
   (`docs/OBJECTIVE.md:244`, `:246-247`).
2. No channel has a value-to-parameter mapping; all are "initial mapping, to be tuned"
   (`docs/OBJECTIVE.md:254`).
3. README "visual shape" (`README.md:2`) has no matching term in OBJECTIVE §4; the prompt defines
   rhythm as "a rhythm of the shifting colors and sounds" (`docs/PROMPT.md:26`) while OBJECTIVE
   makes Rhythm its own channel driven by SOI-R and the borderline coordinate
   (`docs/OBJECTIVE.md:259`).
4. QCAE is said to feed the Sound channel (`docs/OBJECTIVE.md:236-237`), but the channel table
   lists only anima/animus stage and borderline-state vector for Sound (`docs/OBJECTIVE.md:260`).
5. Texture is driven by "RAADS-R sensory and structure subscales" (`docs/OBJECTIVE.md:256`);
   RAADS-R has no subscale named "structure" (`docs/modules/raads-r.md:150-153`).
6. The namespace list has no `intake.*` (`docs/OBJECTIVE.md:242`); Chat Intake output goes to
   "the analysis tool" (`docs/modules/intake.md:13`, `:61-62`), which no document names or
   specifies. PAS lists "reading speeches" as an indirect input (`docs/modules/pas.md:252-253`);
   no document connects intake output to PAS or any other module.
7. Development phases (`docs/OBJECTIVE.md:278-288`) do not mention QCAE or Chat Intake.

**PAS**
8. OBJECTIVE gives Compensation states as none / suppressed / repressed
   (`docs/OBJECTIVE.md:63-64`); the module stores compensation as u+, u, c, c+
   (`docs/modules/pas.md:324`). No mapping between the two is given. OBJECTIVE's "Contact
   presentation" and interaction narrative (`docs/OBJECTIVE.md:64-67`) have no profile key in
   `docs/modules/pas.md:321-325`.
9. Dimensions are described as ratio scales (`docs/modules/pas.md:31`; `docs/OBJECTIVE.md:44-45`);
   the scoring outputs discrete symbols. "Strength" of the primitive pole is not defined beyond
   the + marks (`docs/modules/pas.md:323`).
10. Note b gives no replacement symbol; note e is referenced but not printed; open-ended extreme
    columns are the document's inference (`docs/modules/pas.md:70-73`, `:109-113`).
11. Digit Symbol uses l/m/h on the charts and u/c in the prose (`docs/modules/pas.md:90`,
    `:115-116`, `:206-213`); which symbol set `pas.digit_symbol` stores is not stated.
12. Whether `pas.normal_level` stores the rounded or unrounded NL is not stated; the case studies
    print unrounded values (`docs/modules/pas.md:297-298`).
13. Spelling: "Wine" (`docs/modules/pas.md:55-56`) vs "Winne" (`docs/modules/pas.md:75`, `:262`).
    OBJECTIVE calls the system "Krauskopf–Saunders" (`docs/OBJECTIVE.md:36`); the module names
    Gittinger as developer and Humphrey, Lantz & Saunders for the SRI report
    (`docs/modules/pas.md:8-11`).
14. Couchon: NL29 "is less effective for individual profile analysis" (`docs/modules/pas.md:313-314`);
    NL2001 is not in hand (`docs/modules/pas.md:318`).
15. No scoring for the PASQ or other indirect inputs (`docs/modules/pas.md:248-253`); in-app
    performance tasks are "a later phase" (`docs/OBJECTIVE.md:68-69`).

**Borderline**
16. No formula, weights or range for `borderline.coordinate`, criterion severities, Bollas
    vector, AMPD/ICD-11/CPTSD values or state weights (`docs/modules/borderline.md:182-199`).
17. Most DSM criteria, Bollas constructs and the 24 features have no declared source feed; only
    criterion 4 (via `soir.behavior`) has a named target (`docs/modules/borderline.md:162-176`).
    PAI-BOR items are not available (`docs/modules/borderline.md:146`) and no module administers
    them.
18. `soir.desire_behavior_gap` has no target (`docs/modules/borderline.md:169`). "Against" in
    `pas.regression`, `soir.desire_behavior_gap` and `qcae.contagion_vs_perspective` is not defined
    as a computation.
19. OBJECTIVE says Borderline uses the "QCAE empathy split" (`docs/OBJECTIVE.md:157`); the declared
    feed uses emotion contagion vs perspective taking, not `qcae.split`
    (`docs/modules/borderline.md:172`). OBJECTIVE's input list omits Jyotish
    (`docs/OBJECTIVE.md:156-157`); the feed table includes it (`docs/modules/borderline.md:175-176`).
    "Optional supplementary screeners" (`docs/OBJECTIVE.md:157`) are not specified anywhere.
20. OBJECTIVE lists Bollas constructs as seven (`docs/OBJECTIVE.md:110-122`); the module lists nine
    (adds Catastrophe affinity, Retreat and return) (`docs/modules/borderline.md:27-37`).

**QCAE**
21. Item numbering and key are EMERGE's, not checked against Reniers et al.
    (`docs/modules/qcae.md:208-210`).
22. `qcae.split`: OBJECTIVE says "signed gap between the two totals" (`docs/OBJECTIVE.md:230`);
    the module says each score is first expressed "as a fraction of its own range"
    (`docs/modules/qcae.md:301-303`). The sign direction and the normalisation formula are not
    stated. "Unstable perspective taking" (`docs/OBJECTIVE.md:235`) has no measurement defined.
23. OBJECTIVE lists affective subscales as Contagion, Proximal, Peripheral
    (`docs/OBJECTIVE.md:227-229`); the module orders items Contagion 20-23, Peripheral 24-27,
    Proximal 28-31 (`docs/modules/qcae.md:258-278`). No thresholds or norms are given.

**RAADS-R**
24. 17 normative items on the sheet vs 16 in the paper's text (`docs/modules/raads-r.md:140-144`).
25. Whether a subscale meets its cut point at "≥" is stated only for the total
    (`docs/modules/raads-r.md:177`).
26. Cover-page fields (age, gender, etc.) are listed (`docs/modules/raads-r.md:26-29`) with no
    stated use or profile key.

**SOI-R**
27. Sum vs average is not chosen (`docs/modules/soi-r.md:228`), so output ranges are undefined;
    9-point vs 5-point version is not chosen (`docs/modules/soi-r.md:203`, `:241-243`); norms are
    not reproduced (`docs/modules/soi-r.md:260`).

**Anima / Animus**
28. OBJECTIVE's three axes are Polarity, Carrier, Integration (`docs/OBJECTIVE.md:204-215`); the
    module's three reads are Stage, Polarity, Type (`docs/modules/anima-animus.md:86-92`). The
    Integration axis has no profile key (`docs/modules/anima-animus.md:179-197`).
29. No item bank or scoring exists for the stage spreads or for positive/negative face
    (`docs/modules/anima-animus.md:94-124`; `docs/OBJECTIVE.md:285`). AACS items and norms not in
    hand (`docs/modules/anima-animus.md:140`); SL-TDI proprietary, not in hand (`:165`); AIIA has
    no published instrument (`:174-177`).
30. Neutral band width and polarity sign convention unset (`docs/modules/anima-animus.md:47`;
    `docs/research/anima-animus-routing.md:468-469`). Polarity range follows from AACS (6 items ×
    11 points) but is not stated.
31. Compliance for a non-binary identity: the rule needs "the pole of the gender identity"
    (`docs/modules/anima-animus.md:31`), which non-binary lacks; `compliance` is null only when
    polarity or identity is missing (`:183-184`).
32. `divergent` is defined as compensatory ≠ eros (`docs/modules/anima-animus.md:190-191`); the
    bisexual case has compensatory anima/animus and eros "both" (`:71`) with no divergence shown.
    No threshold on the 0-1 attraction values decides "men", "women", "both" or "none"
    (`:30`, `:41`).
33. OBJECTIVE's operative rule names only the "undetermined" compensatory case
    (`docs/OBJECTIVE.md:183-184`); the module also covers "both" (`docs/modules/anima-animus.md:51-52`).
34. C1 and C2 are "proposed, pending owner ratification" (`docs/modules/anima-animus.md:53-61`;
    `docs/OBJECTIVE.md:185-187`). The research document still opens with "The module currently
    routes by sex" (`docs/research/anima-animus-routing.md:19-20`). Self vs observer basis open
    (`docs/research/anima-animus-routing.md:470-473`). Staging a same-sex eros figure on these
    spreads is an inference (`:474-476`). Sources were read via abstracts / secondary text only
    (`docs/research/anima-animus-routing.md:8-13`, `:479-483`).
