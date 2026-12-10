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

Each module is an independent engine with its own input form, scoring logic, versioned output
schema and write-up generator.

### 2.1 PAS — Personality Assessment System (Primitive / Basic / Contact)

- **Basis:** the Krauskopf–Saunders Personality Assessment System, which reads personality
  structure from the pattern of Wechsler (WAIS) subtest performances. Its SRI International use
  in personnel screening is documented in *Screening and Selection of Personnel: The Personality
  Assessment System (PAS)*, SRI Project 1291, December 1986 (CIA-RDP96-00789R002200010001-6),
  which the user supplied as a source document.
- **Output:** placement on the three PAS levels:
  - **Primitive level:** the most basic orientation (externalizer ↔ internalizer).
  - **Basic level:** regulation of adaptation (regulated ↔ flexible).
  - **Contact level:** mode of engagement with the social world (role-uniform ↔ role-adaptive).
  - The combined type code, plus a narrative interpretation.
- **Input:** WAIS-style subtest scaled scores, entered from an existing assessment or gathered
  through in-app performance tasks (a later phase).
- **Knowledgebase:** scrape and index https://www.pasf.org/model1.php and related PASF
  literature into a local reference corpus for the interpretation engine.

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
- **Engine reference:** **AstroFAIT** (`zabhahs/astrofait`, Astrolog 7.80 with Swiss
  Ephemeris) is the reference for a visual, professional-grade calculator: ephemeris accuracy,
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
  (https://porquebollasenglish.wordpress.com/2025/09/25/borderline-desire/) as a conceptual
  frame, alongside established dimensional models such as Kernberg's levels of personality
  organization (neurotic / borderline / psychotic).
- **Method:** this module does not run its own test. It **synthesizes all other modules**
  (PAS levels, SOI-R, RAADS-R, anima/animus stage, optional supplementary screeners) into:
  - a **continuous borderline-status coordinate** rather than a yes/no label, and
  - a **vector of adjacent borderline states**, each weighted by how much it contributes, for
    example anxiety, narcissistic, PTSD / complex-trauma, depressive, dissociative and
    neurodivergent overlap.
- The weighting must be explicit and inspectable, so the user can see why they landed where
  they did.

### 2.6 Anima / Animus Stage

- **Framework:** Jung's four developmental stages, as elaborated by von Franz in *Man and His
  Symbols*:
  - **Anima:** Eve (instinctual) → Helen (romantic) → Mary (spiritual devotion) → Sophia
    (wisdom).
  - **Animus:** physical power → initiative and action → the word (meaning, profession) →
    spiritual meaning and guidance.
- **Task:** research and scrape the existing questionnaires for this. No widely validated
  instrument is known, so the likely outcome is a custom item bank (forced-choice and
  image-association items) built from the literature and labeled *exploratory*.
- **Output:** a stage distribution, not just a single stage, so the profile can show
  transitions between stages.

## 3. Universal Profile (Data Model)

- One profile per user, made of **independent dimensions**, one namespace per module:
  `pas.*`, `jyotish.*`, `soir.*`, `raadsr.*`, `borderline.*`, `anima_animus.*`.
- Every write is an **immutable, timestamped observation**: the instrument, its version, raw
  responses, derived scores and a confidence value. Retakes append; they never overwrite. This
  supports evolution over time.
- **Fidelity metric:** profile resolution grows with module coverage, the number of retakes,
  how consistent the results are with each other, and the confidence of each instrument.
- Dimensions are linked only through explicit derived views (such as the Borderline composite),
  never by mixing raw data.

## 4. Visualizer: "Texture of the Soul"

The profile is mapped onto audiovisual parameters. Each dimension drives a distinct channel, so
the image stays readable and does not blur into a single average.

| Channel | Driven by (initial mapping, to be tuned) |
|---|---|
| **Texture / form** (grain, density, symmetry, fractal depth) | PAS levels, RAADS-R sensory and structure subscales |
| **Base color / palette** | Jyotish: current Mahadasha lord, Moon nakshatra, lagna |
| **Color shifting** (hue drift, blending) | Antardasha and Pratyantardasha transitions, Sade Sati phase |
| **Rhythm** (pulse rate, syncopation, tempo) | SOI-R facets, borderline-status coordinate |
| **Sound** (timbre, harmonic tension, drone vs. motif) | Anima/animus stage, borderline-state vector |
| **Clarity / resolution** | Profile fidelity metric |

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

## 6. Guardrails

- **Self-assessment only.** Profiles are created by, and for, the consenting person being
  assessed. The app must not profile third parties from their messages, chats or other indirect
  data.
- **Not a diagnosis.** RAADS-R, the Borderline composite and the related states are
  screening and self-reflection outputs, not clinical diagnoses. Results above threshold point
  the user to a qualified professional.
- **Privacy.** Profile data is sensitive (psychological, sexual and birth data). It is stored
  encrypted, can be exported by the user, and can be deleted.
- **Licensing.** Check the reproduction terms of every instrument's items before they are
  embedded in the app.

## 7. Development Phases

1. **Foundations:** Universal Profile schema, observation store, module plugin interface.
2. **Deterministic modules:** SOI-R, RAADS-R, Jyotish (dashas and Sade Sati via the AstroFAIT /
   Swiss Ephemeris reference).
3. **Knowledgebase:** scrape and index the PASF model pages, the *Borderline Desire* essay and
   anima/animus literature.
4. **Interpretive modules:** PAS levels, anima/animus item bank.
5. **Composite:** Borderline Status synthesis.
6. **Visualizer v1:** color, texture and rhythm. **v2:** sound and the evolution timeline.
7. **Write-up engine** and exports.

## 8. Source Materials

- *Screening and Selection of Personnel: The Personality Assessment System (PAS)*, SRI
  International, 1986. CIA-RDP96-00789R002200010001-6.
- PAS Foundation model page: https://www.pasf.org/model1.php
- *Borderline Desire*: https://porquebollasenglish.wordpress.com/2025/09/25/borderline-desire/
- AstroFAIT: `zabhahs/astrofait` (Astrolog 7.80 + Swiss Ephemeris)
