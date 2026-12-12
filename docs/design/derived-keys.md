# Why so many derived keys when we ask hundreds of questions

Internal document for the owner. It answers the first question of the eighteenth statement: "why
we have so many derived keys when we directly ask at least 250 questions". The counts come from the
committed axis registry (`git show HEAD:modules/profile/uprofile/registry/axes.json`, 288 keys), the
exam definitions (`modules/exams/defs/*.json`) and the scorers as committed. Every key is placed
in exactly one category below. For the nineteenth statement, every key also carries where it is
made and who reads it, and the section "What can be reduced" goes through every key made from
other values. The full list is in the appendix.

## The answer in short

A person who takes every exam answers between **393 and 398 scored questions**. Those answers do
not each become a key. They are added up into the published scores of each questionnaire, and that
gives **107 keys straight from answers** (101 if the six "About you" fields are left out). On top of
these sit **71 keys computed from other keys**. Of those 71, **70 add nothing new**: they are
totals of totals, the same answers read again under a second diagnostic heading, copies of another
module's value, signs and bands cut from a longitude, rankings, differences and routing results.
The other 110 keys are not derived from answers at all: 32 come from the birth chart, 25 are
counts of the person's writing, 33 are bookkeeping and quality figures, and 20 have nothing that
produces them. The derived keys are many because the system keeps each questionnaire's own
published scoring tree, and for Borderline several trees at once over the same answers, instead of
scoring the questions onto axes of its own.

Measured against the nineteenth statement: a person holds at most **268** values today, of which
**103** are the essence (answers and their direct sums). Of the 75 values made from other values,
**35** can be removed outright (they restate what is there and nothing reads them), **34** can be
worked out at the passage where they are read instead of being stored, and **6** stay. Made fully,
that leaves **199** values per person.

## The numbers

### Questions actually put to a person

The 11 exam definitions hold **465 items**. Not all of them are questions a person answers:

| Items | Why they are not answered by the person, or not scored |
| --- | --- |
| 12 | RAADS-R cover fields (name, address, phone, date, age, gender, marital status and so on). No scorer reads them. Age and gender are filled from "About you". |
| 11 | `pas_wechsler`: a test form and 10 Wechsler subtest scores. These are the results of a test given by a clinician and entered, not questions. |
| 6 | Anima/Animus observer form: answered by another person about the subject. |
| 36 | PASQB: 72 items, but only the 36 written for the person's own pole on each dimension are shown (`show_if`). |
| 3 | PASQB pole choices: filled in from the PAS primitive reading when one exists, asked only when none does. |
| 2 | Anima/Animus sex at birth and gender identity: filled from "About you". |
| 2 (sometimes) | Anima/Animus `sex_now` is not asked once the identity is man or woman; `partner_presentation` is asked only when the orientation is homosexual or bisexual. |

That leaves, for one person taking everything:

| Exam | Questions answered |
| --- | --- |
| QCAE | 31 |
| RAADS-R | 80 |
| SOI-R | 9 |
| AACS | 6 |
| PASQ | 70 |
| PASQB | 36, plus up to 3 pole choices |
| Anima/Animus | 38 (6 self polarity, 32 stage), plus 2 to 4 routing questions |
| Type modes | 24 |
| Borderline–PAS supplement (`borderline_pas`) | 73 (DSM 18, ICD-11 4, Bollas 18, perspective under arousal 6, PAS supplements 27) |
| PAI-BOR | 24 |
| **Total** | **393 to 398** |

Plus the six "About you" fields: birth date, time, time uncertainty, place, sex at birth, gender
identity. Your "at least 250" is right; the full set is close to 400.

### Where the 288 keys come from

| Category | How the key comes to exist | Keys |
| --- | --- | --- |
| (a) | One answer, passed through | 34 |
| (b) | A sum or mean of several answers | 73 |
| | **Straight from answers, (a) + (b)** | **107** |
| (c) | A total of other totals | 9 |
| (d) | A difference between two other keys | 3 |
| (e) | A count of other keys over a line | 4 |
| (f) | The same answers read again under another framework | 13 |
| (g) | A number cut into bands (a category) | 6 |
| (h) | A ranking of other keys | 3 |
| (i) | A lookup or routing result from other answers or keys | 18 |
| (j) | A copy of another module's value | 15 |
| | **Computed from other keys, (c) to (j)** | **71** |
| (k) | Computed from the birth moment by a chart engine | 32 |
| (l) | Statistics of the person's writing | 25 |
| (m) | Bookkeeping, configuration or data quality | 33 |
| (n) | Listed, but nothing produces it | 20 |
| | **Total** | **288** |

What the 107 answer-based keys are made of:

- **(a) 34 single answers.** The 24 PAI-BOR items, each kept as its own key
  (`borderline.features.1`–`24`, the item scaled to 0–1); 4 Anima/Animus routing answers (sex now,
  orientation, own presentation, partner presentation); 6 "About you" fields.
- **(b) 73 sums and means.** For example: QCAE perspective taking (10 answers), online simulation
  (9), emotion contagion, peripheral and proximal responsivity (4 each); RAADS-R social relatedness
  (39), circumscribed interests (14), language (7), sensory-motor (20); SOI-R behaviour, attitude
  and desire (3 each); AACS (6); the 9 DSM criteria (2 answers each); the 9 Bollas constructs
  (2 each); the 8 type modes (3 each); the 8 Anima/Animus stage shares (3 each, divided by the sum
  over the four stages); TMF self and observer polarity (6 each); the 4 PAI-BOR subscales (6 each);
  the PAS readings (20 PASQ answers per primitive, 12 PASQB answers per compensation, 4 pasqc
  answers per modification, 4 pasqbs answers per compensation state, 3 for contact stability; or
  the 10 Wechsler scores).

Taken with the counts above: about 398 answers go into 107 keys. The step from questions to keys
is a strong **compression**, not an expansion. Most individual answers are not keys at all; only
the 24 PAI-BOR items, the 4 routing answers and the "About you" fields survive one by one.

Two corrections bring the 107 down to the number of distinct psychological values:

- The 6 "About you" fields are not psychological values: 101 remain.
- The 4 PAI-BOR subscales are sums of six PAI-BOR items each, and those items are already keys
  (`borderline.features.*`). They can be recomputed exactly from them: 97 remain.

**97** is the same count `dimensionality.md` and `axes.md` give for the measured psychological
core. Because each figure's four stage shares add up to 1, **95** of them are free.

### The 71 keys computed from other keys, largest reason first

**(i) Lookups and routing: 18.** A rule or a table turns answers already stored into a label.

- The Anima/Animus routing: six steps, each reading one or two stored answers ("if the person's
  identity is man, the figure is anima"), then which figure counts, which step decided, and whether
  the steps disagree (`figure.step.1`–`6`, `figure.operative`, `figure.basis`).
- The birth place turned into a map point, a GeoNames id and a time zone, and the birth time turned
  into universal time and an offset (6 `subject.birth.*` keys).
- The Babylonian omens and the "land" of an eclipse month, looked up in their tables; the active
  symbols and the fired insights.

**(j) Copies of another module's value: 15.**

- The 13 Borderline feed values (`borderline.feeds.*.value`): what Borderline read from PAS,
  SOI-R, RAADS-R, QCAE, Anima/Animus and Jyotish, stored a second time under Borderline. For
  example, `borderline.feeds.soir.behavior.value` is `soir.behavior`. One of them,
  `pas.regression`, copies a PAS value that no key produces.
- Sex at birth and gender identity, copied into the Anima/Animus inputs from "About you".

**(f) The same answers read again under another framework: 13.** The answers are asked once and then
scored under a second heading.

- 7 of the 9 ICD-11 borderline pattern descriptors are the DSM criteria under their ICD-11 name:
  `borderline.icd11.pattern.1` is `borderline.dsm.1`, and so on for 2, 3, 5, 6, 7 and 8.
- "Empathy" and "intimacy" in the DSM-5 alternative model (AMPD) are, in the app, the QCAE
  emotion-contagion and perspective-taking scores turned into one signature.
- "Autistic overlap" under Borderline is the RAADS-R social and sensory-motor scores against their
  cut points; "sexual avoidance" is the SOI-R gap between behaviour and desire, the part below
  zero.
- Ketu's position is Rahu's plus 180 degrees; the PAS formula is the Normal Level and the nine PAS
  readings written as one string.

**(c) Totals of totals: 9.** Each questionnaire's published scoring tree adds its subscales into
larger scores.

- QCAE: perspective taking + online simulation = cognitive empathy; the three affective subscales
  = affective empathy; cognitive + affective = total empathy.
- RAADS-R total (the four subscales), SOI-R global (the mean of behaviour, attitude and desire),
  PAI-BOR total (the four subscales), Bollas total, ICD-11 pattern score (the mean of the nine
  descriptors).
- The Borderline coordinate: a fixed-weight mean of the DSM mean, the weighted PAI-BOR features,
  the AMPD mean, the ICD-11 severity, the Bollas mean and the mean of the feed signals.

**(g) A number cut into bands: 6.**

- The Jyotish rising sign, Moon sign and birth nakshatra are the Ascendant's and the Moon's
  longitudes cut into 30-degree and 13°20′ slices; the Babylonian Sun and Moon signs likewise.
- The self-harm flag: either of the two DSM self-harm answers at "Rarely" or above.

**(e) Counts over a line: 4.** How many DSM criteria are at 0.5 or above; how many ICD-11
descriptors are; whether any routing step disagrees with the chosen figure, and which ones.

**(d) Differences: 3.** Cognitive minus affective empathy (`qcae.split`); SOI-R behaviour minus
desire; self-rated minus observer-rated masculine–feminine polarity.

**(h) Rankings: 3.** The dominant, auxiliary and inferior type mode: the eight mode scores in order.

### Which of them add nothing new

Of the 71 keys computed from other keys, **70 are pure restatements**: every one of them can be
rebuilt from the keys it is made from, and some lose information on the way (a band keeps less than
the longitude; "sexual avoidance" keeps only one side of the SOI-R gap).

**One adds something:** `borderline.flags.self_harm_positive`. It looks at the higher of the two
self-harm answers. `borderline.dsm.5` keeps only their mean, which cannot tell "4 and 0" from
"2 and 2", so the flag cannot be rebuilt from the DSM key.

Outside the derived group, a few more keys repeat values that are already present, though they are
counted in their own categories above:

- The 5 PAI-BOR sums (4 subscales and the total) can be rebuilt from the 24 PAI-BOR item keys.
- 5 writing statistics can be rebuilt from other writing statistics: mean words per entry (words ÷
  entries), the journal span, the first and last entry in local time (given the zone), and the chat span.
- `consistency.count` is the length of `consistency.divergences`.
- When both chart engines run, the 7 Babylonian planet positions are the same bodies at the same
  moment as Jyotish's, measured in a different sidereal frame. When only the birth date is known,
  Jyotish does not run and the Babylonian positions are the only ones. The code does not record the
  size of the offset between the two frames, so this document does not state it.

## What this says about the design

- **The scorers follow each questionnaire's published scoring tree.** QCAE's 31 answers give five
  subscales, then two branches, then a total; RAADS-R gives four subscales and a total; SOI-R three
  facets and a global score; PAI-BOR four subscales and a total. Every level of each tree is
  registered as a key. That accounts for most of the totals of totals.
- **Borderline is read under several frameworks at once.** The 18 DSM answers are scored as DSM
  criteria and then, for 7 of the 9, again as ICD-11 descriptors; QCAE, RAADS-R and SOI-R scores
  are read again as AMPD axes and related states; the 18 Bollas answers give their own constructs;
  then a coordinate mixes them. Borderline holds 109 of
  the 288 keys. Of those, 48 come from answers, 17 have no producer (their instruments are not
  asked), 13 are feed states (bookkeeping), and 31 are computed from other keys: 13 feed copies,
  11 re-reads under another framework, 4 totals, 2 counts and 1 band.
- **The routing and the copies come from modules that each want their own inputs.** Anima/Animus
  copies the "About you" fields into its own namespace and records every step of its routing;
  Borderline copies the values it reads from six modules.
- **The system has no axes of its own.** No key is "this person's position on a scale the system
  defines", built from questions picked across instruments. Every psychological key is a node in
  one published instrument's tree or a re-reading of one. The questions are never scored onto shared
  axes; the axes are the instruments' subscales.
- **What is really measured is about 97 values (95 free)**, plus three birth numbers (moment,
  latitude, longitude) behind the 32 chart keys, and the writing counts. The other keys are the
  trees' upper levels, copies, labels, bookkeeping and empty slots.

## Where each key is made, and who reads it (statement 19)

Statement 19 asks to keep each sphere's original essence (the person's answers and what they
directly say), to reduce values made from other values inside one sphere, and to make a new value
only where data passes from one sphere to another and has to meet other data. For that, every key
in the appendix carries two more facts:

- **Made where.** (i) inside one sphere, from that sphere's own answers or readings alone; or
  (ii) at a passage between spheres, where it takes another module's data. Stations are those of
  `modules/structure/tree.json` and of the registry's `modules` list.
- **Read by.** Who reads the key downstream at the committed snapshot: insight rule ids, write-up
  template ids, symbol binding ids, visualizer map names and code files.

### Made where: 236 inside a sphere, 52 at a passage

| Passage | Keys | What they are |
| --- | --- | --- |
| Tiferet: Borderline meets other modules | 32 | the coordinate; `borderline.dsm.4` (the two DSM answers blended 0.8 / 0.2 with the SOI-R sex-area signal); AMPD empathy and intimacy (the QCAE signature); autistic overlap (RAADS-R); sexual avoidance (SOI-R); the 13 feed values and 13 feed states |
| Da'at: the consistency check | 14 | all `consistency.*` keys: pairs of answers across exams |
| Malkhut: insights | 3 | `insights.active`, `insights.unlock`, `insights.blocked` |
| The letters: symbols | 1 | `symbol.active` |
| Keter to Yesod | 2 | sex at birth and gender identity copied into `anima_animus.input.*` |

Notes on this split:

- Of the 52 passage keys, only **3 are new values made where data meets other data**: the Borderline
  coordinate, `insights.active` and `symbol.active`. `borderline.dsm.4` is a fourth case of real
  meeting, but it is stored under a DSM heading as if it were an answer score; the pure DSM criterion
  4 (the two answers alone) is not stored as a key, only in the take's side block (`dcs_only`).
- The other passage keys meet nothing at the passage. The 15 copies (13 feed values, 2 Anima/Animus
  inputs) carry a value across unchanged. AMPD empathy and intimacy, autistic overlap and sexual
  avoidance take one other module's value and relabel it; they meet no Borderline answer, because
  the instruments that would (LPFS-BF, the screeners) are not asked. The 13 feed states and the 14
  consistency keys and 2 of the insights keys are bookkeeping about the passage.
- The Yesod gather (`modules/descent/gather.py`) makes no registered key. It stamps each key with its
  station and route and raises `borderline.flags.self_harm_positive` through its gates. Fidelity
  and clarity have a station (Da'at) but no key in the 288.
- The birth-place lookups (`subject.birth.lat`, `lon`, `tz`, `geonameid`, `utc`, `utc_offset`,
  `offset_source`, `time_check`) are counted as inside Keter: they meet outside reference data (the
  gazetteer, the time-zone database), not another module.
- The chart keys are counted as inside Chokhmah: the engines' reading of the birth moment, which is
  that sphere's own input. The dasha and Sade Sati keys also use the as-of date.

### Who reads them

- **169 keys** are named exactly by at least one reader. **45 more** are reached only by a pattern
  such as `borderline.states.*`, `jyotish.positions.*` or `"borderline.dsm.%d"` in code. **74** are
  read by nothing in the scanned paths.
- How this was counted: a script over every file at HEAD in `modules/insights/rules`,
  `modules/visualizer/maps`, `modules/visualizer/resolver`, `modules/writeup`, `modules/borderline`,
  `modules/descent`, `server`, `ui/prototype/js` and `modules/symbols/lexicon` (the symbol bindings
  read keys too, so they were added). A match is the full key, not followed by a letter or digit, so
  `borderline.features.1` does not count `borderline.features.10`. Tests are skipped.
  `ui/prototype/js/data.js` is skipped: it is generated sample data, not a reader. Borderline's own
  mentions of `borderline.*` and the server's own mentions of `subject.*` are where those keys are
  written, so they are not counted as readers. Script:
  `/tmp/claude-0/s/459751242621/scratchpad/polar/scripts/readers.py`.
- Limits: a pattern reader may in fact test only one member. For example `borderline.ampd.*` in the
  forms map, the alchemy lexicon and an insight rule's basis tests only Antagonism, and the clarity
  map's `qcae.*` reads score ranges from the scorer, not values. Those cases were checked by hand
  for the keys in the reduction table below; the appendix shows the pattern readers as found. The
  chart engines receive the birth data from `server/examrunner/pipeline.py` as command arguments
  (`--local`, `--tz`, `--lat`, `--lon`), not by key name.

## What can be reduced

One row for every key made from other values: categories (c) to (j), and the 4 PAI-BOR subscales,
which are sums of six PAI-BOR item keys that are already stored. 75 rows. The three outcomes:

- **REMOVE**: it restates what is already there and nothing reads it.
- **MOVE TO THE PASSAGE**: something downstream reads it, so it can be worked out there, at the
  moment of transformation, from the essence, and need not be stored in the sphere. The reader and
  the passage are named.
- **KEEP**: it is itself made at a passage where data meets other data, or removing it loses
  information.

| Outcome | Keys |
| --- | --- |
| REMOVE | 35 |
| MOVE TO THE PASSAGE | 34 |
| KEEP | 6 |
| **Total** | **75** |

The 6 kept: the Borderline coordinate, `insights.active` and `symbol.active` (made at a passage);
`borderline.flags.self_harm_positive` (it holds the higher of the two self-harm answers, which the
DSM mean hides); `subject.birth.lat` and `lon` (see the doubtful cases below).

What the 35 removals are: the 13 copied Borderline feed values less the 2 that something reads
(11); the 7 ICD-11 descriptors that are DSM criteria under another name, the ICD-11 count and the
ICD-11 mean (9); the PAI-BOR total and its 4 subscales (5); the QCAE total and the Bollas mean (2);
AMPD empathy and intimacy (2); sexual avoidance (1); the 2 copied Anima/Animus inputs (2); the
GeoNames id, universal time and UTC offset (3).

What the 34 moves are, by passage: almost all to **Malkhut** (insights, write-up, scene maps): the
QCAE cognitive, affective and split, the RAADS-R total, the SOI-R global, the DSM count, the type
ranking, the anima/animus routing steps and their outcome, the Jyotish and Babylonian signs, Ketu,
the PAS formula, the Babylonian omens and eclipse land, autistic overlap, and the 2 read feed
values. Three are also read at the **Tiferet** passage by Borderline: the SOI-R behaviour–desire
gap, the self–observer polarity gap and the operative figure. The birth time zone moves to the
**Keter to Chokhmah** passage, where the engines are called.

### The totals

| | Values |
| --- | --- |
| Keys registered | 288 |
| Produced by nothing (empty slots for instruments not asked, and 3 chat fields no code writes) | 20 |
| **Values a person holds today**, at most (someone who takes everything and gives chat and journal) | **268** |
| of which the essence: answers and their direct sums (34 single answers + 73 sums, less the 4 PAI-BOR subscales that re-sum stored items) | **103** |
| of which the spheres' first readings of other given material: chart positions and periods (32), writing statistics (25) | 57 |
| of which bookkeeping and quality (feed states, consistency, insight bookkeeping, input level, birth-time checks, export coverage) | 33 |
| of which made from other values (the reduction table) | 75 |
| **Values held if every reduction in the table is made** (268 − 35 removed − 34 moved) | **199** |

199 = 103 essence + 57 first readings + 33 bookkeeping + 6 kept.

Further reductions outside the table, not counted in the 199: 5 writing statistics restate other
writing statistics (mean words per entry, the journal span, first and last entry in local time, the
chat span) and `consistency.count` is the length of `consistency.divergences`. With them, 193. The
20 empty slots can also leave the registry; that changes no value a person holds.

### Where "possible" is doubtful

- **`subject.birth.lat`, `lon` (KEEP) and `geonameid` (REMOVE).** The server accepts a place as a
  GeoNames id, a search text or a name with a point. Which of these the person gave is not kept as a
  separate answer, so the point is treated as the essence and the id as a restatement. If the owner
  regards the chosen gazetteer entry as the answer, the id is the essence and the point a lookup.
- **`subject.birth.tz` (MOVE).** It is a lookup from the point, but its result depends on the
  time-zone provider and its version. Working it out at the passage could give a different zone
  later than the one the birth time was read in.
- **`subject.birth.utc`, `utc_offset` (REMOVE).** Nothing reads them, but they fix the birth moment
  as it was read on the day; recomputed later from date, time and zone, a changed time-zone database
  could give another moment. `offset_source` and `time_check` record how it was read.
- **`anima_animus.figure.operative` (MOVE).** It is read at Tiferet (Borderline's feeds) and by 30 readers at
  Malkhut (10 insight rules, 9 symbol bindings, 4 templates, 3 maps, resolver code, the prototype UI). Moving it means the same routing is worked out at each, or once at the first passage that
  needs it (Tiferet). The code does not say which the owner would prefer.
- **`babylonian.omens` (MOVE).** The omen matches are the Babylonian reading's own content in the
  module's documentation, though they are a table lookup over positions already stored.
- **`borderline.feeds.pas.regression.value` (MOVE).** No PAS key produces the regression value, so
  there is no original to read; what is stored is the feed's fixed setting or nothing.
- **`raadsr.total` (MOVE).** It restates the four subscales, but it is the score the published cut
  point is set on; whether that makes it essence is a judgement, not a fact in the code.
- **`borderline.dsm.4` (not in the table, counted as essence).** As stored it is a passage blend,
  not the person's two answers; the pure criterion is only in the take's side block.
- **The PAI-BOR feature keys without PAI-BOR.** When PAI-BOR is not taken, four of
  `borderline.features.*` are filled from DCS and Bollas answers, which are already in other keys;
  they are then copies, not answers. The count above treats them as answers.
- **The three "pattern only" readers checked by hand** (AMPD, Bollas, states) were read from the
  files; a reader built at run time from a pattern the scan does not know would not be seen.

The full reduction table follows.

| Key | Plain name | Category | Made where | Decision | Reader and passage, or reason |
| --- | --- | --- | --- | --- | --- |
| `jyotish.lagna` | Lagna: sign rising at birth | (g) banding | (i) Chokhmah | **MOVE** | Malkhut (clarity, familiar, metals, skybox, forms maps; sky.py, metal.py; templates TIME-CHART and others; symbol bindings): the sign and nakshatra are already fields of the stored position |
| `jyotish.moon_sign` | Moon sign | (g) banding | (i) Chokhmah | **MOVE** | Malkhut (clarity, familiar, metals, skybox, forms maps; sky.py, metal.py; templates TIME-CHART and others; symbol bindings): the sign and nakshatra are already fields of the stored position |
| `jyotish.janma_nakshatra` | Birth nakshatra (Moon's lunar mansion) | (g) banding | (i) Chokhmah | **MOVE** | Malkhut (clarity, familiar, metals, skybox, forms maps; sky.py, metal.py; templates TIME-CHART and others; symbol bindings): the sign and nakshatra are already fields of the stored position |
| `jyotish.positions.KetuMean` | Ketu (mean node + 180°): sidereal longitude (sign, nakshatra, pada, retrograde) | (f) same answers, another heading | (i) Chokhmah | **MOVE** | Malkhut (metals and skybox maps): Rahu mean + 180 degrees |
| `babylonian.sun_sign` | Babylonian Sun sign | (g) banding | (i) Chokhmah | **MOVE** | Malkhut (familiar and skybox maps, sky.py; rules and templates BAB-OMEN-SIGN-*): the sign is already a field of the stored position |
| `babylonian.moon_sign` | Babylonian Moon sign | (g) banding | (i) Chokhmah | **MOVE** | Malkhut (familiar and skybox maps, sky.py; rules and templates BAB-OMEN-SIGN-*): the sign is already a field of the stored position |
| `babylonian.eclipse.land` | Land the eclipse month concerns | (i) lookup / routing | (i) Chokhmah | **MOVE** | Malkhut (rule BAB-ECLIPSE, template BAB-WU-ECLIPSE): a table entry for the eclipse month |
| `babylonian.omens` | Omens whose protasis the birth sky meets | (i) lookup / routing | (i) Chokhmah | **MOVE** | Malkhut (rules BAB-OMEN-*, templates BAB-WU-OMEN*): omens.json entries matched against the stored sky |
| `pas.formula` | PAS formula string, e.g. 15.1(EccF+ucAcc+) | (f) same answers, another heading | (i) Binah | **MOVE** | Malkhut (template PAS-CHANGE, the prototype UI): the ten PAS values written as one string |
| `qcae.cognitive` | Cognitive empathy | (c) total of totals | (i) Chesed | **MOVE** | Malkhut (insights rules, write-up, motion map) adds the QCAE subscales there |
| `qcae.affective` | Affective empathy | (c) total of totals | (i) Chesed | **MOVE** | Malkhut (insights rules, write-up, motion map) adds the QCAE subscales there |
| `qcae.total` | Total empathy | (c) total of totals | (i) Chesed | **REMOVE** | nothing reads it (the clarity map's `qcae.*` reads score ranges, not values) |
| `qcae.split` | Cognitive minus affective (each as share of its range) | (d) difference | (i) Chesed | **MOVE** | Malkhut (forms map, rule QCAE-SPLIT-COG, templates QCAE-BAL, WHOLE-QCAE) |
| `raadsr.total` | Autistic traits: total | (c) total of totals | (i) Gevurah | **MOVE** | Malkhut (rules RAADSR-*, templates, forms map) adds the four subscales; the published cut point applies to the sum |
| `soir.global` | Sociosexual orientation, global | (c) total of totals | (i) Netzach | **MOVE** | Malkhut (motion map, template SOIR-GLOBAL) takes the mean of the three facets |
| `soir.desire_behavior_gap` | Behaviour minus desire | (d) difference | (i) Netzach | **MOVE** | Tiferet (Borderline feeds.py, ruling_adapter.json) and Malkhut (rules SOIR-BEHAVIOR-OVER-DESIRE, X-BEHAVIOR-AHEAD-*, clarity and forms maps): behaviour minus desire, worked out where read |
| `anima_animus.input.sex_at_birth` | Sex at birth (copy of subject.sex_at_birth) | (j) copy from another module | (ii) Keter to Yesod: copied from subject.* | **REMOVE** | nothing downstream reads the copy; the scorer can read subject.* directly |
| `anima_animus.input.gender_identity` | Gender identity (copy of subject.gender_identity) | (j) copy from another module | (ii) Keter to Yesod: copied from subject.* | **REMOVE** | nothing downstream reads the copy; the scorer can read subject.* directly |
| `anima_animus.figure.step.1` | Routing step 1's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 1 applied to stored answers |
| `anima_animus.figure.step.2` | Routing step 2's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 2 applied to stored answers |
| `anima_animus.figure.step.3` | Routing step 3's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 3 applied to stored answers |
| `anima_animus.figure.step.4` | Routing step 4's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 4 applied to stored answers |
| `anima_animus.figure.step.5` | Routing step 5's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 5 applied to stored answers |
| `anima_animus.figure.step.6` | Routing step 6's figure | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, familiar.py): routing rule 6 applied to stored answers |
| `anima_animus.figure.operative` | Operative figure (anima / animus / both) | (i) lookup / routing | (i) Yesod | **MOVE** | Tiferet (Borderline feeds.py) and Malkhut (forms, motion, familiar maps; 10 insight rules; 9 symbol bindings; 4 templates): the first routing step that answers |
| `anima_animus.figure.basis` | Which routing step decided | (i) lookup / routing | (i) Yesod | **MOVE** | Malkhut (familiar map, rule AA-DIVERGENT, template AA-FIGURE) |
| `anima_animus.figure.divergent` | Some step gave the other figure | (e) count over a line | (i) Yesod | **MOVE** | Malkhut (familiar, forms, motion maps; rules AA-DIVERGENT, X-DIVERGENT-FIGURE-RELATIONSHIPS; symbol bindings) |
| `anima_animus.figure.divergent_steps` | Steps that gave the other figure | (e) count over a line | (i) Yesod | **MOVE** | Malkhut (familiar, forms, motion maps; rules AA-DIVERGENT, X-DIVERGENT-FIGURE-RELATIONSHIPS; symbol bindings) |
| `anima_animus.polarity.gap` | Self minus observer polarity | (d) difference | (i) Yesod | **MOVE** | Tiferet (the projection feed) and Malkhut (familiar, forms, motion, style maps; rules AA-POLARITY-*): self minus observer, worked out where read |
| `anima_animus.type.dominant` | Type mode ranked dominant | (h) ranking | (i) Yesod | **MOVE** | Malkhut (template AA-TYPE, rules AA-TYPE-CARRIER*, X-SLTDI-PAS-EI, forms, motion, familiar maps): the eight mode scores in order |
| `anima_animus.type.auxiliary` | Type mode ranked auxiliary | (h) ranking | (i) Yesod | **MOVE** | Malkhut (template AA-TYPE, rules AA-TYPE-CARRIER*, X-SLTDI-PAS-EI, forms, motion, familiar maps): the eight mode scores in order |
| `anima_animus.type.inferior` | Type mode ranked inferior | (h) ranking | (i) Yesod | **MOVE** | Malkhut (template AA-TYPE, rules AA-TYPE-CARRIER*, X-SLTDI-PAS-EI, forms, motion, familiar maps): the eight mode scores in order |
| `borderline.coordinate` | Borderline coordinate (composite) | (c) total of totals | (ii) Tiferet: Borderline coordinate, meets the feeds from PAS, SOI-R, RAADS-R, QCAE, Anima/Animus, Jyotish | **KEEP** | made at the Tiferet passage, where Borderline's answers meet six modules' feeds |
| `borderline.dsm.count` | DSM criteria at or above 0.5 | (e) count over a line | (i) Tiferet | **MOVE** | Malkhut (rules BL-DSM-*, X-*-CRITERIA and others; clarity and motion maps): count of criteria at 0.5 or above |
| `borderline.ampd.empathy` | AMPD Section III: empathy | (f) same answers, another heading | (ii) Tiferet: takes the QCAE signature (Chesed); no Borderline answer is met, LPFS-BF is not asked | **REMOVE** | nothing reads the value (the `borderline.ampd.*` readers test Antagonism only); at Tiferet it meets nothing, because LPFS-BF is not asked |
| `borderline.ampd.intimacy` | AMPD Section III: intimacy | (f) same answers, another heading | (ii) Tiferet: takes the QCAE signature (Chesed); no Borderline answer is met, LPFS-BF is not asked | **REMOVE** | nothing reads the value (the `borderline.ampd.*` readers test Antagonism only); at Tiferet it meets nothing, because LPFS-BF is not asked |
| `borderline.icd11.pattern.1` | ICD-11 borderline pattern descriptor 1 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.1 before the SOI-R blend |
| `borderline.icd11.pattern.2` | ICD-11 borderline pattern descriptor 2 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.2 before the SOI-R blend |
| `borderline.icd11.pattern.3` | ICD-11 borderline pattern descriptor 3 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.3 before the SOI-R blend |
| `borderline.icd11.pattern.5` | ICD-11 borderline pattern descriptor 5 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.5 before the SOI-R blend |
| `borderline.icd11.pattern.6` | ICD-11 borderline pattern descriptor 6 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.6 before the SOI-R blend |
| `borderline.icd11.pattern.7` | ICD-11 borderline pattern descriptor 7 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.7 before the SOI-R blend |
| `borderline.icd11.pattern.8` | ICD-11 borderline pattern descriptor 8 | (f) same answers, another heading | (i) Tiferet | **REMOVE** | nothing reads it; the same number as borderline.dsm.8 before the SOI-R blend |
| `borderline.icd11.pattern.count` | ICD-11 borderline pattern: descriptors ≥ 0.5 | (e) count over a line | (i) Tiferet | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.score` | ICD-11 borderline pattern: mean of nine descriptors | (c) total of totals | (i) Tiferet | **REMOVE** | nothing reads it; the coordinate computes its own ICD-11 component internally |
| `borderline.bollas.total` | Bollas constructs, mean | (c) total of totals | (i) Tiferet | **REMOVE** | nothing reads it (the `borderline.bollas.*` readers look at single constructs) |
| `borderline.paibor.total` | PAI-BOR total | (c) total of totals | (i) Tiferet | **REMOVE** | nothing reads it; the sum of the 24 stored items |
| `borderline.paibor.affective_instability` | PAI-BOR affective instability | (b) sum/mean of answers | (i) Tiferet | **REMOVE** | nothing reads it; the sum of six stored PAI-BOR item keys |
| `borderline.paibor.identity_problems` | PAI-BOR identity problems | (b) sum/mean of answers | (i) Tiferet | **REMOVE** | nothing reads it; the sum of six stored PAI-BOR item keys |
| `borderline.paibor.negative_relationships` | PAI-BOR negative relationships | (b) sum/mean of answers | (i) Tiferet | **REMOVE** | nothing reads it; the sum of six stored PAI-BOR item keys |
| `borderline.paibor.self_harm` | PAI-BOR self harm | (b) sum/mean of answers | (i) Tiferet | **REMOVE** | nothing reads it; the sum of six stored PAI-BOR item keys |
| `borderline.states.autistic_overlap` | Related state: autistic overlap | (f) same answers, another heading | (ii) Tiferet: takes RAADS-R (Gevurah) alone | **MOVE** | Malkhut (rule BL-STATE-TOP reads `borderline.states.*`, and this is the only state ever produced); the signal itself stays inside the coordinate's calculation at Tiferet |
| `borderline.flags.self_harm_positive` | Self-harm item marked | (g) banding | (i) Tiferet | **KEEP** | removing it loses information: it keeps the higher of the two self-harm answers, which borderline.dsm.5 (their mean) hides |
| `borderline.sexual_avoidance` | Sexual avoidance (behaviour below desire) | (f) same answers, another heading | (ii) Tiferet: takes SOI-R (Netzach) alone | **REMOVE** | nothing reads the stored value; the signal stays inside the coordinate's calculation at Tiferet |
| `borderline.feeds.pas.contact.value` | Feed pas.contact: value passed | (j) copy from another module | (ii) Tiferet: feed from PAS (Binah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.pas.compensation.value` | Feed pas.compensation: value passed | (j) copy from another module | (ii) Tiferet: feed from PAS (Binah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.pas.digit_symbol.value` | Feed pas.digit_symbol: value passed | (j) copy from another module | (ii) Tiferet: feed from PAS (Binah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.pas.regression.value` | Feed pas.regression: value passed | (j) copy from another module | (ii) Tiferet: feed from PAS (Binah) | **MOVE** | Malkhut (forms and motion maps, motion.py, symbol solutio); no PAS key holds the original, so the value is the feed's fixed setting or empty |
| `borderline.feeds.soir.behavior.value` | Feed soir.behavior: value passed | (j) copy from another module | (ii) Tiferet: feed from SOI-R (Netzach) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.soir.desire_behavior_gap.value` | Feed soir.desire_behavior_gap: value passed | (j) copy from another module | (ii) Tiferet: feed from SOI-R (Netzach) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.raadsr.social_relatedness.value` | Feed raadsr.social_relatedness: value passed | (j) copy from another module | (ii) Tiferet: feed from RAADS-R (Gevurah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.raadsr.sensory_motor.value` | Feed raadsr.sensory_motor: value passed | (j) copy from another module | (ii) Tiferet: feed from RAADS-R (Gevurah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.qcae.contagion_vs_perspective.value` | Feed qcae.contagion_vs_perspective: value passed | (j) copy from another module | (ii) Tiferet: feed from QCAE (Chesed) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.anima_animus.projection.value` | Feed anima_animus.projection: value passed | (j) copy from another module | (ii) Tiferet: feed from Anima/Animus (Yesod) | **MOVE** | Malkhut (forms map, symbol projection_alchemical) can read anima_animus.polarity.gap instead |
| `borderline.feeds.anima_animus.stage.value` | Feed anima_animus.stage: value passed | (j) copy from another module | (ii) Tiferet: feed from Anima/Animus (Yesod) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.jyotish.dasha.value` | Feed jyotish.dasha: value passed | (j) copy from another module | (ii) Tiferet: feed from Jyotish (Chokhmah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `borderline.feeds.jyotish.sade_sati.value` | Feed jyotish.sade_sati: value passed | (j) copy from another module | (ii) Tiferet: feed from Jyotish (Chokhmah) | **REMOVE** | nothing downstream reads the copy; Borderline reads the original at Tiferet |
| `insights.active` | Insights that fired, by rank | (i) lookup / routing | (ii) Malkhut: insights engine over the whole gathered profile | **KEEP** | made at Malkhut, where the whole profile meets the rules |
| `symbol.active` | Active symbols (bindings matched) | (i) lookup / routing | (ii) the letters: symbol bindings over the whole gathered profile | **KEEP** | made at the letters, where the whole profile meets the symbol bindings |
| `subject.birth.lat` | Birth latitude | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **KEEP** | removing it can lose information: the place name alone does not fix the point (the person picks a gazetteer entry or gives a point) |
| `subject.birth.lon` | Birth longitude | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **KEEP** | removing it can lose information: the place name alone does not fix the point (the person picks a gazetteer entry or gives a point) |
| `subject.birth.tz` | Birth time zone | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **MOVE** | Keter to Chokhmah (the engine call takes --tz) and Malkhut (skybox map, sky.py): the zone of the point |
| `subject.birth.geonameid` | GeoNames id of the place | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **REMOVE** | nothing downstream reads it; the point is kept in lat / lon |
| `subject.birth.utc` | Birth instant in UTC | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **REMOVE** | nothing downstream reads it; the engines are called with local date, time and zone and compute universal time themselves |
| `subject.birth.utc_offset` | UTC offset at birth | (i) lookup / routing | (i) Keter, with outside reference data (gazetteer, time-zone database) | **REMOVE** | nothing downstream reads it; the engines are called with local date, time and zone and compute universal time themselves |

## Changes under way

Another agent is changing the working tree as this is written. It is removing the 13 copied
Borderline feed values (13 of the 15 keys in category (j)) and registering about 97 readings that
sat in takes' side blocks (`extra`). Those changes are not audited here. Every count above, including the
readers and the reduction table, is for the committed snapshot.

## Appendix: every key

Category letters as in the table "Where the 288 keys come from". "Made from" names the answers,
the keys or the source. "Adds information?" is filled for categories (c) to (j), the keys computed
from other keys; for the others it is "—", because they come from their source directly. The plain
names are those of `axes.md`. "Made where": (i) inside one sphere from its own answers or readings,
(ii) at a passage where it takes another module's data. "Read by": readers at the committed
snapshot, found as described in "Who reads them"; "pattern" marks readers that name a family such
as `jyotish.positions.*` rather than the key.

| # | Key | Plain name | Category | Made from | Adds information? | Made where | Read by (committed snapshot) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `jyotish.lagna` | Lagna: sign rising at birth | (g) banding | jyotish.positions.Asc (longitude in 30-degree bands) | No: the band the Ascendant longitude falls in | (i) Chokhmah | map clarity; map familiar; map metals; map skybox; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/sky.py; rule NEXT-BABYLONIAN-TO-JYOTISH; template BAB-WU-INTRO; template BAB-WU-NEXT; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 2 | `jyotish.moon_sign` | Moon sign | (g) banding | jyotish.positions.Moon (longitude in 30-degree bands) | No: the band the Moon longitude falls in | (i) Chokhmah | map clarity; map familiar; map forms; map metals; map skybox; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/sky.py; symbol luna; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 3 | `jyotish.janma_nakshatra` | Birth nakshatra (Moon's lunar mansion) | (g) banding | jyotish.positions.Moon (longitude in 13 deg 20 min bands) | No: the band the Moon longitude falls in | (i) Chokhmah | map clarity; map familiar; map skybox; modules/visualizer/resolver/sky.py; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 4 | `jyotish.positions.Sun` | Sun: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map familiar; map forms; map metals; map skybox; symbol metal_gold; symbol sol; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 5 | `jyotish.positions.Moon` | Moon: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map familiar; map forms; map metals; map skybox; symbol luna; symbol metal_silver; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 6 | `jyotish.positions.Mars` | Mars: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map forms; map metals; map skybox; symbol metal_iron; symbol planet_mars; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 7 | `jyotish.positions.Mercury` | Mercury: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map forms; map metals; map skybox; symbol mercurius; symbol metal_quicksilver; symbol planet_mercury; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 8 | `jyotish.positions.Jupiter` | Jupiter: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map familiar; map forms; map metals; map skybox; symbol metal_tin; symbol planet_jupiter; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 9 | `jyotish.positions.Venus` | Venus: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map familiar; map forms; map metals; map skybox; symbol metal_copper; symbol planet_venus; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 10 | `jyotish.positions.Saturn` | Saturn: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map forms; map metals; map skybox; symbol metal_lead; symbol planet_saturn; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 11 | `jyotish.positions.RahuMean` | Rahu (mean node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map metals; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 12 | `jyotish.positions.RahuTrue` | Rahu (true node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 13 | `jyotish.positions.KetuMean` | Ketu (mean node + 180°): sidereal longitude (sign, nakshatra, pada, retrograde) | (f) same answers, another heading | jyotish.positions.RahuMean + 180 degrees | No: always opposite Rahu | (i) Chokhmah | map metals; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 14 | `jyotish.positions.Asc` | Ascendant: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | — | (i) Chokhmah, from the birth moment | map familiar; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 15 | `jyotish.mahadasha` | Running major period lord | (k) chart engine | Moon longitude + birth instant + the as-of date (Vimshottari periods) | — | (i) Chokhmah, from the birth moment and the as-of date | map clarity; map familiar; map forms; map metals; map motion; map skybox; map style; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; modules/visualizer/resolver/style.py; rule JY-AD; rule JY-BIRTH-TIME; rule JY-MD; rule JY-MD-AD-SAME; rule JY-MD-ENDS; rule JY-SATURN-DOUBLE; rule NEXT-JYOTISH-PERIODS; rule X-SATURN-SPLIT-COG; symbol cw_sleeping_venus; symbol dante_heaven_jupiter; symbol dante_heaven_mars; symbol dante_heaven_mercury; symbol dante_heaven_moon; symbol dante_heaven_saturn; symbol dante_heaven_sun; symbol dante_heaven_venus; symbol luna; symbol metal_copper; symbol metal_gold; symbol metal_iron; symbol metal_lead; symbol metal_quicksilver; symbol metal_silver; symbol metal_tin; symbol nigredo; symbol planet_jupiter; symbol planet_mars; symbol planet_mercury; symbol planet_saturn; symbol planet_venus; symbol senex; symbol sol; template TIME-MD; template TIME-MD-NOWIN; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 16 | `jyotish.antardasha` | Running sub-period lord | (k) chart engine | Moon longitude + birth instant + the as-of date (Vimshottari periods) | — | (i) Chokhmah, from the birth moment and the as-of date | map familiar; map forms; map metals; map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/metal.py; rule JY-AD; rule JY-AD-ENDS-SOON; rule JY-MD-AD-SAME; rule JY-PD; rule NEXT-JYOTISH-PERIODS; rule X-RETAKE-AFTER-PERIOD-CHANGE; symbol cauda_pavonis; symbol dante_heaven_jupiter; symbol dante_heaven_mars; symbol dante_heaven_mercury; symbol dante_heaven_moon; symbol dante_heaven_saturn; symbol dante_heaven_sun; symbol dante_heaven_venus; symbol metal_copper; symbol metal_gold; symbol metal_iron; symbol metal_lead; symbol metal_quicksilver; symbol metal_silver; symbol metal_tin; template TIME-AD; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 17 | `jyotish.pratyantardasha` | Running sub-sub-period lord | (k) chart engine | Moon longitude + birth instant + the as-of date (Vimshottari periods) | — | (i) Chokhmah, from the birth moment and the as-of date | map forms; map metals; map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/metal.py; rule JY-PD; rule JY-PD-ENDS-SOON; template TIME-PD; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 18 | `jyotish.sade_sati_phase` | Sade Sati phase now | (k) chart engine | Saturn's sign on the as-of date against the Moon sign | — | (i) Chokhmah, from the birth moment and the as-of date | map forms; map metals; map motion; map skybox; modules/borderline/feeds.py; modules/descent/asof.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; rule JY-SATURN-DOUBLE; rule JY-SS-NEXT; rule JY-SS-PHASE; rule X-CRITERIA-IN-SADE-SATI; rule X-DS-LOW-SADE-SATI; rule X-JOURNAL-BEFORE-SADE-SATI; symbol albedo; symbol metal_lead; symbol mortificatio; symbol nigredo; symbol planet_saturn; symbol putrefactio; symbol senex; template TIME-NOSADE; template TIME-SADE; template TIME-SADE-NOWIN; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 19 | `jyotish.dhaiya` | Dhaiya (Saturn 4th / 8th from Moon) now | (k) chart engine | Saturn's sign on the as-of date against the Moon sign | — | (i) Chokhmah, from the birth moment and the as-of date | map forms; map metals; map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; rule JY-DHAIYA; symbol metal_lead; template TIME-DHAIYA; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.*]; modules/visualizer/resolver/jy.py [jyotish.*]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 20 | `babylonian.input_level` | Which birth inputs were given | (m) bookkeeping / quality | which birth fields were entered | — | (i) Chokhmah | rule BAB-MONTH; rule NEXT-BABYLONIAN-TO-JYOTISH; template BAB-WU-DATE; template BAB-WU-INTRO; template BAB-WU-NEXT; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 21 | `babylonian.sun_sign` | Babylonian Sun sign | (g) banding | babylonian.positions.Sun (30-degree bands) | No: the band the Sun longitude falls in | (i) Chokhmah | map familiar; map skybox; modules/visualizer/resolver/sky.py; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 22 | `babylonian.moon_sign` | Babylonian Moon sign | (g) banding | babylonian.positions.Moon (30-degree bands) | No: the band the Moon longitude falls in | (i) Chokhmah | map familiar; map skybox; modules/visualizer/resolver/sky.py; rule BAB-OMEN-SIGN-PLACE; rule BAB-OMEN-SIGN-REGION; template BAB-WU-OMEN-SIGN-PLACE; template BAB-WU-OMEN-SIGN-REGION; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 23 | `babylonian.moon_sign_uncertain` | Moon may change sign within the birth window | (k) chart engine | Moon positions across the span the birth can fall in | — | (i) Chokhmah, from the birth moment | map familiar; map skybox; modules/visualizer/resolver/familiar.py; modules/visualizer/resolver/sky.py; rule BAB-SKY; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 24 | `babylonian.positions.Moon` | Moon: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | map familiar; modules/visualizer/resolver/familiar.py; pattern: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 25 | `babylonian.positions.Sun` | Sun: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | map familiar; map skybox; pattern: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 26 | `babylonian.positions.Jupiter` | Jupiter: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*]) |
| 27 | `babylonian.positions.Venus` | Venus: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*]) |
| 28 | `babylonian.positions.Mercury` | Mercury: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*]) |
| 29 | `babylonian.positions.Saturn` | Saturn: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*]) |
| 30 | `babylonian.positions.Mars` | Mars: Babylonian sidereal longitude | (k) chart engine | birth date (+ place, + time) (Swiss Ephemeris, Britton frame) | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*]) |
| 31 | `babylonian.month` | Babylonian month of the birth | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | rule BAB-ECLIPSE; rule BAB-MONTH; template BAB-WU-DATE; template BAB-WU-ECLIPSE; template BAB-WU-NO-ECLIPSE; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 32 | `babylonian.day` | Day of the Babylonian month | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | map skybox; rule BAB-MONTH; template BAB-WU-DATE; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 33 | `babylonian.eclipse.kind` | Eclipse within a month of birth | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | rule BAB-ECLIPSE; template BAB-WU-ECLIPSE; template BAB-WU-NO-ECLIPSE |
| 34 | `babylonian.eclipse.land` | Land the eclipse month concerns | (i) lookup / routing | the eclipse month, looked up in the Enuma Anu Enlil month scheme | No: a table entry for the month | (i) Chokhmah | rule BAB-ECLIPSE; template BAB-WU-ECLIPSE |
| 35 | `babylonian.eclipse.jupiter_present` | Jupiter visible at the eclipse | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | rule BAB-ECLIPSE; template BAB-WU-ECLIPSE |
| 36 | `babylonian.visibility.Jupiter` | Jupiter visible or not on the birth date | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*]) |
| 37 | `babylonian.visibility.Venus` | Venus visible or not on the birth date | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*]) |
| 38 | `babylonian.visibility.Mercury` | Mercury visible or not on the birth date | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*]) |
| 39 | `babylonian.visibility.Saturn` | Saturn visible or not on the birth date | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*]) |
| 40 | `babylonian.visibility.Mars` | Mars visible or not on the birth date | (k) chart engine | birth date (+ place, + time): calendar, eclipse and heliacal computations | — | (i) Chokhmah, from the birth moment | none (pattern only: modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*]) |
| 41 | `babylonian.omens` | Omens whose protasis the birth sky meets | (i) lookup / routing | the reading, looked up in omens.json (entries whose conditions it meets) | No: table entries chosen by values already computed | (i) Chokhmah | rule BAB-OMEN-COME-FORTH; rule BAB-OMEN-PLACE; rule BAB-OMEN-SIGN-PLACE; rule BAB-OMEN-SIGN-REGION; template BAB-WU-OMEN-COME-FORTH; template BAB-WU-OMEN-PLACE; template BAB-WU-OMEN-SIGN-PLACE; template BAB-WU-OMEN-SIGN-REGION; template BAB-WU-OMENS; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/visualizer/resolver/jy.py [babylonian.*] |
| 42 | `pas.ei.primitive` | E–I (intellectual) primitive level | (b) sum/mean of answers | PASQ: 20 answers (share choosing one pole, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-COMP; rule PAS-EI-E; rule PAS-EI-I; rule PAS-EI-MOD; rule PAS-EI-UNCOMP; rule PAS-FORM-LATER; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-I-SOCIAL; rule X-REPRESSION-CRITERIA; rule X-SLTDI-PAS-EI; symbol prima_materia; template PAS-CLUSTER; template PAS-PRIM-TEXT; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 43 | `pas.ei.compensation` | E–I (intellectual) compensation level | (b) sum/mean of answers | PASQB: 12 answers shown for the pole (share compensated, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-COMP; rule PAS-EI-UNCOMP; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-I-SOCIAL; rule X-REPRESSION-CRITERIA; rule X-SLTDI-PAS-EI; symbol coagulatio; template PAS-CLUSTER; template PAS-EI; template WHOLE-PAS; ui/prototype/js/app.js |
| 44 | `pas.ei.modification` | E–I (intellectual) modification level | (b) sum/mean of answers | pasqc: 4 answers (banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-MOD; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-EI; ui/prototype/js/app.js |
| 45 | `pas.rf.primitive` | R–F (emotional) primitive level | (b) sum/mean of answers | PASQ: 20 answers (share choosing one pole, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule PAS-RF-COMP; rule PAS-RF-F; rule PAS-RF-MOD; rule PAS-RF-R; rule PAS-RF-UNCOMP; rule X-CI-PAS-R; rule X-CONTAGION-LOW-PAS-R; rule X-CONTAGION-PAS-F; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; symbol prima_materia; template PAS-CLUSTER; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 46 | `pas.rf.compensation` | R–F (emotional) compensation level | (b) sum/mean of answers | PASQB: 12 answers shown for the pole (share compensated, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule PAS-RF-COMP; rule PAS-RF-UNCOMP; rule X-CONTAGION-LOW-PAS-R; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; symbol coagulatio; template PAS-CLUSTER; template PAS-RF; template WHOLE-PAS; ui/prototype/js/app.js |
| 47 | `pas.rf.modification` | R–F (emotional) modification level | (b) sum/mean of answers | pasqc: 4 answers (banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule PAS-RF-MOD; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-RF; ui/prototype/js/app.js |
| 48 | `pas.au.primitive` | A–U (social) primitive level | (b) sum/mean of answers | PASQ: 20 answers (share choosing one pole, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; rule PAS-A-UNDISCIPLINED; rule PAS-AU-A; rule PAS-AU-COMP; rule PAS-AU-MOD; rule PAS-AU-U; rule PAS-AU-UNCOMP; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-A-PT-HIGH; rule X-PAS-U-SOCIAL; rule X-REPRESSION-CRITERIA; symbol prima_materia; template PAS-CLUSTER; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 49 | `pas.au.compensation` | A–U (social) compensation level | (b) sum/mean of answers | PASQB: 12 answers shown for the pole (share compensated, then banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule PAS-A-UNDISCIPLINED; rule PAS-AU-COMP; rule PAS-AU-UNCOMP; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-A-PT-HIGH; rule X-PAS-U-SOCIAL; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-AU; template PAS-CLUSTER; template WHOLE-PAS; ui/prototype/js/app.js |
| 50 | `pas.au.modification` | A–U (social) modification level | (b) sum/mean of answers | pasqc: 4 answers (banded); or Wechsler subtest scores | — | (i) Binah | map clarity; map forms; map motion; rule PAS-A-UNDISCIPLINED; rule PAS-AU-MOD; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-AU; ui/prototype/js/app.js |
| 51 | `pas.digit_symbol` | Digit Symbol reading | (b) sum/mean of answers | Wechsler: Digit Symbol score against the Normal Level (10 entered scores), banded | — | (i) Binah | map clarity; map forms; map motion; modules/borderline/data/ruling_adapter.json; modules/borderline/feeds.py; modules/insights/rules/tables.json; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule PAS-DS-HIGH; rule PAS-DS-LOW; rule PAS-DS-MODERATE; rule PAS-DS-VERY-HIGH; rule PAS-DS-VERY-LOW; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-DS-EXTREME-MOOD; rule X-DS-LOW-SADE-SATI; server/examrunner/pipeline.py; template PAS-DS; ui/prototype/js/app.js; pattern: map clarity [pas.*]; map motion [pas.*]; modules/borderline/feeds.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 52 | `pas.normal_level` | Normal Level (NL29) | (b) sum/mean of answers | Wechsler: 10 entered subtest scores (weighted sum of ranked scores) | — | (i) Binah | server/examrunner/pipeline.py; pattern: map clarity [pas.*]; map motion [pas.*]; modules/borderline/feeds.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 53 | `pas.formula` | PAS formula string, e.g. 15.1(EccF+ucAcc+) | (f) same answers, another heading | pas.normal_level + the nine readings, written as one string | No: the same ten values in PAS notation | (i) Binah | template PAS-CHANGE; ui/prototype/js/app.js; pattern: map clarity [pas.*]; map motion [pas.*]; modules/borderline/feeds.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 54 | `pas.ei.compensation_state` | E–I (intellectual) compensation state | (b) sum/mean of answers | pasqbs: 4 answers (awareness 2, defended tension 2), cut at 0.5, read against pas.ei.compensation | — | (i) Binah | template PAS-EI |
| 55 | `pas.rf.compensation_state` | R–F (emotional) compensation state | (b) sum/mean of answers | pasqbs: 4 answers (awareness 2, defended tension 2), cut at 0.5, read against pas.rf.compensation | — | (i) Binah | template PAS-RF |
| 56 | `pas.au.compensation_state` | A–U (social) compensation state | (b) sum/mean of answers | pasqbs: 4 answers (awareness 2, defended tension 2), cut at 0.5, read against pas.au.compensation | — | (i) Binah | template PAS-AU |
| 57 | `pas.contact_stability` | Contact stability | (b) sum/mean of answers | pasqc: 3 answers (items 13-15) | — | (i) Binah | modules/borderline/feeds.py; modules/insights/rules/thresholds.json; template PAS-CONTACT-STABILITY; pattern: map clarity [pas.*]; map motion [pas.*]; modules/borderline/feeds.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 58 | `qcae.perspective_taking` | Perspective taking | (b) sum/mean of answers | 10 answers (items 1-10) | — | (i) Chesed | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/rules/thresholds.json; modules/visualizer/resolver/motion.py; rule QCAE-CONTAGION-OVER-PT; rule QCAE-CONTAGION-UNSTABLE-PT; rule QCAE-PT-HIGH; rule QCAE-PT-LOW; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-LANGUAGE-PT-LOW; rule X-PAS-A-PT-HIGH; rule X-PT-LOW-SR; template QCAE-PERSPECTIVE_TAKING; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 59 | `qcae.online_simulation` | Online simulation | (b) sum/mean of answers | 9 answers (items 11-19) | — | (i) Chesed | map clarity; map forms; rule QCAE-OS-HIGH; rule QCAE-OS-LOW; template QCAE-ONLINE_SIMULATION; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 60 | `qcae.cognitive` | Cognitive empathy | (c) total of totals | qcae.perspective_taking + qcae.online_simulation | No | (i) Chesed | map clarity; map motion; modules/visualizer/resolver/motion.py; rule QCAE-BOTH-HIGH; rule QCAE-BOTH-LOW; rule QCAE-CHANGE-COG; rule QCAE-SPLIT-AFF; rule QCAE-SPLIT-COG; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-SATURN-SPLIT-COG; rule X-SOCIAL-COST-NOT-READING; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; template CH-QCAE-COG; template QCAE-BAL; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 61 | `qcae.emotion_contagion` | Emotion contagion | (b) sum/mean of answers | 4 answers (items 20-23) | — | (i) Chesed | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/visualizer/resolver/motion.py; rule QCAE-CONTAGION-OVER-PT; rule QCAE-CONTAGION-UNSTABLE-PT; rule QCAE-EC-HIGH; rule QCAE-EC-LOW; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-CONTAGION-LOW-PAS-R; rule X-CONTAGION-PAS-F; symbol solutio; template QCAE-EMOTION_CONTAGION; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 62 | `qcae.peripheral_responsivity` | Peripheral responsivity | (b) sum/mean of answers | 4 answers (items 24-27) | — | (i) Chesed | map clarity; map forms; rule QCAE-PER-HIGH; rule QCAE-PER-LOW; template QCAE-PERIPHERAL_RESPONSIVITY; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 63 | `qcae.proximal_responsivity` | Proximal responsivity | (b) sum/mean of answers | 4 answers (items 28-31) | — | (i) Chesed | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule QCAE-PROX-HIGH; rule QCAE-PROX-LOW; template QCAE-PROXIMAL_RESPONSIVITY; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 64 | `qcae.affective` | Affective empathy | (c) total of totals | the three affective subscales | No | (i) Chesed | map motion; modules/visualizer/resolver/motion.py; rule QCAE-BOTH-HIGH; rule QCAE-BOTH-LOW; rule QCAE-CHANGE-AFF; rule QCAE-SPLIT-AFF; rule QCAE-SPLIT-COG; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-SATURN-SPLIT-COG; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; template CH-QCAE-COG; template QCAE-BAL; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 65 | `qcae.total` | Total empathy | (c) total of totals | qcae.cognitive + qcae.affective | No | (i) Chesed | none (pattern only: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.]) |
| 66 | `qcae.split` | Cognitive minus affective (each as share of its range) | (d) difference | qcae.cognitive, qcae.affective (each as share of its range, then subtracted) | No | (i) Chesed | map forms; rule QCAE-SPLIT-COG; template QCAE-BAL; template WHOLE-QCAE; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 67 | `qcae.perspective_taking_stability` | Perspective-taking stability under arousal | (b) sum/mean of answers | ptarousal: 6 answers (borderline_pas exam); at HEAD written to extra.proposed, not to values | — | (i) Chesed | modules/borderline/feeds.py; template QCAE-STAB; pattern: map clarity [qcae.*]; ui/prototype/js/app.js [qcae.] |
| 68 | `raadsr.social_relatedness` | Autistic traits: social relatedness | (b) sum/mean of answers | 39 answers | — | (i) Gevurah | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/rules/tables.json; modules/insights/rules/thresholds.json; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-SENSORY-WITHOUT-SOCIAL; rule RAADSR-SR; rule RAADSR-SUBSCALE-ONLY; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-BORDERLINE-OR-AUTISTIC-SOCIAL; rule X-PAS-I-SOCIAL; rule X-PAS-U-SOCIAL; rule X-PT-LOW-SR; rule X-SOCIAL-COST-NOT-READING; template RAADSR-SOCIAL_RELATEDNESS; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; ui/prototype/js/app.js [raadsr.] |
| 69 | `raadsr.circumscribed_interests` | Autistic traits: circumscribed interests | (b) sum/mean of answers | 14 answers | — | (i) Gevurah | map clarity; map forms; map motion; modules/insights/rules/thresholds.json; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-CI; rule RAADSR-SUBSCALE-ONLY; rule X-CI-PAS-R; template RAADSR-CIRCUMSCRIBED_INTERESTS; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; ui/prototype/js/app.js [raadsr.] |
| 70 | `raadsr.language` | Autistic traits: language | (b) sum/mean of answers | 7 answers | — | (i) Gevurah | map clarity; map forms; map motion; modules/insights/rules/thresholds.json; modules/visualizer/resolver/motion.py; rule RAADSR-LANG; rule RAADSR-SUBSCALE-ONLY; rule X-LANGUAGE-PT-LOW; template RAADSR-LANGUAGE; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; ui/prototype/js/app.js [raadsr.] |
| 71 | `raadsr.sensory_motor` | Autistic traits: sensory-motor | (b) sum/mean of answers | 20 answers | — | (i) Gevurah | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/rules/tables.json; modules/insights/rules/thresholds.json; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-SENSORY-WITHOUT-SOCIAL; rule RAADSR-SM; rule RAADSR-SUBSCALE-ONLY; rule X-BORDERLINE-OR-SENSORY; template RAADSR-SENSORY_MOTOR; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; ui/prototype/js/app.js [raadsr.] |
| 72 | `raadsr.total` | Autistic traits: total | (c) total of totals | the four subscales (all 80 items) | No | (i) Gevurah | map forms; modules/insights/rules/thresholds.json; rule RAADSR-CROSSED-CUT; rule RAADSR-RETEST-DUE; rule RAADSR-SUBSCALE-ONLY; rule RAADSR-TOTAL; template CH-RAADSR; template RAADSR-TOTAL; template WHOLE-RAADSR; ui/prototype/js/app.js; pattern: map clarity [raadsr.*]; ui/prototype/js/app.js [raadsr.] |
| 73 | `soir.behavior` | Sociosexual behaviour | (b) sum/mean of answers | 3 answers (items 1-3) | — | (i) Netzach | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/rules/tables.json; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule SOIR-ATTITUDE-OVER-BEHAVIOR; rule SOIR-BEHAVIOR-OVER-ATTITUDE; rule SOIR-BEHAVIOR-OVER-DESIRE; rule SOIR-DESIRE-OVER-BEHAVIOR; rule SOIR-NORM-POSITION; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-DESIRE-HELD-PAS-COMP; symbol green_lion; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; ui/prototype/js/app.js [soir.] |
| 74 | `soir.attitude` | Sociosexual attitude | (b) sum/mean of answers | 3 answers (items 4-6) | — | (i) Netzach | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule SOIR-ATTITUDE-OVER-BEHAVIOR; rule SOIR-BEHAVIOR-OVER-ATTITUDE; rule SOIR-DESIRE-OVER-ATTITUDE; rule SOIR-NORM-POSITION; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; ui/prototype/js/app.js [soir.] |
| 75 | `soir.desire` | Sociosexual desire | (b) sum/mean of answers | 3 answers (items 7-9) | — | (i) Netzach | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/visualizer/resolver/motion.py; rule SOIR-BEHAVIOR-OVER-DESIRE; rule SOIR-DESIRE-OVER-ATTITUDE; rule SOIR-DESIRE-OVER-BEHAVIOR; rule SOIR-NORM-POSITION; rule SOIR-RECORD-SCORING; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-DESIRE-HELD-PAS-COMP; symbol sulphur; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; ui/prototype/js/app.js [soir.] |
| 76 | `soir.global` | Sociosexual orientation, global | (c) total of totals | mean of the 9 items = mean of soir.behavior, attitude, desire | No | (i) Netzach | map motion; modules/visualizer/resolver/motion.py; template SOIR-GLOBAL; pattern: map clarity [soir.*]; ui/prototype/js/app.js [soir.] |
| 77 | `soir.desire_behavior_gap` | Behaviour minus desire | (d) difference | soir.behavior - soir.desire | No | (i) Netzach | map clarity; map forms; modules/borderline/data/ruling_adapter.json; modules/borderline/feeds.py; modules/insights/rules/tables.json; rule SOIR-BEHAVIOR-OVER-DESIRE; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-DS-EXTREME; pattern: map clarity [soir.*]; ui/prototype/js/app.js [soir.] |
| 78 | `anima_animus.input.sex_at_birth` | Sex at birth (copy of subject.sex_at_birth) | (j) copy from another module | subject.sex_at_birth | No: a copy | (ii) Keter to Yesod: copied from subject.* | none |
| 79 | `anima_animus.input.sex_now` | Sex now | (a) one answer | one routing question | — | (i) Yesod | map clarity |
| 80 | `anima_animus.input.gender_identity` | Gender identity (copy of subject.gender_identity) | (j) copy from another module | subject.gender_identity | No: a copy | (ii) Keter to Yesod: copied from subject.* | none |
| 81 | `anima_animus.input.orientation` | Sexual orientation | (a) one answer | one routing question | — | (i) Yesod | map clarity; map forms; symbol syzygy |
| 82 | `anima_animus.input.presentation` | Own presentation | (a) one answer | one routing question | — | (i) Yesod | map clarity; map forms; symbol mixtum_compositum; symbol rebis; symbol syzygy |
| 83 | `anima_animus.input.partner_presentation` | Preferred partner presentation | (a) one answer | one routing question | — | (i) Yesod | map clarity |
| 84 | `anima_animus.figure.step.1` | Routing step 1's figure | (i) lookup / routing | anima_animus.input.partner_presentation, by routing rule 1 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 85 | `anima_animus.figure.step.2` | Routing step 2's figure | (i) lookup / routing | anima_animus.input.presentation (or polarity, if so configured), by routing rule 2 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 86 | `anima_animus.figure.step.3` | Routing step 3's figure | (i) lookup / routing | anima_animus.input.gender_identity + input.orientation, by routing rule 3 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 87 | `anima_animus.figure.step.4` | Routing step 4's figure | (i) lookup / routing | anima_animus.input.gender_identity, by routing rule 4 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 88 | `anima_animus.figure.step.5` | Routing step 5's figure | (i) lookup / routing | anima_animus.input.sex_now, by routing rule 5 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 89 | `anima_animus.figure.step.6` | Routing step 6's figure | (i) lookup / routing | anima_animus.input.sex_at_birth, by routing rule 6 | No: a rule applied to answers already stored | (i) Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 90 | `anima_animus.figure.operative` | Operative figure (anima / animus / both) | (i) lookup / routing | figure.step.1-6: the first step that answers | No | (i) Yesod | map familiar; map forms; map motion; modules/borderline/feeds.py; modules/visualizer/resolver/binder.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-ANIMUS-STAGE; rule AA-BOTH; rule AA-DIVERGENT; rule AA-FACE-NEGATIVE-ANIMA; rule AA-FACE-NEGATIVE-ANIMUS; rule AA-FACE-POSITIVE; rule AA-STAGE-MOVED-UP; rule AA-TYPE-CARRIER; rule X-NEGATIVE-FACE-CRITERIA; symbol anima_figure; symbol animus_figure; symbol castlevania_rebis; symbol mixtum_compositum; symbol rebis; symbol red_king; symbol self_mandala; symbol syzygy; symbol white_queen; template AA-ANIMA-STAGE; template AA-ANIMUS-STAGE; template AA-FIGURE; template WHOLE-FIGURE; ui/prototype/js/app.js |
| 91 | `anima_animus.figure.basis` | Which routing step decided | (i) lookup / routing | figure.step.1-6: which step answered first | No | (i) Yesod | map familiar; rule AA-DIVERGENT; template AA-FIGURE |
| 92 | `anima_animus.figure.divergent` | Some step gave the other figure | (e) count over a line | figure.step.1-6 against figure.operative: any step that disagrees | No | (i) Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-DIVERGENT; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; symbol anima_figure; symbol animus_figure; symbol castlevania_rebis; symbol separatio; symbol syzygy; template AA-FIGURE; ui/prototype/js/app.js |
| 93 | `anima_animus.figure.divergent_steps` | Steps that gave the other figure | (e) count over a line | figure.step.1-6 against figure.operative: the steps that disagree | No | (i) Yesod | map familiar; rule AA-DIVERGENT |
| 94 | `anima_animus.anima.stage.1` | Anima stage 1: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 1, divided by the sum over the 4 stages of the anima bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol individuation; symbol mixtum_compositum; symbol transmutation; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 95 | `anima_animus.anima.stage.2` | Anima stage 2: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 2, divided by the sum over the 4 stages of the anima bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol cw_sleeping_venus; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 96 | `anima_animus.anima.stage.3` | Anima stage 3: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 3, divided by the sum over the 4 stages of the anima bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol dante_beatrice; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 97 | `anima_animus.anima.stage.4` | Anima stage 4: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 4, divided by the sum over the 4 stages of the anima bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol cw_virgo_lucifera; symbol dante_beatrice; symbol rebis; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 98 | `anima_animus.anima.face` | Anima face (positive / negative) | (b) sum/mean of answers | 4 face answers (2 positive, 2 negative): sign of the difference | — | (i) Yesod | map familiar; map forms; map motion; modules/borderline/feeds.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-FACE-NEGATIVE-ANIMA; rule AA-FACE-POSITIVE; rule X-NEGATIVE-FACE-CRITERIA; symbol anima_figure; symbol shadow; template AA-ANIMA-STAGE; ui/prototype/js/app.js |
| 99 | `anima_animus.animus.stage.1` | Animus stage 1: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 1, divided by the sum over the 4 stages of the animus bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/form.py; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol individuation; symbol mixtum_compositum; symbol transmutation; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 100 | `anima_animus.animus.stage.2` | Animus stage 2: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 2, divided by the sum over the 4 stages of the animus bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 101 | `anima_animus.animus.stage.3` | Animus stage 3: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 3, divided by the sum over the 4 stages of the animus bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol dante_virgil; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 102 | `anima_animus.animus.stage.4` | Animus stage 4: share of the stage spread | (b) sum/mean of answers | 3 answers for stage 4, divided by the sum over the 4 stages of the animus bank | — | (i) Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol dante_bernard; symbol rebis; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 103 | `anima_animus.animus.face` | Animus face (positive / negative) | (b) sum/mean of answers | 4 face answers (2 positive, 2 negative): sign of the difference | — | (i) Yesod | map familiar; map forms; map motion; modules/borderline/feeds.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-FACE-NEGATIVE-ANIMUS; rule AA-FACE-POSITIVE; rule X-NEGATIVE-FACE-CRITERIA; symbol animus_figure; symbol shadow; template AA-ANIMUS-STAGE |
| 104 | `anima_animus.polarity.self` | Masculine–feminine polarity, self-rated (TMF) | (b) sum/mean of answers | 6 answers (TMF self) | — | (i) Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule AA-OBSERVER-MISSING; rule AA-POLARITY-DIRECTION; ui/prototype/js/app.js; pattern: map clarity [anima_animus.polarity.*] |
| 105 | `anima_animus.polarity.observer` | Polarity as rated by an observer | (b) sum/mean of answers | 6 answers by another person (observer form) | — | (i) Yesod | map clarity; map familiar; map motion; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule AA-OBSERVER-MISSING; rule AA-POLARITY-DIRECTION; ui/prototype/js/app.js; pattern: map clarity [anima_animus.polarity.*] |
| 106 | `anima_animus.polarity.gap` | Self minus observer polarity | (d) difference | polarity.self - polarity.observer | No | (i) Yesod | map familiar; map forms; map motion; map style; modules/visualizer/resolver/binder.py; modules/visualizer/resolver/familiar.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; modules/visualizer/resolver/style.py; rule AA-POLARITY-DIRECTION; rule AA-POLARITY-GAP-LARGE; rule AA-POLARITY-GAP-SMALL; rule X-POLARITY-GAP-DIVERGENCES; symbol coniunctio; symbol projection_alchemical; symbol shadow; template AA-POLARITY; ui/prototype/js/app.js; pattern: map clarity [anima_animus.polarity.*] |
| 107 | `anima_animus.type.IS` | Type mode IS (introverted sensation) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 108 | `anima_animus.type.ES` | Type mode ES (extraverted sensation) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 109 | `anima_animus.type.IN` | Type mode IN (introverted intuition) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 110 | `anima_animus.type.EN` | Type mode EN (extraverted intuition) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 111 | `anima_animus.type.IT` | Type mode IT (introverted thinking) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 112 | `anima_animus.type.ET` | Type mode ET (extraverted thinking) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 113 | `anima_animus.type.IF` | Type mode IF (introverted feeling) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 114 | `anima_animus.type.EF` | Type mode EF (extraverted feeling) | (b) sum/mean of answers | 3 answers (type_modes) | — | (i) Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 115 | `anima_animus.type.dominant` | Type mode ranked dominant | (h) ranking | the eight type.* mode scores, ranked | No | (i) Yesod | map forms; map motion; rule AA-TYPE-CARRIER; rule X-SLTDI-PAS-EI; template AA-TYPE; ui/prototype/js/app.js; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 116 | `anima_animus.type.auxiliary` | Type mode ranked auxiliary | (h) ranking | the eight type.* mode scores, ranked | No | (i) Yesod | template AA-TYPE; ui/prototype/js/app.js; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 117 | `anima_animus.type.inferior` | Type mode ranked inferior | (h) ranking | the eight type.* mode scores, ranked | No | (i) Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/motion.py; rule AA-TYPE-CARRIER; rule AA-TYPE-CARRIER-LOW; template AA-TYPE; ui/prototype/js/app.js; pattern: map clarity [anima_animus.type.*]; map familiar [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 118 | `aacs.continuum` | Masculine–feminine placement (direct) | (b) sum/mean of answers | 6 answers (mean of at least 5) | — | (i) Yesod | map clarity; map forms; rule AACS-SIDE; server/examrunner/pipeline.py |
| 119 | `borderline.coordinate` | Borderline coordinate (composite) | (c) total of totals | weighted mean of dsm mean, weighted PAI-BOR features, AMPD mean, ICD-11 severity, Bollas mean, feeds mean (rulings.json) | No: fixed weights over values already in the profile or computed from it | (ii) Tiferet: Borderline coordinate, meets the feeds from PAS, SOI-R, RAADS-R, QCAE, Anima/Animus, Jyotish | map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule BL-COORDINATE-CHANGED; rule BL-COORDINATE-HIGH; template BL-COORD; template CH-BL; template WHOLE-BL; ui/prototype/js/app.js; pattern: map clarity [borderline.*] |
| 120 | `borderline.dsm.1` | DSM criterion 1: frantic efforts to avoid abandonment | (b) sum/mean of answers | 2 answers (dcs.1a, dcs.1b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-1-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 121 | `borderline.dsm.2` | DSM criterion 2: unstable, intense relationships | (b) sum/mean of answers | 2 answers (dcs.2a, dcs.2b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-2-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol projection_alchemical; symbol separatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 122 | `borderline.dsm.3` | DSM criterion 3: identity disturbance | (b) sum/mean of answers | 2 answers (dcs.3a, dcs.3b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-3-HIGH; rule BL-DSM-3-LOW; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol coagulatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 123 | `borderline.dsm.4` | DSM criterion 4: impulsivity | (b) sum/mean of answers | 2 answers (dcs.4a, dcs.4b); blended 0.8/0.2 with the SOI-R sex-area signal from soir.behavior / soir.desire_behavior_gap | — | (ii) Tiferet: the DSM answers meet the SOI-R sex-area signal (weight 0.2) | map forms; map motion; rule BL-DSM-4-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol green_lion; symbol sulphur; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 124 | `borderline.dsm.5` | DSM criterion 5: self-harm / suicidal behaviour | (b) sum/mean of answers | 2 answers (dcs.5a, dcs.5b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-5-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol mortificatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 125 | `borderline.dsm.6` | DSM criterion 6: affective instability | (b) sum/mean of answers | 2 answers (dcs.6a, dcs.6b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-6-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 126 | `borderline.dsm.7` | DSM criterion 7: chronic emptiness | (b) sum/mean of answers | 2 answers (dcs.7a, dcs.7b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-7-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol ascensio_animae; symbol caput_mortuum; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 127 | `borderline.dsm.8` | DSM criterion 8: intense anger | (b) sum/mean of answers | 2 answers (dcs.8a, dcs.8b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-8-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol calcinatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 128 | `borderline.dsm.9` | DSM criterion 9: stress-related paranoia or dissociation | (b) sum/mean of answers | 2 answers (dcs.9a, dcs.9b) | — | (i) Tiferet | map forms; map motion; rule BL-DSM-9-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol sublimatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 129 | `borderline.dsm.count` | DSM criteria at or above 0.5 | (e) count over a line | borderline.dsm.1-9: how many are at or above 0.5 | No | (i) Tiferet | map clarity; map motion; modules/insights/rules/thresholds.json; modules/visualizer/resolver/norm.py; rule BL-DSM-BELOW; rule BL-DSM-FIVE; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-BORDERLINE-OR-AUTISTIC-SOCIAL; rule X-BORDERLINE-OR-SENSORY; rule X-CRITERIA-IN-SADE-SATI; rule X-NEGATIVE-FACE-CRITERIA; rule X-REPRESSION-CRITERIA; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 130 | `borderline.ampd.identity` | AMPD Section III: identity | (n) produced by nothing | LPFS-BF / PID-5-BF, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]) |
| 131 | `borderline.ampd.self_direction` | AMPD Section III: self direction | (n) produced by nothing | LPFS-BF / PID-5-BF, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]) |
| 132 | `borderline.ampd.empathy` | AMPD Section III: empathy | (f) same answers, another heading | qcae.emotion_contagion + qcae.perspective_taking (or its stability), through the QCAE-signature feed (LPFS-BF, which would measure it, is not asked) | No: QCAE answers read again under the AMPD heading | (ii) Tiferet: takes the QCAE signature (Chesed); no Borderline answer is met, LPFS-BF is not asked | none (pattern only: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]) |
| 133 | `borderline.ampd.intimacy` | AMPD Section III: intimacy | (f) same answers, another heading | qcae.emotion_contagion + qcae.perspective_taking (or its stability), through the QCAE-signature feed (LPFS-BF, which would measure it, is not asked) | No: QCAE answers read again under the AMPD heading | (ii) Tiferet: takes the QCAE signature (Chesed); no Borderline answer is met, LPFS-BF is not asked | none (pattern only: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]) |
| 134 | `borderline.ampd.negative_affectivity` | AMPD Section III: negative affectivity | (n) produced by nothing | LPFS-BF / PID-5-BF, which the app does not ask | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 135 | `borderline.ampd.antagonism` | AMPD Section III: antagonism | (n) produced by nothing | LPFS-BF / PID-5-BF, which the app does not ask | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-AMPD-ANTAGONISM; pattern: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 136 | `borderline.ampd.disinhibition` | AMPD Section III: disinhibition | (n) produced by nothing | LPFS-BF / PID-5-BF, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.ampd.*]; modules/insights/rules/borderline.json [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]) |
| 137 | `borderline.icd11.severity` | ICD-11 PD severity | (n) produced by nothing | PDS-ICD-11, which the app does not ask | — | (i) Tiferet | none |
| 138 | `borderline.icd11.pattern.1` | ICD-11 borderline pattern descriptor 1 | (f) same answers, another heading | borderline.dsm.1 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 139 | `borderline.icd11.pattern.2` | ICD-11 borderline pattern descriptor 2 | (f) same answers, another heading | borderline.dsm.2 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 140 | `borderline.icd11.pattern.3` | ICD-11 borderline pattern descriptor 3 | (f) same answers, another heading | borderline.dsm.3 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 141 | `borderline.icd11.pattern.4` | ICD-11 borderline pattern descriptor 4 | (b) sum/mean of answers | 2 answers (icd11bp.1, icd11bp.2) | — | (i) Tiferet | none |
| 142 | `borderline.icd11.pattern.5` | ICD-11 borderline pattern descriptor 5 | (f) same answers, another heading | borderline.dsm.5 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 143 | `borderline.icd11.pattern.6` | ICD-11 borderline pattern descriptor 6 | (f) same answers, another heading | borderline.dsm.6 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 144 | `borderline.icd11.pattern.7` | ICD-11 borderline pattern descriptor 7 | (f) same answers, another heading | borderline.dsm.7 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 145 | `borderline.icd11.pattern.8` | ICD-11 borderline pattern descriptor 8 | (f) same answers, another heading | borderline.dsm.8 (its dcs-only value) | No: the same number under the ICD-11 heading | (i) Tiferet | none |
| 146 | `borderline.icd11.pattern.9` | ICD-11 borderline pattern descriptor 9 | (b) sum/mean of answers | 4 answers (dcs.9a, dcs.9b, icd11bp.3, icd11bp.4); the two dcs answers are also in dsm.9 | — | (i) Tiferet | none |
| 147 | `borderline.icd11.pattern.count` | ICD-11 borderline pattern: descriptors ≥ 0.5 | (e) count over a line | borderline.icd11.pattern.1-9: how many are at or above 0.5 | No | (i) Tiferet | none |
| 148 | `borderline.icd11.pattern.score` | ICD-11 borderline pattern: mean of nine descriptors | (c) total of totals | mean of borderline.icd11.pattern.1-9 | No | (i) Tiferet | none |
| 149 | `borderline.cptsd.ptsd` | ITQ: ptsd | (n) produced by nothing | ITQ, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.cptsd.*]) |
| 150 | `borderline.cptsd.affect_dysregulation` | ITQ: affect dysregulation | (n) produced by nothing | ITQ, which the app does not ask | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 151 | `borderline.cptsd.negative_self_concept` | ITQ: negative self concept | (n) produced by nothing | ITQ, which the app does not ask | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 152 | `borderline.cptsd.disturbed_relationships` | ITQ: disturbed relationships | (n) produced by nothing | ITQ, which the app does not ask | — | (i) Tiferet | rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 153 | `borderline.cptsd.impairment` | ITQ: impairment | (n) produced by nothing | ITQ, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.cptsd.*]) |
| 154 | `borderline.bollas.turbulence_as_primary_object` | Bollas: turbulence as primary object | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-TURBULENCE; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 155 | `borderline.bollas.borderline_objects` | Bollas: borderline objects | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 156 | `borderline.bollas.widening_gyre` | Bollas: widening gyre | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-WIDENING; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 157 | `borderline.bollas.merger_through_affliction` | Bollas: merger through affliction | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-MERGER-AFFLICTION; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 158 | `borderline.bollas.fullness_and_emptiness` | Bollas: fullness and emptiness | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-FULLNESS-EMPTINESS; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 159 | `borderline.bollas.screen_objects_and_the_contractual_false_self` | Bollas: screen objects and the contractual false self | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-SCREEN-SELF; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 160 | `borderline.bollas.vertiginous_self` | Bollas: vertiginous self | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-VERTIGINOUS; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 161 | `borderline.bollas.catastrophe_affinity` | Bollas: catastrophe affinity | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-CATASTROPHE; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 162 | `borderline.bollas.retreat_and_return` | Bollas: retreat and return | (b) sum/mean of answers | 2 answers | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-RETREAT-RETURN; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 163 | `borderline.bollas.total` | Bollas constructs, mean | (c) total of totals | mean of the nine borderline.bollas.* constructs | No | (i) Tiferet | none (pattern only: map forms [borderline.bollas.*]; modules/insights/rules/borderline.json [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*]) |
| 164 | `borderline.features.1` | Borderline feature 1 (Southward & Cheavens) | (a) one answer | PAI-BOR item 1, scaled to 0-1 (without PAI-BOR: mapped from dcs/bollas answers) | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-FEATURE-1; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 165 | `borderline.features.2` | Borderline feature 2 (Southward & Cheavens) | (a) one answer | PAI-BOR item 2, scaled to 0-1 | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 166 | `borderline.features.3` | Borderline feature 3 (Southward & Cheavens) | (a) one answer | PAI-BOR item 3, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 167 | `borderline.features.4` | Borderline feature 4 (Southward & Cheavens) | (a) one answer | PAI-BOR item 4, scaled to 0-1 (without PAI-BOR: mapped from dcs/bollas answers) | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-FEATURE-4; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 168 | `borderline.features.5` | Borderline feature 5 (Southward & Cheavens) | (a) one answer | PAI-BOR item 5, scaled to 0-1 (without PAI-BOR: mapped from dcs/bollas answers) | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-FEATURE-5; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 169 | `borderline.features.6` | Borderline feature 6 (Southward & Cheavens) | (a) one answer | PAI-BOR item 6, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 170 | `borderline.features.7` | Borderline feature 7 (Southward & Cheavens) | (a) one answer | PAI-BOR item 7, scaled to 0-1 | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 171 | `borderline.features.8` | Borderline feature 8 (Southward & Cheavens) | (a) one answer | PAI-BOR item 8, scaled to 0-1 | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 172 | `borderline.features.9` | Borderline feature 9 (Southward & Cheavens) | (a) one answer | PAI-BOR item 9, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 173 | `borderline.features.10` | Borderline feature 10 (Southward & Cheavens) | (a) one answer | PAI-BOR item 10, scaled to 0-1 (without PAI-BOR: mapped from dcs/bollas answers) | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 174 | `borderline.features.11` | Borderline feature 11 (Southward & Cheavens) | (a) one answer | PAI-BOR item 11, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 175 | `borderline.features.12` | Borderline feature 12 (Southward & Cheavens) | (a) one answer | PAI-BOR item 12, scaled to 0-1 | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 176 | `borderline.features.13` | Borderline feature 13 (Southward & Cheavens) | (a) one answer | PAI-BOR item 13, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 177 | `borderline.features.14` | Borderline feature 14 (Southward & Cheavens) | (a) one answer | PAI-BOR item 14, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 178 | `borderline.features.15` | Borderline feature 15 (Southward & Cheavens) | (a) one answer | PAI-BOR item 15, scaled to 0-1 | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 179 | `borderline.features.16` | Borderline feature 16 (Southward & Cheavens) | (a) one answer | PAI-BOR item 16, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 180 | `borderline.features.17` | Borderline feature 17 (Southward & Cheavens) | (a) one answer | PAI-BOR item 17, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 181 | `borderline.features.18` | Borderline feature 18 (Southward & Cheavens) | (a) one answer | PAI-BOR item 18, scaled to 0-1 | — | (i) Tiferet | map motion; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 182 | `borderline.features.19` | Borderline feature 19 (Southward & Cheavens) | (a) one answer | PAI-BOR item 19, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 183 | `borderline.features.20` | Borderline feature 20 (Southward & Cheavens) | (a) one answer | PAI-BOR item 20, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 184 | `borderline.features.21` | Borderline feature 21 (Southward & Cheavens) | (a) one answer | PAI-BOR item 21, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 185 | `borderline.features.22` | Borderline feature 22 (Southward & Cheavens) | (a) one answer | PAI-BOR item 22, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 186 | `borderline.features.23` | Borderline feature 23 (Southward & Cheavens) | (a) one answer | PAI-BOR item 23, scaled to 0-1 | — | (i) Tiferet | rule BL-FEATURE-23; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 187 | `borderline.features.24` | Borderline feature 24 (Southward & Cheavens) | (a) one answer | PAI-BOR item 24, scaled to 0-1 | — | (i) Tiferet | none (pattern only: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%]) |
| 188 | `borderline.paibor.total` | PAI-BOR total | (c) total of totals | the four PAI-BOR subscales (= the 24 items) | No | (i) Tiferet | none |
| 189 | `borderline.paibor.affective_instability` | PAI-BOR affective instability | (b) sum/mean of answers | 6 answers (PAI-BOR); the same 6 answers are also 6 borderline.features.* keys | — | (i) Tiferet | none |
| 190 | `borderline.paibor.identity_problems` | PAI-BOR identity problems | (b) sum/mean of answers | 6 answers (PAI-BOR); the same 6 answers are also 6 borderline.features.* keys | — | (i) Tiferet | none |
| 191 | `borderline.paibor.negative_relationships` | PAI-BOR negative relationships | (b) sum/mean of answers | 6 answers (PAI-BOR); the same 6 answers are also 6 borderline.features.* keys | — | (i) Tiferet | none |
| 192 | `borderline.paibor.self_harm` | PAI-BOR self harm | (b) sum/mean of answers | 6 answers (PAI-BOR); the same 6 answers are also 6 borderline.features.* keys | — | (i) Tiferet | none |
| 193 | `borderline.states.anxiety` | Related state: anxiety | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 194 | `borderline.states.narcissistic` | Related state: narcissistic | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 195 | `borderline.states.ptsd` | Related state: ptsd | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 196 | `borderline.states.cptsd` | Related state: cptsd | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | none (pattern only: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.]) |
| 197 | `borderline.states.depressive` | Related state: depressive | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-DEPRESSIVE; pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 198 | `borderline.states.dissociative` | Related state: dissociative | (n) produced by nothing | GAD-7 / B-PNI / ITQ / PHQ-9 / DES-B, which the app does not ask | — | (i) Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 199 | `borderline.states.autistic_overlap` | Related state: autistic overlap | (f) same answers, another heading | raadsr.social_relatedness + raadsr.sensory_motor, each scaled against its cut point, averaged | No: RAADS-R scores read again under a Borderline heading | (ii) Tiferet: takes RAADS-R (Gevurah) alone | none (pattern only: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.]) |
| 200 | `borderline.flags.self_harm_positive` | Self-harm item marked | (g) banding | dcs.5a, dcs.5b (the answers behind dsm.5): either at 1 ("Rarely") or above | Yes: it looks at the higher of the two answers, which the mean in dsm.5 hides | (i) Tiferet | modules/descent/gather.py; modules/visualizer/resolver/binder.py; rule BL-SELF-HARM-MARKED; template BL-SELFHARM; template WHOLE-SELFHARM; pattern: modules/descent/gather.py [borderline.flags.*]; modules/visualizer/resolver/binder.py [borderline.flags.*]; modules/visualizer/resolver/motion.py [borderline.flags.*]; modules/visualizer/resolver/resolve.py [borderline.flags.*] |
| 201 | `borderline.sexual_avoidance` | Sexual avoidance (behaviour below desire) | (f) same answers, another heading | soir.desire_behavior_gap: the part below zero, scaled to 0-1 | No: the SOI-R gap read again, one side only | (ii) Tiferet: takes SOI-R (Netzach) alone | none (pattern only: map clarity [borderline.*]) |
| 202 | `borderline.feeds.pas.contact.state` | Feed pas.contact: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from PAS (Binah) | none |
| 203 | `borderline.feeds.pas.contact.value` | Feed pas.contact: value passed | (j) copy from another module | pas.contact_stability (or the PAS levels) | No: a copy | (ii) Tiferet: feed from PAS (Binah) | none |
| 204 | `borderline.feeds.pas.compensation.state` | Feed pas.compensation: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from PAS (Binah) | none |
| 205 | `borderline.feeds.pas.compensation.value` | Feed pas.compensation: value passed | (j) copy from another module | pas.*.compensation, compensation_state, primitive | No: a copy | (ii) Tiferet: feed from PAS (Binah) | none |
| 206 | `borderline.feeds.pas.digit_symbol.state` | Feed pas.digit_symbol: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from PAS (Binah) | none |
| 207 | `borderline.feeds.pas.digit_symbol.value` | Feed pas.digit_symbol: value passed | (j) copy from another module | pas.digit_symbol | No: a copy | (ii) Tiferet: feed from PAS (Binah) | none |
| 208 | `borderline.feeds.pas.regression.state` | Feed pas.regression: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from PAS (Binah) | none |
| 209 | `borderline.feeds.pas.regression.value` | Feed pas.regression: value passed | (j) copy from another module | a PAS regression value no key produces (so: fixed or empty) | No: a copy | (ii) Tiferet: feed from PAS (Binah) | map forms; map motion; modules/visualizer/resolver/motion.py; symbol solutio |
| 210 | `borderline.feeds.soir.behavior.state` | Feed soir.behavior: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from SOI-R (Netzach) | none |
| 211 | `borderline.feeds.soir.behavior.value` | Feed soir.behavior: value passed | (j) copy from another module | soir.behavior | No: a copy | (ii) Tiferet: feed from SOI-R (Netzach) | none |
| 212 | `borderline.feeds.soir.desire_behavior_gap.state` | Feed soir.desire_behavior_gap: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from SOI-R (Netzach) | none |
| 213 | `borderline.feeds.soir.desire_behavior_gap.value` | Feed soir.desire_behavior_gap: value passed | (j) copy from another module | soir.desire_behavior_gap | No: a copy | (ii) Tiferet: feed from SOI-R (Netzach) | none |
| 214 | `borderline.feeds.raadsr.social_relatedness.state` | Feed raadsr.social_relatedness: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from RAADS-R (Gevurah) | none |
| 215 | `borderline.feeds.raadsr.social_relatedness.value` | Feed raadsr.social_relatedness: value passed | (j) copy from another module | raadsr.social_relatedness | No: a copy | (ii) Tiferet: feed from RAADS-R (Gevurah) | none |
| 216 | `borderline.feeds.raadsr.sensory_motor.state` | Feed raadsr.sensory_motor: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from RAADS-R (Gevurah) | none |
| 217 | `borderline.feeds.raadsr.sensory_motor.value` | Feed raadsr.sensory_motor: value passed | (j) copy from another module | raadsr.sensory_motor | No: a copy | (ii) Tiferet: feed from RAADS-R (Gevurah) | none |
| 218 | `borderline.feeds.qcae.contagion_vs_perspective.state` | Feed qcae.contagion_vs_perspective: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from QCAE (Chesed) | none |
| 219 | `borderline.feeds.qcae.contagion_vs_perspective.value` | Feed qcae.contagion_vs_perspective: value passed | (j) copy from another module | qcae.emotion_contagion, qcae.perspective_taking (stability) | No: a copy | (ii) Tiferet: feed from QCAE (Chesed) | none |
| 220 | `borderline.feeds.anima_animus.projection.state` | Feed anima_animus.projection: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from Anima/Animus (Yesod) | none |
| 221 | `borderline.feeds.anima_animus.projection.value` | Feed anima_animus.projection: value passed | (j) copy from another module | anima_animus.polarity.gap | No: a copy | (ii) Tiferet: feed from Anima/Animus (Yesod) | map forms; symbol projection_alchemical |
| 222 | `borderline.feeds.anima_animus.stage.state` | Feed anima_animus.stage: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from Anima/Animus (Yesod) | none |
| 223 | `borderline.feeds.anima_animus.stage.value` | Feed anima_animus.stage: value passed | (j) copy from another module | anima_animus stage shares | No: a copy | (ii) Tiferet: feed from Anima/Animus (Yesod) | none |
| 224 | `borderline.feeds.jyotish.dasha.state` | Feed jyotish.dasha: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from Jyotish (Chokhmah) | none |
| 225 | `borderline.feeds.jyotish.dasha.value` | Feed jyotish.dasha: value passed | (j) copy from another module | jyotish.mahadasha and the lower periods | No: a copy | (ii) Tiferet: feed from Jyotish (Chokhmah) | none |
| 226 | `borderline.feeds.jyotish.sade_sati.state` | Feed jyotish.sade_sati: on / fixed / off | (m) bookkeeping / quality | borderline/feeds.py: whether the feed was on, fixed or off for this run | — | (ii) Tiferet: feed from Jyotish (Chokhmah) | none |
| 227 | `borderline.feeds.jyotish.sade_sati.value` | Feed jyotish.sade_sati: value passed | (j) copy from another module | jyotish.sade_sati_phase | No: a copy | (ii) Tiferet: feed from Jyotish (Chokhmah) | none |
| 228 | `journal.entries_count` | Entries | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SHORT-SPAN; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; rule WRITING-BOTH; rule WRITING-NONE; rule X-JOURNAL-BEFORE-SADE-SATI; ui/prototype/js/app.js |
| 229 | `journal.words` | Own words | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SHORT-SPAN; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; rule WRITING-BOTH; rule WRITING-NONE; rule X-JOURNAL-BEFORE-SADE-SATI; ui/prototype/js/app.js |
| 230 | `journal.quoted_words` | Quoted words | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 231 | `journal.mean_words` | Mean words per entry | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 232 | `journal.median_words` | Median words per entry | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 233 | `journal.max_words` | Longest entry (words) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 234 | `journal.first` | First entry (UTC) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 235 | `journal.last` | Last entry (UTC) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 236 | `journal.first_local` | First entry (local) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 237 | `journal.last_local` | Last entry (local) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 238 | `journal.span_days` | Days from first to last entry | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SHORT-SPAN; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; rule WRITING-BOTH; rule WRITING-NONE; rule X-JOURNAL-BEFORE-SADE-SATI; template WRITE-JOURNAL; ui/prototype/js/app.js |
| 239 | `journal.active_days` | Days with an entry | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 240 | `journal.max_gap_days` | Longest gap between entries (days) | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 241 | `journal.titled` | Entries with a title | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 242 | `journal.time_inferred` | Entries whose time was inferred | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 243 | `journal.with_quotes` | Entries with quoted material | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 244 | `journal.by_year` | Entries per year | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 245 | `journal.sources` | Journal sources | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 246 | `journal.conversations` | Distinct journals / blogs | (l) writing statistics | the journal entries (modules/intake/cli.py journal_stats) | — | (i) Hod | none |
| 247 | `consistency.divergences` | Flagged divergences (with prompt, explanation) | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | map clarity; modules/visualizer/resolver/fidelity.py; rule NEXT-CONSISTENCY-RUN; rule NEXT-DIVERGENCES; rule X-POLARITY-GAP-DIVERGENCES; server/examrunner/app.py; server/examrunner/runner.py; template CONS-SOME; ui/prototype/js/app.js; pattern: map clarity [consistency.*] |
| 248 | `consistency.count` | Divergences flagged | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | template CONS-NONE; template CONS-SOME; pattern: map clarity [consistency.*] |
| 249 | `consistency.unexplained` | Divergences without an explanation | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | template CONS-SOME; pattern: map clarity [consistency.*] |
| 250 | `consistency.severity` | Weighted size of flagged divergences | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: map clarity [consistency.*]) |
| 251 | `consistency.asked_once` | Answers derived under ask-once | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: map clarity [consistency.*]) |
| 252 | `consistency.compared` | Overlap groups compared | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: map clarity [consistency.*]) |
| 253 | `consistency.score.total` | Consistency score, all exams | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | modules/visualizer/resolver/fidelity.py; ui/prototype/js/app.js; pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 254 | `consistency.score.qcae` | Consistency score, qcae | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 255 | `consistency.score.raadsr` | Consistency score, raadsr | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 256 | `consistency.score.soir` | Consistency score, soir | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 257 | `consistency.score.pasq` | Consistency score, pasq | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 258 | `consistency.score.anima_animus` | Consistency score, anima_animus | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 259 | `consistency.score.jyotish` | Consistency score, jyotish | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 260 | `consistency.score.aacs` | Consistency score, aacs | (m) bookkeeping / quality | pairs of answers in the overlap groups (consistency check) | — | (ii) Da'at: consistency check over the answers of all exams | none (pattern only: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.]) |
| 261 | `intake.messages` | Messages in the chat export | (l) writing statistics | the chat export manifest | — | (i) Hod | rule INTAKE-VOLUME; rule WRITING-BOTH; rule WRITING-NONE |
| 262 | `intake.coverage` | Export coverage (complete / sample) | (m) bookkeeping / quality | the chat export manifest (complete or sample) | — | (i) Hod | rule INTAKE-SAMPLE |
| 263 | `intake.chunks_total` | Chunks exported | (l) writing statistics | the chat export manifest | — | (i) Hod | none |
| 264 | `intake.actors` | Actors (speakers) | (l) writing statistics | the chat export manifest | — | (i) Hod | rule INTAKE-VOLUME |
| 265 | `intake.span_days` | Days covered | (l) writing statistics | the chat export manifest | — | (i) Hod | rule INTAKE-VOLUME |
| 266 | `intake.first_day` | First day | (l) writing statistics | the chat export manifest | — | (i) Hod | template WRITE-CHAT |
| 267 | `intake.last_day` | Last day | (l) writing statistics | the chat export manifest | — | (i) Hod | template WRITE-CHAT |
| 268 | `intake.reactions` | Reactions | (n) produced by nothing | no built code writes it | — | (i) Hod | none |
| 269 | `intake.subject` | Which actor is the subject | (n) produced by nothing | no built code writes it | — | (i) Hod | none |
| 270 | `intake.subject_share` | Subject's share of the messages | (n) produced by nothing | no built code writes it | — | (i) Hod | none |
| 271 | `insights.active` | Insights that fired, by rank | (i) lookup / routing | profile keys each insight rule reads (182 rules) | No: rules applied to values already stored | (ii) Malkhut: insights engine over the whole gathered profile | none |
| 272 | `insights.unlock` | Exams that would unlock rules | (m) bookkeeping / quality | insights engine: exams that would let more rules run | — | (ii) Malkhut: insights engine over the whole gathered profile | none |
| 273 | `insights.blocked` | Rules blocked until a value is defined | (m) bookkeeping / quality | insights engine: rules waiting for a value to be defined | — | (ii) Malkhut: insights engine over the whole gathered profile | none |
| 274 | `symbol.active` | Active symbols (bindings matched) | (i) lookup / routing | profile keys each symbol binding reads (symbol lexicon) | No: a table match on values already stored | (ii) the letters: symbol bindings over the whole gathered profile | map clarity; map familiar; map forms; map metals; map style; modules/descent/gather.py; modules/visualizer/resolver/binder.py; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/resolve.py; modules/visualizer/resolver/style.py; modules/writeup/engine.py; modules/writeup/source.py; ui/prototype/js/app.js |
| 275 | `subject.birth.date` | Birth date | (a) one answer | one field on the About you screen | — | (i) Keter | map familiar |
| 276 | `subject.birth.time` | Birth clock time | (a) one answer | one field on the About you screen | — | (i) Keter | none |
| 277 | `subject.birth.time_uncertainty_min` | Birth time uncertainty (minutes) | (a) one answer | one field on the About you screen | — | (i) Keter | none |
| 278 | `subject.birth.place` | Birth place name | (a) one answer | one field on the About you screen | — | (i) Keter | none |
| 279 | `subject.birth.lat` | Birth latitude | (i) lookup / routing | subject.birth.place, through the GeoNames geocoder | No: the same place, as a map point | (i) Keter, with outside reference data (gazetteer, time-zone database) | map skybox; modules/visualizer/resolver/sky.py |
| 280 | `subject.birth.lon` | Birth longitude | (i) lookup / routing | subject.birth.place, through the GeoNames geocoder | No: the same place, as a map point | (i) Keter, with outside reference data (gazetteer, time-zone database) | map skybox; modules/visualizer/resolver/familiar.py; modules/visualizer/resolver/sky.py |
| 281 | `subject.birth.tz` | Birth time zone | (i) lookup / routing | subject.birth.place, through the time-zone provider | No: the zone of the place | (i) Keter, with outside reference data (gazetteer, time-zone database) | map skybox; modules/visualizer/resolver/sky.py |
| 282 | `subject.birth.geonameid` | GeoNames id of the place | (i) lookup / routing | subject.birth.place, through the GeoNames geocoder | No: the same place, as a map point | (i) Keter, with outside reference data (gazetteer, time-zone database) | none |
| 283 | `subject.birth.utc` | Birth instant in UTC | (i) lookup / routing | subject.birth.date + time + tz (birthtime.py) | No: the same moment in universal time | (i) Keter, with outside reference data (gazetteer, time-zone database) | none |
| 284 | `subject.birth.utc_offset` | UTC offset at birth | (i) lookup / routing | subject.birth.date + time + tz (birthtime.py) | No: the clock offset that date and place had | (i) Keter, with outside reference data (gazetteer, time-zone database) | none |
| 285 | `subject.birth.offset_source` | Where the offset came from | (m) bookkeeping / quality | birthtime.py, how the offset was found / how the tz database read the clock time | — | (i) Keter, with outside reference data (gazetteer, time-zone database) | none |
| 286 | `subject.birth.time_check` | tz database reading of the local time | (m) bookkeeping / quality | birthtime.py, how the offset was found / how the tz database read the clock time | — | (i) Keter, with outside reference data (gazetteer, time-zone database) | none |
| 287 | `subject.sex_at_birth` | Sex at birth | (a) one answer | one field on the About you screen | — | (i) Keter | map clarity; pattern: map skybox [subject.*]; modules/visualizer/resolver/fidelity.py [subject.*] |
| 288 | `subject.gender_identity` | Gender identity | (a) one answer | one field on the About you screen | — | (i) Keter | map clarity; pattern: map skybox [subject.*]; modules/visualizer/resolver/fidelity.py [subject.*] |
