# MatrixConformity — Project Objective

## 1. Mission

MatrixConformity is a multi-instrument personal-dimensionality app. A user takes a set of
psychometric, astrological and depth-psychological assessments. Each result is written to a
single **Universal Profile**, where every instrument keeps its own dimension (axis) and is never
merged into one flat score. The profile is then rendered as a living **soul-image**: texture,
color, shifting color, rhythm and sound. The image sharpens ("gains fidelity") as more
instruments are completed and as they are retaken over time.

> "Multiple effective measurements of personal dimensionality that displays a visual shape,
> rhythm, and write-up based on the inputs." (README)

## 2. Scope: Assessment Modules

Each module has an authoritative document, built from the instrument's original
documentation:

| Module | Authoritative document |
|---|---|
| PAS | [modules/pas.md](modules/pas.md) |
| Jyotish | [modules/jyotish.md](modules/jyotish.md) |
| SOI-R | [modules/soi-r.md](modules/soi-r.md) |
| RAADS-R | [modules/raads-r.md](modules/raads-r.md) |
| Borderline Status | [modules/borderline.md](modules/borderline.md) |
| Anima / Animus | [modules/anima-animus.md](modules/anima-animus.md) |
| Empathy (QCAE) | [modules/qcae.md](modules/qcae.md) |
| Chat Intake | [modules/intake.md](modules/intake.md) |
| Symbol Lexicon | [modules/symbols.md](modules/symbols.md) |

Each module is an independent engine with its own input form, scoring logic, versioned output
schema and write-up generator.

### 2.1 PAS — Personality Assessment System (Primitive / Basic / Contact)

- **Basis:** the Krauskopf–Saunders Personality Assessment System, which reads personality
  structure from the pattern of Wechsler (WAIS) subtest performances. Its SRI International use
  in personnel screening is documented in *Screening and Selection of Personnel: The Personality
  Assessment System (PAS)*, SRI Project 1291, December 1986 (CIA-RDP96-00789R002200010001-6),
  which the user supplied as a source document.
- **Model (John W. Gittinger, per pasf.org/model1.php):** a 9-dimensional,
  interaction-driven model, built from three major dimensions across three developmental
  levels.
  - **Dimensions** are ratio scales, roughly normally distributed, and should not be treated
    as either/or labels:
    - **E-I: Externalizer ↔ Internalizer.** Perceptual and environment-dependent ("out
      there") versus ideational and self-sufficient ("in here").
    - **R-F: Rigid ↔ Flexible.** Narrow, focused, insulated reactivity versus broad,
      sensitive, easily distracted reactivity.
    - **A-U: Acceptable ↔ Unacceptable.** Inherent role-playing adaptability, which governs
      social first impressions.
  - **Levels** are layers laid down over time:
    - **Primitive:** the inherent pattern a person is born with.
    - **Basic:** Primitive plus **Compensation**. These are stable adjustments acquired in
      childhood, up to about age 13–17, toward the opposite pole. They are driven by parental
      and social reward or punishment, are guilt-linked, and carry tension. They are held as
      **suppressed** (partly conscious) or **repressed** (out of awareness).
    - **Contact:** Basic plus **Modification**. This is the later, less stable adult surface,
      and the first layer to break down under stress. A return to the Primitive layer is
      profound regression.
  - **Four trajectories per dimension:** neither Compensation nor Modification; both; only
    Compensation; only Modification. What each outcome means differs by dimension.
- **Output:** for each dimension, the Primitive pole and strength, the Compensation state
  (none, suppressed or repressed), the Modification state, the resulting Contact presentation,
  a PAS shorthand notation string, and a narrative that explains the interactions between
  dimensions. For example, a "relaxed" extravert is an uncompensated E, while a "driven,
  Type-A" extravert is a compensated I.
- **Input:** WAIS-style subtest scaled scores, entered from an existing assessment or gathered
  through in-app performance tasks (a later phase).
- **Knowledgebase:** scrape and index https://www.pasf.org/model1.php and its sibling pages
  (Deriving a PAS profile, Wechsler Scores and the PAS, Interaction of the PAS Dimensions, PAS
  symbol system) into a local reference corpus for the interpretation engine.

### 2.2 Jyotish Reading (Vedic Astrology)

- **Inputs:** birth date, time and place (geocoded to lat/long and timezone).
- **Calculations:**
  - Sidereal chart (Lahiri ayanamsa by default, configurable), lagna, grahas, nakshatras.
  - **Vimshottari Dasha** timeline with three nested levels:
    **Mahadasha → Antardasha → Pratyantardasha**, with start and end dates and the period
    current "now".
  - **Sade Sati:** Saturn's transit through the 12th, 1st and 2nd signs from the natal Moon
    (rising, peak and setting phases), giving past, current and next windows. Optionally
    includes the Dhaiya / Kantaka Shani periods.
- **Engine reference:** **AstroFAIT** (Astrolog 7.80 with Swiss
  Ephemeris; kept as a system module in `modules/astrofait/`, copied from `zabhahs/astrofait`) is the reference for a visual, professional-grade calculator: ephemeris accuracy,
  chart wheels and dasha display. MatrixConformity either calls into it or ports the Swiss
  Ephemeris paths it uses.

### 2.3 SOI-R — Revised Sociosexual Orientation Inventory

- A 9-item instrument (Penke & Asendorpf, 2008).
- **Output:** three facet scores, **Behavior**, **Attitude** and **Desire**, plus the global
  sociosexuality score.

### 2.4 RAADS-R — Ritvo Autism Asperger Diagnostic Scale–Revised

- 80 items, with reverse-scored items handled.
- **Output:** a total (0–240) and four subscales: **Social Relatedness**, **Circumscribed
  Interests**, **Language** and **Sensory-Motor**, each compared with its published threshold.

### 2.5 Borderline Status (Composite, Dimensional)

- **Literature input:** scrape and index the essay *Borderline Desire*
  (Christopher Bollas, 1996, *Int. Forum Psychoanal.* 5:5-9, republished at
  https://porquebollasenglish.wordpress.com/2025/09/25/borderline-desire/) as the conceptual
  frame, alongside established dimensional models such as Kernberg's levels of personality
  organization (neurotic / borderline / psychotic).
- **Bollas constructs to operationalize as sub-dimensions:**
  - **Turbulence as primary object:** emotional turmoil itself is the sought-after object.
    The tendency to escalate ordinary feeling into storm.
  - **Borderline objects:** stimuli on the border of outside and inside, such as a partner, a
    cause, a grievance, an injustice. They can be called up on demand to set off
    self-afflicting turbulence.
  - **"Widening gyre":** rumination and talk that keep circling without a center and flood
    both the self and the listener.
  - **Merger through affliction:** a sense of closeness that is reached by provoking distress
    in the other person.
  - **Fullness ↔ emptiness:** cycling between engulfing turmoil and hollow isolation.
  - **Screen / tertiary objects and the contractual false self:** an affectless defense that
    works through rules, agreements and assurances.
  - **The "vertiginous self":** living on the edge, with catastrophe experienced as enlivening.
  - **Catastrophe affinity:** drawn to disaster and victim work; the "unconsciously devoted
    victim".
  - **Retreat and return:** withdrawal into isolation to recover, then return to the object of
    desire.

  Nine constructs, as `docs/modules/borderline.md` lists them (decisions council,
  `docs/audit/decisions-council/resolution.md` §6; the module document wins; proposed).
- **PAS bridge:** Bollas's turbulence and fragmentation map naturally onto PAS stress
  dynamics, where the Contact layer collapses and repressed Compensation breaks through.
- **Clinical criteria as dimensions** (source: BPD Foundation, *Diagnostic Criteria*,
  https://www.bpdfoundation.org.au/diagnostic-criteria.php). Each criterion becomes its own
  continuous severity axis. The DSM yes/no rule of "5 or more" is still reported, but only as
  one reading of the vector.
  - **DSM-5-TR, the nine BPD criteria:**
    1. frantic avoidance of real or imagined abandonment;
    2. unstable, intense relationships that swing between idealization and devaluation;
    3. identity disturbance;
    4. self-damaging impulsivity in two or more areas;
    5. recurrent suicidal or self-harm behaviour;
    6. affective instability from marked mood reactivity;
    7. chronic emptiness;
    8. inappropriate, intense anger;
    9. transient stress-related paranoia or dissociation.
  - **DSM-5 Alternative Model (Section III):**
    - **Criterion A:** functioning in identity, self-direction, empathy and intimacy.
    - **Criterion B:** maladaptive traits in Negative Affectivity, Antagonism and
      Disinhibition.
  - **ICD-11:** a personality-disorder severity scale built from self-functioning (identity,
    self-worth, accuracy of self-view, self-direction) and interpersonal functioning. The
    **Borderline pattern** is a trait qualifier on top of that severity.
  - **ICD-11 Complex PTSD:** the PTSD core plus three disturbance axes: affect
    dysregulation, negative self-concept (shame, worthlessness) and relational difficulty.
    These axes overlap with BPD and are kept as separate dimensions.
  - **Comorbidity priors for the state vector:**
    - about 50% of women with BPD also meet CPTSD;
    - about 8% of people with CPTSD also meet BPD;
    - about 60% of people with BPD have PTSD.
- **Dimensional network model:** Southward & Cheavens (2018), *Clinical Psychological
  Science*. Three core deficits (emotion dysregulation, interpersonal problems, self-identity
  disturbance) and the centrality of 24 BPD features. See the module document.
- **Method:** this module does not run its own test. It **synthesizes all other modules**
  (PAS levels, SOI-R, RAADS-R, QCAE empathy split, anima/animus stage, optional supplementary screeners) into:
  - a **continuous borderline-status coordinate** rather than a yes/no label, and
  - a **vector of adjacent borderline states**, each weighted by how much it contributes, for
    example anxiety, narcissistic, PTSD / complex-trauma, depressive, dissociative and
    neurodivergent overlap.

### 2.6 Anima / Animus Stage

- **Framework:** Jung's four developmental stages, as elaborated by von Franz in *Man and His
  Symbols*:
  - **Anima:** Eve (instinctual) → Helen (romantic) → Mary (spiritual devotion) → Sophia
    (wisdom).
  - **Animus:** man of physical power → man of action → man of the word → man of meaning.
- **Reads:** stage, polarity (masculine ↔ feminine continuum) and Jungian type (the eight
  type modes). Both stage spreads are scored for every subject.
- **Inputs:** sex at birth, sex now, gender identity, orientation, presentation now (1 very
  masculine … 7 very feminine), and, for homosexual and bisexual subjects, the presentation
  they honestly prefer in a partner.
- **Routing** (research: [research/anima-animus-routing.md](research/anima-animus-routing.md)).
  Rules are tried in order of fidelity and the first that answers gives the operative figure:
  1. preferred partner presentation (masculine → animus, feminine → anima);
  2. own presentation (masculine → anima, feminine → animus);
  3. gender of desired partners (men → animus, women → anima);
  4. gender identity; 5. sex now; 6. sex at birth (the classical rule); 7. otherwise both.

  Every step's answer is stored, and the figure is flagged `divergent` when a later step
  disagrees. Under this order a masculine gay man who seeks a masculine partner has an animus,
  a feminine lesbian who seeks a masculine partner has an animus, and a straight trans woman
  has an animus.
- **Instruments evaluated:**
  - **Anima-Animus Continuum Scale** (Chow & Jeffery, 2018, *Education*). Six items on an
    11-point scale, unidimensional, 86% of variance explained, internal consistency .964.
    Respondents rated someone they were close to, so it is an observer rating. It measures
    masculine ↔ feminine polarity, not developmental stage. Not adopted: the polarity read uses
    the TMF 7-point rating in its place (decisions council §3). The article is in hand: it
    describes the six items (should be, would place themself, looks, feels, does, interests) and
    the continuum (extremely masculine, equally masculine and feminine, extremely feminine), not
    the verbatim wordings or the point numbers (`docs/research/aacs/paper.md`).
  - **Singer-Loomis Type Deployment Inventory** (Singer & Loomis; Moving Boundaries,
    1984–1997). It scores the eight Jungian type modes independently, with no forced choice.
    Arnau, Rosen & Thompson (2000) support its reliability and validity. The least-deployed
    mode gives the inferior function, which Beebe's model ties to the anima/animus. Its item
    set is not in hand.
  - **Archetypal Integration & Individuation Assessment (AIIA).** No published source was
    found for it. It is used here as a design framework: projection → integration, anchored
    on attachment, emotional intelligence and ego development.
- **Synthesis: three axes, one per source.**
  The module document's three reads govern (`docs/modules/anima-animus.md`; decisions council,
  `docs/audit/decisions-council/resolution.md` §6; proposed): **stage**, **polarity** and
  **type**.
  1. **Stage:** the stage spread of each figure, organised by the AIIA frame (projection →
     integration, anchored on attachment style, emotional intelligence and ego-development
     stage). Integration is that frame, not a separate scored axis.
  2. **Polarity:** the TMF 7-point masculine ↔ feminine rating (1 very masculine … 7 very
     feminine; feminine high), self-rated and rated by an observer, not the AACS 11-point
     scale. The self-observer gap is a projection signal.
  3. **Type:** SL-TDI-style independent scores for the eight type modes. The least-deployed
     (inferior) mode is the carrier: the function that carries the anima/animus, and its score
     shows how developed that function is.
- **Output:** the three reads; a stage distribution across the four stages for each figure,
  so the profile can show transitions between stages; and each routing step's figure, the
  operative figure, the step that decided it and the divergence flag.

### 2.7 Empathy: Cognitive vs. Affective (QCAE)

- **Instrument:** the Questionnaire of Cognitive and Affective Empathy (Reniers et al., 2011).
  It has 31 items rated on a 4-point Likert scale, drawn from the IRI, IVE, Empathy Quotient
  and Hogan Empathy Scale. Source: https://emerge.ucsd.edu/r_3punmrvubfwa4xc/
- **Dimensions (separate axes):**
  - **Cognitive Empathy:**
    - **Perspective Taking** (items 1–10)
    - **Online Simulation** (items 11–19)
  - **Affective Empathy:**
    - **Emotion Contagion**
    - **Proximal Responsivity**
    - **Peripheral Responsivity**
- **Derived:** a **cognitive-affective split**, the range-normalised gap
  `(cognitive − 19)/57 − (affective − 12)/36`, −1 to 1, positive when cognitive is higher
  (`docs/modules/qcae.md`; decisions council, `docs/audit/decisions-council/resolution.md` §6;
  proposed). For example:
  - high cognitive with low affective is the narcissistic / antagonistic signature;
  - low cognitive with intact or high affective is the autistic signature, and cross-checks
    the RAADS-R result;
  - high affective contagion with unstable perspective taking is the borderline signature.
- **Feeds:** the Borderline composite (the AMPD empathy and intimacy axes) and the Sound
  channel of the visualizer.

### 2.8 Symbol Lexicon (Alchemical Dictionary)

- **Purpose:** the place where symbols are kept as semantic stores of value. Each symbol holds
  a meaning, its position among other symbols, and the colour, texture, rhythm and sound it
  carries. Modules point to symbols; the visualizer and the write-up read them.
- **Traditions held:** classical alchemy (prima materia, nigredo, albedo, citrinitas, rubedo,
  the operations, the rebis, the stone); Jung's alchemical psychology; *The Chymical Wedding of
  Christian Rosenkreutz*; Dante's *Commedia*; Aczel's *Descartes' Secret Notebook* (2005);
  *Fullmetal Alchemist: Brotherhood* (equivalent exchange and the rest); Netflix *Castlevania*.
- **Connections:** sequences and families inside a tradition, correspondences (`echoes`)
  across traditions, and bindings from profile dimensions to symbols, each marked `sourced` or
  `proposed`.
- **Output:** the readable dictionary, [symbols/dictionary.md](symbols/dictionary.md).
- **Feeds:** every visualizer channel (through the symbol's stored values) and the write-up.

## 3. Universal Profile (Data Model)

- One profile per user, made of **independent dimensions**, one namespace per module:
  `pas.*`, `jyotish.*`, `soir.*`, `raadsr.*`, `borderline.*`, `anima_animus.*`, `qcae.*`, `symbol.*`.
- Every write is an **immutable, timestamped observation**: the instrument, its version, raw
  responses, derived scores and a confidence value. Retakes append; they never overwrite. This
  supports evolution over time.
- **Fidelity metric:** profile resolution grows with module coverage, the number of retakes,
  how consistent the results are with each other, and the confidence of each instrument.

## 4. Visualizer: "Texture of the Soul"

The profile is mapped onto audiovisual parameters. Each dimension drives a distinct channel, so
the image stays readable and does not blur into a single average.

| Channel | Driven by (initial mapping, to be tuned) |
|---|---|
| **Texture / form** (grain, density, symmetry, fractal depth) | PAS levels, RAADS-R Sensory Motor and Circumscribed Interests subscales (RAADS-R has no "structure" subscale) |
| **Base color / palette** | Jyotish: current Mahadasha lord, Moon nakshatra, lagna |
| **Color shifting** (hue drift, blending) | Antardasha and Pratyantardasha transitions, Sade Sati phase |
| **Rhythm** (pulse rate, syncopation, tempo) | SOI-R facets, borderline-status coordinate |
| **Sound** (timbre, harmonic tension, drone vs. motif) | Anima/animus stage, borderline-state vector |
| **Clarity / resolution** | Profile fidelity metric |

Symbols active for the profile (`symbol.active`, section 2.8) add their stored colour, texture,
rhythm, sound and clarity values to these channels, and a sequence of symbols gives a path from
one set of values to the next.

Output modes:

- a live animated canvas (WebGL / Canvas with WebAudio),
- an exportable still image and a short audiovisual loop, and
- a timeline scrubber that replays how the soul-image evolved.

Every visual element links back to the dimension that produced it, through an "explain this
color/sound" view.

## 5. Write-Up

For each module and for the whole profile, the app produces a narrative report. It covers each
dimension's reading, the current dasha and Sade Sati context, the borderline composite with its
contributing weights, and the changes since the last snapshot.

## 6. Development Phases

1. **Foundations:** Universal Profile schema, observation store, module plugin interface.
2. **Deterministic modules:** SOI-R, RAADS-R, Jyotish (dashas and Sade Sati via the AstroFAIT /
   Swiss Ephemeris reference).
3. **Knowledgebase:** scrape and index the PASF model pages, the *Borderline Desire* essay and
   anima/animus literature.
4. **Interpretive modules:** PAS levels, anima/animus item bank.
5. **Composite:** Borderline Status synthesis.
6. **Visualizer v1:** color, texture and rhythm. **v2:** sound and the evolution timeline.
7. **Write-up engine** and exports.

## 7. Source Materials

- *Screening and Selection of Personnel: The Personality Assessment System (PAS)*, SRI
  International, 1986. CIA-RDP96-00789R002200010001-6.
- PAS Foundation, "PAS Overview – Description of Model" (Gittinger): https://www.pasf.org/model1.php
- Bollas, C. (1996). *Borderline Desire*. Int. Forum Psychoanal., 5:5-9: https://porquebollasenglish.wordpress.com/2025/09/25/borderline-desire/
- BPD Foundation Australia, *Diagnostic Criteria* (DSM-5-TR, ICD-11, CPTSD): https://www.bpdfoundation.org.au/diagnostic-criteria.php
- Southward & Cheavens (2018), BPD feature network: https://doi.org/10.1177/2167702618769560 (free copy: PMC6402351)
- Chow, P. & Jeffery, M. (2018). *The Reliability and Validity of the Anima-Animus Continuum Scale*. Education. https://eric.ed.gov/?id=EJ1171602
- Singer-Loomis Type Deployment Inventory (Buros listing): https://marketplace.unl.edu/buros/singer-loomis-type-deployment-inventory.html
- QCAE, Reniers et al. (2011), via EMERGE: https://emerge.ucsd.edu/r_3punmrvubfwa4xc/
- AstroFAIT: `zabhahs/astrofait` (Astrolog 7.80 + Swiss Ephemeris), origin of the copy kept as a system module at `modules/astrofait/`
