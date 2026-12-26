# Why so many derived keys when we ask hundreds of questions

Internal document for the owner. It answers the first question of the eighteenth statement: "why
we have so many derived keys when we directly ask at least 250 questions", and goes through every
key for the nineteenth and twentieth statements.

**Which state this describes.** The working tree at commit `9aea7ce`: the axis registry
(`modules/profile/uprofile/registry/axes.json`) with **360 keys**, plus one key registered only
through a family pattern (`consistency.score.paibor`, see "Corrections after verification"), the exam definitions
(`modules/exams/defs/*.json`) and the scorers as they are now. That is the build before any reduction
is made. It is kept on branch `claude/pre-reduction-build`, which points at the same commit, so it can
be tested after the reduction. The earlier version of this document counted 288 keys: the registry at
commit `569c2de`, before 91 readings were registered under their home modules and 19 keys were taken
out (see "Changes since the earlier audit" at the end).

Every key is placed in exactly one category, and every key carries where it is made, who reads it
and one action. The full list is in the appendix.

**Corrections after verification (2026-12-13).** Two verifiers checked this audit against the code
after the third tree council. What changed here, each confirmed by reading the code or running a script
in `/tmp/claude-0/s/459751242621/scratchpad/reduce/verify/`:

- **One key was missing.** `consistency.score.paibor` is made by the consistency check when PAI-BOR
  answers are compared (`paibor_score.py`), and the fidelity resolver reads it with every other
  `consistency.score.*` key. It is registered only through the family `consistency.score.*` (status
  "proposed"), so the registry's 360 named keys did not include it. The table now has **361** rows; it
  is WORK OUT on Bet, like the other scores.
- **The three Jyotish period lists are ESSENCE, not WORK OUT.** Rebuilt from the Moon and the birth
  instant, they differ from the engine's lists by one or two days (`jy_asof.py`, `jy_md.py`), and on a
  boundary date that changes the running period (`jy_boundary.py`). They move from category (i) to (k).
- **`pas.normal_level` is read.** `modules/pas/supplement.py` tells from it that a Wechsler take is
  current, and the PAS formula is written from it. With it dropped, a later pasqc session writes over
  a Wechsler take's modification readings (`pas_nl_drop.py`). It moves from REMOVE to WORK OUT.
- **The 24 PAI-BOR answers become answer rows**, like every other questionnaire's answers, and
  `borderline.features.1`–`24` become WORK OUT. Today a feature is either an answer (rescaled) or, for
  items 1, 4, 5 and 10 when PAI-BOR was not taken, a mean of DSM and Bollas answers; one key cannot be
  both kinds.
- **The self-harm flag is WORK OUT** once its two answers are stored (step 0b of `essence.md`), on the
  owner's twentieth statement, item 2. Until then it is stored as now. It is no longer DOUBTFUL.
- **Rows whose "made from" or readers were wrong:** the running periods are also read by Borderline's
  `jyotish.dasha` feed (recorded only), so 30 WORK OUT keys are read at Tiferet, not 27;
  `consistency.count` and `compared` are read by the trace on `consistency.check.run` (in memory);
  `consistency.unexplained` by `modules/consistency/cli.py`; `qcae.total` and `raadsr.total` by the
  store's query tool and its tests; `journal.span_days` is in days to 2 places, not whole days;
  `borderline.paibor.total` needs the 0–1 rescale undone and gives the high / low group the coordinate
  uses; the exam definitions name ICD-11 descriptors 4 and 9 as the `profile_key` of four answers;
  `babylonian.frame.lat` reads the latitude of the birth observation the engine ran on; the SOI-R norm
  position was not "ruled" at the take by the data-chain review, which offered two fixes.

The counts below are those of the corrected table.

## The answer in short

A person who takes every exam answers between **393 and 398 scored questions**. Those answers do
not each become a key. They are added up into the published scores of each questionnaire, and that
gives **130 keys straight from answers**: 34 single answers and 96 sums or means. On top of these
sit **102 keys computed from other keys**: totals of totals, the same answers read again under a
second heading, copies, bands, rankings, differences, counts, lookups and routing results. Of those
102, **6 are new values made where data from two spheres meets**; the others restate values that are
already there or could be rebuilt from them. The remaining 129 keys are not made from answers: 50
are the chart engines' readings of the sky, 25 are counts of the person's writing, 26 are
bookkeeping, and 28 have nothing that produces them.

Measured against the twentieth statement (each sphere stores only its answers; sums of answers are
worked out where they are read): a person holds at most **333** values today. If every reduction
below is made, **118** stay: 80 essence (the "About you" and routing answers kept as keys, and what the
sky or the page directly says), 9 made where spheres meet, 23 bookkeeping and 6 doubtful cases left
for you. **54** are removed outright because nothing reads them, and **161** are worked out at the
passage where they are read.

There is a condition. The essence of a questionnaire is its answers, and today most takes do not
store their answers: QCAE, RAADS-R, SOI-R and AACS do, PAS, Anima / Animus and Borderline do not. All
answers are kept, but in the exam runner's own store, not with the take. Before the sums of PAS,
Anima / Animus and Borderline can stop being stored, their answers (up to 272 per person, the 24
PAI-BOR answers included) have to be stored with the take. See "What a take stores besides its keys".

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

### Where the 361 keys come from

| Category | How the key comes to exist | Keys |
| --- | --- | --- |
| (a) | One answer, passed through | 34 |
| (b) | A sum or mean of several answers | 96 |
| | **Straight from answers, (a) + (b)** | **130** |
| (c) | A total of other totals, or a mix of other keys | 26 |
| (d) | A difference between two other values | 6 |
| (e) | A count of other values over a line | 8 |
| (f) | The same answers read again under another heading | 9 |
| (g) | A number cut into bands (a category) | 9 |
| (h) | A ranking of other keys | 3 |
| (i) | A lookup or routing result from other answers or keys | 33 |
| (j) | A copy of another value | 8 |
| | **Computed from other keys, (c) to (j)** | **102** |
| (k) | Computed by a chart engine from the birth moment, needing the ephemeris | 50 |
| (l) | Statistics of the person's writing | 25 |
| (m) | Bookkeeping, configuration or data quality | 26 |
| (n) | Listed, but nothing produces it | 28 |
| | **Total** | **361** |

What the 130 answer-based keys are made of:

- **(a) 34 single answers.** The 24 PAI-BOR items, each kept as its own key
  (`borderline.features.1`–`24`, the item scaled to 0–1); 4 Anima/Animus routing answers (sex now,
  orientation, own presentation, partner presentation); 6 "About you" fields.
- **(b) 96 sums and means.** PAS 31: the nine PAS readings, the three compensation states, contact
  stability, Digit Symbol and the Normal Level, and 16 working values registered from the side block
  (the share of PASQ answers choosing the first pole, the scaled PASQB count, the pasqc means, the
  awareness and defended-tension means). Anima / Animus 27: 8 stage shares, 8 stage means, self and
  observer polarity, each observer's polarity, 8 type modes. Borderline 24: the 9 DSM criteria, the 9
  Bollas constructs, ICD-11 descriptors 4 and 9, the 4 PAI-BOR subscales. QCAE 6 (five subscales and
  perspective-taking stability), RAADS-R 4, SOI-R 3, AACS 1.

Taken with the counts above: about 398 answers go into 130 keys. The step from questions to keys is
still a **compression**, not an expansion. Most individual answers are not keys at all; only the 24
PAI-BOR items, the 4 routing answers and the "About you" fields survive one by one.

### The 102 keys computed from other keys, largest reason first

**(i) Lookups and routing: 33.**

- Jyotish 9: the running major period, sub-period and sub-sub-period, the running sub-sub-period's
  dates, Sade Sati phase, dhaiya and Sade Sati cycles (all read from the engine's period lists,
  Saturn's transits and a date), and the compass direction of the rising point and the height of the
  ecliptic (worked from the stored angles and the latitude). The three period lists themselves are
  the engine's (k).
- Anima / Animus 8: the six routing steps, the operative figure and the step that decided.
- The birth place turned into a map point, a GeoNames id and a time zone, and the birth time turned
  into universal time and an offset (6 `subject.birth.*` keys).
- Babylonian 5: the birth-month eclipse's kind, land and Jupiter (picked from the stored list of
  eclipses), the omens (looked up in `omens.json`), and what the frame rests on (from the input level).
- PAS 3: the contact-instability, repression and regression signals (`modules/pas/signals.py`).
- The fired insights and the active symbols.

**(c) Totals of totals and mixes of keys: 26.**

- Consistency 10: the severity and the nine consistency scores (the total and one per exam, PAI-BOR's
  included), all worked from the stored list of comparisons.
- SOI-R 5: the global score and the four norm positions.
- QCAE 4: cognitive, affective and total empathy, and the contagion-against-perspective signal.
- Borderline 4: the coordinate, the ICD-11 pattern score, the Bollas mean, the PAI-BOR total.
- RAADS-R 2: the total and the autistic-overlap signal. PAS 1: stress, the mean of the four PAS signals.

**(f) The same answers read again under another heading: 9.** 7 of the 9 ICD-11 borderline pattern
descriptors are the DSM criteria under their ICD-11 name (`borderline.icd11.pattern.1` is the same
number as `borderline.dsm.1`, and so on for 2, 3, 5, 6, 7 and 8); Ketu's position is Rahu's plus 180
degrees; the PAS formula is the Normal Level and the nine PAS readings written as one string.

**(g) A number cut into bands: 9.** The Jyotish rising sign, Moon sign and birth nakshatra, the
Babylonian Sun and Moon signs (each already a field of the stored position); the PAS episodic signal
(Digit Symbol at its extremes); the anima and animus face (the sign of the face score); the
self-harm flag (either self-harm answer at "Rarely" or above).

**(j) Copies: 8.** Sex at birth and gender identity copied into the Anima/Animus inputs from "About
you"; the Babylonian frame's latitude (the birth latitude); the Babylonian "Moon sign uncertain" (a
field of the stored Moon position); the four published SOI-R norm means (values of the published
table).

**(e) Counts over a line: 8.** The DSM count; the ICD-11 count; whether any routing step disagrees,
and which; whether the Babylonian span covers more than one day; the consistency count of flagged
divergences, of unexplained ones, and of comparisons made.

**(d) Differences: 6.** Cognitive minus affective empathy (`qcae.split`); SOI-R behaviour minus
desire; self minus observer polarity; the two face scores (positive less negative); the Moon's
waxing (Moon less Sun under 180 degrees).

**(h) Rankings: 3.** The dominant, auxiliary and inferior type mode.

### Which of them add nothing new

Of the 102 keys computed from other keys:

- **6 are new values made where spheres meet**: the Borderline coordinate (Tiferet), the three SOI-R
  norm positions read by the insights (SOI-R's answers meet the birth date and sex from Keter), the
  fired insights (Malkhut) and the active symbols (the letters).
- **1 keeps something a stored key hides**: `borderline.flags.self_harm_positive` looks at the higher
  of the two self-harm answers; `borderline.dsm.5` keeps only their mean. It adds nothing to the two
  answers themselves.
- **6 bring in outside reference data**: the birth-place and birth-time lookups (gazetteer and
  time-zone database).
- **The other 89 restate** values that are already stored, or that could be rebuilt from stored
  values. Some lose information on the way (a band keeps less than the longitude).

Outside the derived group, a few more keys repeat values that are already present, though they are
counted in their own categories above:

- The 16 PAS working values and the 8 Anima/Animus stage means are steps on the way to readings that
  are also stored.
- 4 writing statistics can be rebuilt from other writing statistics: mean words per entry, the
  journal span, and the first and last entry in local time. The chat span likewise.
- When both chart engines run, the 7 Babylonian planet positions are the same bodies at the same
  moment as Jyotish's, in a different sidereal frame. When only the birth date is known, Jyotish does
  not run and the Babylonian positions are the only ones.

## What this says about the design

- **The scorers follow each questionnaire's published scoring tree.** QCAE's 31 answers give five
  subscales, then two branches, then a total; RAADS-R gives four subscales and a total; SOI-R three
  facets and a global score; PAI-BOR four subscales and a total. Every level of each tree is
  registered as a key. That accounts for most of the totals of totals.
- **Registering the side blocks added working values.** The 91 readings registered under their home
  modules include 24 intermediate means (PAS and Anima / Animus) that nothing reads, and the seven
  signals Borderline reads, now kept by PAS, QCAE and RAADS-R.
- **Borderline is read under several frameworks at once.** Borderline holds 96 of the 361 keys: 24
  single answers (PAI-BOR), 24 sums of answers, 25 slots with no producer (their instruments are not
  asked), 9 feed switches (bookkeeping), 7 re-reads of the DSM criteria under the ICD-11 heading, 4
  totals, 2 counts and 1 band.
- **The system has no axes of its own.** Every psychological key is a node in one published
  instrument's tree or a re-reading of one.
- **The answers are kept, but not where the reading is.** Every answer of every session is in the
  exam runner's store; only four modules keep them with their take. The profile, which every reader
  downstream reads, holds sums instead.

## What a take stores besides its keys (statement 20)

Method: one full battery (all ten exams, then PAI-BOR) with fixed answers and full birth data was run
through the real app in its test harness, and every stored take was listed: its values, its response
rows, its side block (`extra`) and its windows. Script:
`/tmp/claude-0/s/459751242621/scratchpad/reduce/probe_store.py`. The code was read for the rest.

**Where the answers are.** The exam runner's store (`server/examrunner`, table `answer`) keeps every
answer of every session: one row per session, exam and item, with the answer, the RAADS-R "before 16"
part, whether it was skipped, which other answer filled it under ask-once, the pole a PAS item was
shown with, its revision and its times. The pipeline already reads earlier sessions' answers from it
to re-score Borderline and the perspective-under-arousal block. The profile store has its own place
for answers (table `response`), used by three modules.

| Module (sphere) | Answers kept with the take | Can every key be worked out from the take alone? | What would be missing |
| --- | --- | --- | --- |
| QCAE (Chesed) | All 31 answers and the 6 perspective-under-arousal answers, as response rows | Yes | Nothing |
| RAADS-R (Gevurah) | All 80 answers with the period chosen, the item score and the subscale, and the 12 cover fields as entered; in the side block (`extra.items`, `extra.cover`), not as response rows | Yes | Nothing (they are in the side block, not in the answer table) |
| SOI-R (Netzach) | All 9 answers, as response rows | The facets, yes. The norm positions also need the birth date and sex (Keter) and the published table | Nothing of its own |
| AACS (Yesod) | All 6 answers, as response rows | Yes | Nothing |
| PAS (Binah) | No answers. The side block keeps counts per dimension (PASQ: answered and choosing the first pole; PASQB: answered and compensated), the pasqc band per dimension and the contact-stability value, and the poles used; the Wechsler form is in the take's metadata | Only the primitive and compensation readings (from the counts). Not the modification means, awareness, defended tension, compensation states, the Normal Level, Digit Symbol or the Wechsler readings | 70 PASQ answers (a copy sits in the consistency take's side block), 36 PASQB answers and up to 3 pole choices, 10 Wechsler subtest scores, 15 pasqc answers, 12 pasqbs answers and the pole each was worded from: up to 146 |
| Anima / Animus (Yesod) | Four routing answers are keys (`input.*`); sex at birth and gender identity are copies of "About you". The side block keeps the routing step order, the observer count, the item status and the scorer's settings | No: the routing outcome yes, the stage shares, faces, polarity and type modes no | 6 self-polarity answers, 32 stage answers, 24 type-mode answers: 62; and each observer's 6 answers |
| Borderline (Tiferet) | PAI-BOR's 24 answers are keys (`borderline.features.*`, reversed where keyed so and scaled 0–1, so the answer can be read back). The side block keeps the scorer version, the formula used, the flag rule, feature sources and labels | No: not the DSM criteria, the ICD-11 descriptors, the Bollas constructs or the flag. The coordinate also needs the feeds | 18 DSM answers, 4 ICD-11 answers, 18 Bollas answers: 40 |
| Consistency (Da'at) | A copy of every answer it compared, in the side block (in the probe: AACS 6, Anima/Animus 5, PASQ 70, QCAE 31, RAADS-R 92 with the cover, SOI-R 9, Jyotish 1) | Yes, with the overlap registry and the decisions | Nothing; these are copies of other spheres' answers |
| Jyotish (Chokhmah), Babylonian (Hod) | No answers; the side block keeps the birth input the engine ran on (local and universal time, latitude, longitude; Babylonian also the zone and the zodiac setting) only when the take has no pointer to the birth observation (X18 of `docs/OPEN-ITEMS.md`), the metadata the as-of date | Yes, by running the engine again with the ephemeris | Nothing |
| About you (Keter) | The birth record and the two demographic fields, in the runner's store; the take holds the `subject.birth.*` keys | Yes | Nothing |
| Journal and chat intake (Hod) | Not written by the exam pipeline. The `journal.*` values come from `python3 -m intake stats --journal`, counted over entries kept in the intake store | From the intake store, yes | Nothing in the profile |

So: every reading can be worked out again from stored answers, but for PAS, Anima / Animus and
Borderline only from the exam runner's store, not from the take. Up to **272 answers** per person
(146 PAS, 62 Anima / Animus, 64 Borderline: 40 item answers and the 24 PAI-BOR answers as given) would
have to be stored with their takes before their sums stop being stored.

## Where each key is made, and who reads it (statements 19 and 20)

### Made where: 324 inside a sphere, 37 where spheres meet

Spheres are the stations of `modules/structure/tree.json` and the registry's `modules` list.

| Where spheres meet | Keys | What they are |
| --- | --- | --- |
| Da'at: the consistency check | 16 | every `consistency.*` key: answers from several exams compared |
| Netzach meets Keter: the SOI-R norm position | 13 | every `soir.norm.*` key: SOI-R's answers against the norm row chosen by the birth date and sex |
| Malkhut: insights | 3 | `insights.active`, `insights.unlock`, `insights.blocked` |
| Keter to Yesod and Hod: copies | 3 | sex at birth and gender identity copied into `anima_animus.input.*`; the birth latitude copied into `babylonian.frame.lat` |
| Tiferet: the Borderline coordinate | 1 | `borderline.coordinate` |
| The letters: symbols | 1 | `symbol.active` |

Notes on this split:

- Of the 37, only **9 are new values that must be made where the data meets**: the coordinate, the
  three norm positions the insights read, the consistency comparisons, divergences and ask-once
  record, the fired insights and the active symbols. The rest are counts and scores worked from the
  meeting's own record, provenance, table values or copies.
- The Borderline readings from its own questions are made inside Tiferet from its own answers only;
  no other module's value alters them (statement 17). The coordinate is the one place Borderline
  meets PAS, QCAE, RAADS-R and Jyotish.
- The chart keys are counted as inside Chokhmah: the engines' reading of the birth moment and place,
  which descend from Keter as that sphere's own input. The period keys also use an as-of date.
- The birth-place lookups are counted as inside Keter: they meet outside reference data (gazetteer,
  time-zone database), not another module.
- The Yesod gather (`modules/descent/gather.py`) makes no registered key. It raises
  `borderline.flags.self_harm_positive` through its gates, and `modules/descent/asof.py` re-reads the
  running periods and Saturn's status for another date from the stored lists.

### Who reads them

- **235 keys** are named exactly by at least one reader. **49 more** are reached only by a pattern
  such as `jyotish.positions.*` or `"pas.%s.primitive"`. **77** are read by nothing in the scanned
  paths.
- How this was counted: a script over every tracked file in `modules/insights` (rules and engine),
  `modules/visualizer/maps` and the resolver, `modules/writeup`, `modules/borderline`,
  `modules/descent`, `modules/consistency`, the symbol lexicon, `server/` and `ui/prototype/js`.
  Skipped: tests, the generated `ui/prototype/js/data.js`, `modules/polar` and `tools/explorer`.
  A match is the full key, not followed by a letter or digit. Comments and docstrings in code, and
  prose fields in JSON (`basis`, `note`, `when_text`, `reason`, fields starting with `_`), are not
  counted: a key named only in prose is not read. Borderline's own mentions of `borderline.*`, the
  server's of `subject.*`, the consistency module's of `consistency.*` and the insights engine's of
  `insights.*` are where those keys are written, not readers. The overlap council's files, the
  overlap registry and the insights' label and threshold tables name keys without reading their
  values, so they are not counted. Script:
  `/tmp/claude-0/s/459751242621/scratchpad/reduce/readers.py`.
- Readers that build a key's name in code were found by hand and added: the insights engine's
  `bab_date` and `bab_eclipse` (the Babylonian calendar keys and eclipses), its SOI-R norm functions,
  the fidelity resolver's `consistency.score.<exam>`, the state ranking in rule `BL-STATE-TOP` and
  template `BL-TOPSTATE`, and Borderline's feeds, which read the PAS readings, QCAE subscales and
  RAADS-R subscales through `pas/signals.py`, `qcae/signals.py` and `raadsr/signals.py`.
- Limits: a pattern reader may test only one member. `borderline.ampd.*` in the forms map and the
  alchemy lexicon tests Antagonism only; `borderline.bollas.*` and `borderline.cptsd.*` test named
  constructs; the clarity map's namespace inputs (`qcae.*`, `pas.*`) declare what it may read, and its
  rules name the keys they use. These were checked by hand for every key marked REMOVE. A reader built
  at run time from a pattern the scan does not know would not be seen.

## What can be reduced

One row for every registry key, with one action:

- **ESSENCE**: the person's answer, or what the sky or the page directly says. Stays stored.
- **REMOVE**: made inside the sphere, it restates what is there, and nothing reads it.
- **WORK OUT AT THE PASSAGE** (WORK OUT in the table): made inside the sphere from its essence, and
  something further down reads it. It is worked out there, at the moment of transformation, and is not
  stored. The places it is read are named.
- **MADE WHERE SPHERES MEET** (MEET): made where data passes from one sphere to another and has to
  meet other data. Stays stored.
- **BOOKKEEPING**: dates, versions, provenance, the record of how a value was made. Stays stored.
- **DOUBTFUL**: the code does not settle it. Left untouched for you.

Sums and means of answers are WORK OUT or REMOVE like any other value made from the essence. Keys that
nothing produces get the action they would need if their instrument were asked; they hold no value
now or after.

| Action | Keys | of which produced today | of which nothing produces |
| --- | --- | --- | --- |
| ESSENCE | 80 | 80 | 0 |
| WORK OUT AT THE PASSAGE | 172 | 161 | 11 |
| REMOVE | 71 | 54 | 17 |
| BOOKKEEPING | 23 | 23 | 0 |
| MADE WHERE SPHERES MEET | 9 | 9 | 0 |
| DOUBTFUL | 6 | 6 | 0 |
| **Total** | **361** | **333** | **28** |

How the actions fall by category: (a) is 10 ESSENCE and 24 WORK OUT (the PAI-BOR features); (k) is all
ESSENCE (50); (b) is 65 WORK OUT and 31 REMOVE; (c) 16 WORK OUT, 6 REMOVE, 4 MEET; (g) 9 WORK OUT; (i)
25 WORK OUT, 2 MEET, 6 DOUBTFUL; (l) 20 ESSENCE, 2 WORK OUT, 3 REMOVE; (m) 23 BOOKKEEPING and 3 MEET;
(n) 17 REMOVE and 11 WORK OUT.

By module:

| Module | ESSENCE | WORK OUT | REMOVE | MEET | BOOKKEEPING | DOUBTFUL |
| --- | --- | --- | --- | --- | --- | --- |
| Borderline | 0 | 55 | 31 | 1 | 9 | 0 |
| Anima / Animus | 4 | 34 | 13 | 0 | 0 | 0 |
| Babylonian | 33 | 11 | 0 | 0 | 4 | 0 |
| PAS | 0 | 21 | 16 | 0 | 0 | 0 |
| Jyotish | 17 | 13 | 0 | 0 | 1 | 0 |
| Journal | 15 | 1 | 3 | 0 | 0 | 0 |
| SOI-R | 0 | 8 | 2 | 3 | 4 | 0 |
| Consistency | 0 | 11 | 2 | 3 | 0 | 0 |
| About you | 6 | 0 | 0 | 0 | 2 | 6 |
| QCAE | 0 | 10 | 1 | 0 | 0 | 0 |
| Chat intake | 5 | 1 | 3 | 0 | 1 | 0 |
| RAADS-R | 0 | 6 | 0 | 0 | 0 | 0 |
| Insights | 0 | 0 | 0 | 1 | 2 | 0 |
| AACS | 0 | 1 | 0 | 0 | 0 | 0 |
| Symbols | 0 | 0 | 0 | 1 | 0 | 0 |

Where the 172 WORK OUT keys are read (a key can be read in several places): Malkhut, in the scene
maps (118), the insights (125), the write-up (83) and the prototype screen (36); the letters, in the
symbol bindings (38); Da'at, in clarity and fidelity (56); **Tiferet, by the Borderline coordinate
(30)**; Yesod, by the gather (6: the as-of reader's five Jyotish keys and the raised self-harm flag);
the server, when it words the next PAS supplement from the current primitive pole (3); and the PAS
function itself (1: the Normal Level). 97 are read only at Malkhut and the letters.

The 30 read at Tiferet are what descends to Borderline's mixing point: the nine PAS readings, the
three compensation states, contact stability, Digit Symbol and the five PAS signals; three QCAE
subscales and the QCAE signal; two RAADS-R subscales and the autistic-overlap signal; and the Jyotish
Sade Sati phase and the three running periods (recorded, not applied to the score). Borderline's `feeds.py` can already work every
signal out from its source values (`feeds.computed`); today it prefers the stored key when one is
there. After the change it reads each signal from the opened home vessel, and `feeds.computed` is used
only for a feed whose state is "fixed" (`essence.md` §3.1).

What the 54 removals are (produced today, nothing reads them): the 16 PAS working values (16); the 8 Anima/Animus stage means,
the 2 face scores, each observer's polarity and the 2 copied inputs (13); the 9 ICD-11 descriptors,
the ICD-11 count and score, the Bollas mean, the PAI-BOR total and its 4 subscales (17); the journal's
mean words and first and last entry in local time (3); the consistency severity and number compared
(2); the SOI-R global norm position and global norm mean (2); the QCAE total (1).

### The totals

| | Values |
| --- | --- |
| Keys registered (360 by name, 1 through a family) | 361 |
| Produced by nothing (instruments not asked, and 3 chat fields no code writes) | 28 |
| **Values a person holds today**, at most (someone who takes everything, with full birth data, journal and chat) | **333** |
| removed: nothing reads them | 54 |
| worked out at the passage where they are read | 161 |
| **Values held if every reduction is made** | **118** |

118 = 80 essence + 9 made where spheres meet + 23 bookkeeping + 6 doubtful.

The 333 counts `consistency.score.paibor`, which a person holds when PAI-BOR answers are compared; the
battery run of "What a take stores" did not produce it, so that run held at most 332.

The 80 essence values are 10 single answers (the 6 "About you" fields and 4 routing answers), 50 chart
readings and 20 writing counts. The answers of the questionnaires whose sums are worked out would be
stored as answers, not as keys: today 132 answers are already stored with their takes (QCAE 37, RAADS-R
80, SOI-R 9, AACS 6); up to 272 more would be added (PAS 146, Anima / Animus 62, Borderline 64: its 40
item answers and the 24 PAI-BOR answers as given, which today are kept only rescaled, as keys). The 28
empty slots can also leave the registry; that changes no value a person holds.

### Where "possible" is doubtful

The six DOUBTFUL keys, left untouched:

**Decided by delegation (2026-12-13, T16 of `docs/OPEN-ITEMS.md`): kept stored, as Keter's givens.** Worked out
later, the zone and the instant could move with the time-zone data, and the place form the person gave is not kept;
so the six stay stored as they are. Undo: "mark the six worked out".


- **`subject.birth.lat`, `lon`, `geonameid`.** The server accepts a place as a GeoNames id, a search
  text or a name with a point. Which of these the person gave is not kept as a separate answer, so the
  code does not say whether the point, the gazetteer entry or the typed name is the essence.
- **`subject.birth.tz`.** A lookup from the point, but its result depends on the time-zone provider
  and its version. Worked out later, it could give another zone than the one the birth time was read in.
- **`subject.birth.utc`, `utc_offset`.** Made from date, time and zone, but they fix the birth moment
  as it was read on the day; a changed time-zone database could give another moment later. The skybox
  map and `sky.py` read `utc`.
- **`borderline.flags.self_harm_positive`** was doubtful here, because the two answers it is made
  from are not stored with the take today. Corrected after verification: once step 0b of `essence.md`
  stores them, it is worked out on Resh at every opening, whatever the gates decide, and the gather
  keeps raising it as you ruled; until then it is stored as now (your twentieth statement, item 2).

Judgement calls that were made, not left open. Each is an inference; what it rests on is given:

- **Chart readings.** A chart key is ESSENCE when it needs the ephemeris (the positions, the angles,
  the eclipses, rise and set, the heliacal events, Saturn's transits, the Babylonian calendar date).
  It is worked out when it can be rebuilt exactly from stored values without the ephemeris: signs and
  nakshatras (already fields of the stored positions), Ketu, the running periods (from the engine's
  lists), Sade Sati phase and cycles, the rising point's direction, the Moon's waxing, the eclipse of
  the birth month, the omens. The test is mine. It rests on the code: `modules/descent/asof.py`
  already lays out sub-periods and Saturn's status from the lists, the skybox map already computes the
  waxing from the elongation (`sky.moon.waxing: "e < 180"`) and the Babylonian frame from the stored
  angles, and the insights engine already reads the eclipse from the stored list.
- **Writing counts.** The journal and chat counts that cannot be rebuilt from other counts are
  treated as what the page directly says (ESSENCE). The entries themselves are kept in the intake
  store, outside the profile. If you count the entries as the essence, these 20 become WORK OUT or
  REMOVE too.
  **Decided by delegation (2026-12-13, T11 of `docs/OPEN-ITEMS.md`): the entries are the essence.**
  The journal take keeps its entries as answer rows. Of the 15 journal counts, the 2 that are read
  (`journal.entries_count`, `journal.words`) are WORK OUT and the 13 that nothing reads are REMOVE;
  the table below says so. The 5 chat counts stay ESSENCE for now: the store reads the chat export's
  manifest, which gives the counts and the chunk files but not the messages, so there is nothing to
  work them out from (`intake.span_days` is worked out from the first and last day, as before).
- **The SOI-R norm positions** are MADE WHERE SPHERES MEET: SOI-R's answers meet the birth date and
  sex from Keter and a published table. The data-chain review (finding 6) offered two fixes, computed
  once at the take or worked out when read; the code took the first (`docs/ARCHITECTURE.md`, since
  2026-12-12). Which one stands is now the owner's (third tree council, corrections, C4). The row it was read from (sex, age group, outside the table, refused) is kept as its
  bookkeeping; the published means are worked out from the table where the insights read them.
  **Corrected (2026-12-19, decided by delegation, T8 of `docs/OPEN-ITEMS.md`): WORK OUT on Tzadi.** The SOI-R take keeps a
  pointer to the About you birth date and sex it was scored with (`about_you_from`), and the norm position and its
  bookkeeping (`soir.norm.sex`, `group`, `age_outside_table`, `refused`, `z.behavior`, `z.attitude`, `z.desire`) are worked
  out from SOI-R's answers and those pointed-to facts. Old takes keep what they stored. Applied with group 3 of
  `essence.md`'s build plan.
- **`raadsr.total`** is worked out like any sum, though the published cut point is set on it.
- **`babylonian.omens`** is worked out, though the module's documentation calls the omen matches the
  reading's content: they are a table lookup over values already stored.
  **Corrected (2026-12-13, decided by delegation, X13 of `docs/OPEN-ITEMS.md`): ESSENCE, held stored.** The omen
  rules also read the heliacal events around the reading, the Moon's latitude speed at the reading and at the
  window's ends, and the watch; these need the ephemeris and a take does not keep them. By the chart test above,
  a key the engine makes from more than is stored is essence. Applied with group 2 of `essence.md`'s build plan.
- **`borderline.features.1`–`24`** are WORK OUT (corrected after verification): the PAI-BOR answers
  are stored as answer rows, and each feature is the answer reversed where keyed and rescaled. When
  PAI-BOR is not taken, features 1, 4, 5 and 10 are means of DSM and Bollas answers; one key could not
  be both an answer and a reading. An old take's stored feature is read as stored.
- **The alias pairs** (old Bollas and CPTSD names, and three others) are not stored twice: they are
  names in the registry for older readers. A take stores only the canonical names (checked in the
  probe).

### For the code work

The REMOVE and WORK OUT rows fall into six groups by module, with no module in two groups. The
order is a proposal: the first group is small, has both kinds of row and few readers, and sets the
pattern; Borderline comes last because its feeds read the PAS, QCAE and RAADS-R signals that those
groups stop storing, worked out when their vessels are opened.

| Order | Group | REMOVE | WORK OUT | Distinct readers |
| --- | --- | --- | --- | --- |
| 1 | Da'at and Hod: consistency, journal, chat intake | 8 | 13 | 15 |
| 2 | The chart engines: Jyotish and Babylonian | 0 | 24 | 90 |
| 3 | Questionnaire sums: QCAE, RAADS-R, SOI-R, AACS | 3 | 25 | 95 |
| 4 | Anima / Animus | 13 | 34 | 62 |
| 5 | PAS | 16 | 21 | 72 |
| 6 | Borderline (Tiferet), on its own | 31 | 55 | 67 |

The counts include the keys nothing produces today (11 in group 6 WORK OUT, 14 in group 6 REMOVE, 3 in
group 1 REMOVE). Groups 3 to 6 depend on storing the answers with the take first.

### The table

"Cat." is the category letter of the table "Where the 361 keys come from". The reader count is the
number of distinct readers found; the appendix names them.

| Key | Plain name | Cat. | Action | Reader and place, or reason |
| --- | --- | --- | --- | --- |
| `jyotish.lagna` | Lagna: sign rising at birth | (g) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (11 readers) |
| `jyotish.moon_sign` | Moon sign | (g) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (10 readers) |
| `jyotish.janma_nakshatra` | Birth nakshatra (Moon's lunar mansion) | (g) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (6 readers) |
| `jyotish.positions.Sun` | Sun: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Moon` | Moon: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Mars` | Mars: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Mercury` | Mercury: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Jupiter` | Jupiter: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Venus` | Venus: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.Saturn` | Saturn: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.RahuMean` | Rahu (mean node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.RahuTrue` | Rahu (true node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.positions.KetuMean` | Ketu (mean node + 180°): sidereal longitude (sign, nakshatra, pada, retrograde) | (f) | **WORK OUT** | read at Malkhut: scene (2 readers) |
| `jyotish.positions.Asc` | Ascendant: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) | ESSENCE | The vector also carries sign, nakshatra and pada fields cut from the longitude |
| `jyotish.mahadasha` | Running major period lord | (i) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (49 readers). Modules/descent/asof.py already re-reads these for another date |
| `jyotish.antardasha` | Running sub-period lord | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; Yesod: gather; the letters: symbols (32 readers). Modules/descent/asof.py already re-reads these for another date |
| `jyotish.pratyantardasha` | Running sub-sub-period lord | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; Yesod: gather (13 readers). Modules/descent/asof.py already re-reads these for another date |
| `jyotish.sade_sati_phase` | Sade Sati phase now | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; Yesod: gather; the letters: symbols (28 readers). Modules/descent/asof.py already re-reads it for another date |
| `jyotish.dhaiya` | Dhaiya (Saturn 4th / 8th from Moon) now | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; Yesod: gather; the letters: symbols (11 readers). Modules/descent/asof.py already re-reads it for another date |
| `jyotish.frame.ramc` | Right ascension of the meridian at birth | (k) | ESSENCE |  |
| `jyotish.frame.mc` | Midheaven longitude at birth | (k) | ESSENCE |  |
| `jyotish.frame.obliquity` | Obliquity of the ecliptic on the birth date | (k) | ESSENCE |  |
| `jyotish.frame.asc_azimuth` | Compass direction of the rising point | (i) | **WORK OUT** | read at Malkhut: scene (2 readers) |
| `jyotish.frame.ecliptic_tilt` | Height of the ecliptic's highest point | (i) | **WORK OUT** | read at Malkhut: scene (2 readers) |
| `jyotish.ayanamsa_deg` | Lahiri offset (sidereal frame) on the birth date | (m) | BOOKKEEPING |  |
| `jyotish.periods.mahadasha` | List of major periods | (k) | ESSENCE | Kept as essence after verification: rebuilt lists differ from the engine's by 1 or 2 days and change the running period on boundary dates |
| `jyotish.periods.antardasha` | List of sub-periods in the running major period | (k) | ESSENCE | Kept as essence after verification: rebuilt lists differ from the engine's by 1 or 2 days and change the running period on boundary dates |
| `jyotish.periods.pratyantardasha` | List of sub-sub-periods in the running sub-period | (k) | ESSENCE | Kept as essence after verification: rebuilt lists differ from the engine's by 1 or 2 days and change the running period on boundary dates |
| `jyotish.pratyantardasha_window` | Start and end of the running sub-sub-period | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (3 readers) |
| `jyotish.saturn.transits` | Saturn's stays in the signs around the natal Moon | (k) | ESSENCE | Needs the ephemeris; cannot be rebuilt from stored positions |
| `jyotish.saturn.sade_sati_cycles` | Sade Sati cycles | (i) | **WORK OUT** | read at Malkhut: scene; Yesod: gather (2 readers) |
| `babylonian.input_level` | Which birth inputs were given | (m) | BOOKKEEPING |  |
| `babylonian.sun_sign` | Babylonian Sun sign | (g) | **WORK OUT** | read at Malkhut: scene (3 readers) |
| `babylonian.moon_sign` | Babylonian Moon sign | (g) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (7 readers) |
| `babylonian.moon_sign_uncertain` | Moon may change sign within the birth window | (j) | **WORK OUT** | read at Malkhut: scene (3 readers) |
| `babylonian.positions.Moon` | Moon: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Sun` | Sun: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Jupiter` | Jupiter: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Venus` | Venus: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Mercury` | Mercury: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Saturn` | Saturn: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.positions.Mars` | Mars: Babylonian sidereal longitude | (k) | ESSENCE | The vector also carries sign and sign-range fields |
| `babylonian.month` | Babylonian month of the birth | (k) | ESSENCE |  |
| `babylonian.day` | Day of the Babylonian month | (k) | ESSENCE |  |
| `babylonian.eclipse.kind` | Eclipse within a month of birth | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up (4 readers). The insights engine already reads babylonian.eclipses (bab_eclipse) |
| `babylonian.eclipse.land` | Land the eclipse month concerns | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up (2 readers) |
| `babylonian.eclipse.jupiter_present` | Jupiter visible at the eclipse | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up (2 readers). The insights engine already reads babylonian.eclipses (bab_eclipse) |
| `babylonian.visibility.Jupiter` | Jupiter visible or not on the birth date | (k) | ESSENCE |  |
| `babylonian.visibility.Venus` | Venus visible or not on the birth date | (k) | ESSENCE |  |
| `babylonian.visibility.Mercury` | Mercury visible or not on the birth date | (k) | ESSENCE |  |
| `babylonian.visibility.Saturn` | Saturn visible or not on the birth date | (k) | ESSENCE |  |
| `babylonian.visibility.Mars` | Mars visible or not on the birth date | (k) | ESSENCE |  |
| `babylonian.omens` | Omens whose protasis the birth sky meets | (i) | ESSENCE | X13 of `docs/OPEN-ITEMS.md` (2026-12-13, decided by delegation): the omen rules read heliacal events, the Moon's latitude speed and the watch, which a take does not keep; held stored. Read at Malkhut: insights; Malkhut: write-up (10 readers) |
| `babylonian.ayanamsa_deg` | Sidereal offset on the reading date | (m) | BOOKKEEPING |  |
| `babylonian.reading_utc` | Instant the sky was read for | (m) | BOOKKEEPING |  |
| `babylonian.window` | Span the birth can fall in | (m) | BOOKKEEPING |  |
| `babylonian.calendar.se_year` | Seleucid Era year of the birth | (k) | ESSENCE |  |
| `babylonian.calendar.intercalary` | Birth month is a repeated month | (k) | ESSENCE |  |
| `babylonian.calendar.day_uncertain` | The span covers more than one Babylonian day | (e) | **WORK OUT** | read at Malkhut: insights (1 reader) |
| `babylonian.calendar.dates` | Every Babylonian day the span covers | (k) | ESSENCE |  |
| `babylonian.lunar_three.na_day` | Day of the month's NA (full-moon moonset) | (k) | ESSENCE |  |
| `babylonian.lunar_three.kur_day` | Day of the month's KUR (last crescent) | (k) | ESSENCE |  |
| `babylonian.lunar_three.prev_month_days` | Length of the month before | (k) | ESSENCE |  |
| `babylonian.moon.illuminated` | Moon's lit fraction | (k) | ESSENCE |  |
| `babylonian.moon.waxing` | Moon waxing | (d) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `babylonian.moon.age_days` | Days since the new moon | (k) | ESSENCE |  |
| `babylonian.solstice_equinox` | Nearest solstice or equinox | (k) | ESSENCE |  |
| `babylonian.eclipses` | Eclipses within a month of the birth | (k) | ESSENCE |  |
| `babylonian.normal_stars` | Positions of the Normal Stars | (k) | ESSENCE |  |
| `babylonian.rise_set` | Sun and Moon rise and set on the birth day | (k) | ESSENCE |  |
| `babylonian.visibility_event.Jupiter` | Jupiter: nearest heliacal event | (k) | ESSENCE |  |
| `babylonian.visibility_event.Venus` | Venus: nearest heliacal event | (k) | ESSENCE |  |
| `babylonian.visibility_event.Mercury` | Mercury: nearest heliacal event | (k) | ESSENCE |  |
| `babylonian.visibility_event.Saturn` | Saturn: nearest heliacal event | (k) | ESSENCE |  |
| `babylonian.visibility_event.Mars` | Mars: nearest heliacal event | (k) | ESSENCE |  |
| `babylonian.frame.known` | What the horizon frame rests on (full / place / date) | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `babylonian.frame.ramc` | Right ascension of the meridian at the reading | (k) | ESSENCE |  |
| `babylonian.frame.obliquity` | Obliquity of the ecliptic on the reading date | (k) | ESSENCE |  |
| `babylonian.frame.lat` | Latitude the frame was computed for | (j) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `pas.ei.primitive` | E–I (intellectual) primitive level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; server: scoring the next take; the letters: symbols (29 readers) |
| `pas.ei.compensation` | E–I (intellectual) compensation level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (22 readers) |
| `pas.ei.modification` | E–I (intellectual) modification level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (16 readers) |
| `pas.rf.primitive` | R–F (emotional) primitive level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; server: scoring the next take; the letters: symbols (29 readers) |
| `pas.rf.compensation` | R–F (emotional) compensation level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (23 readers) |
| `pas.rf.modification` | R–F (emotional) modification level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (15 readers) |
| `pas.au.primitive` | A–U (social) primitive level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; server: scoring the next take; the letters: symbols (27 readers) |
| `pas.au.compensation` | A–U (social) compensation level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (23 readers) |
| `pas.au.modification` | A–U (social) modification level | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (16 readers) |
| `pas.digit_symbol` | Digit Symbol reading | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate (18 readers) |
| `pas.normal_level` | Normal Level (NL29) | (b) | **WORK OUT** | read at Binah: the PAS function itself (2 readers). Corrected after verification: not removable; with it dropped, a later pasqc session writes the modification readings over a Wechsler take (verify/pas_nl_drop.py) |
| `pas.formula` | PAS formula string, e.g. 15.1(EccF+ucAcc+) | (f) | **WORK OUT** | read at Malkhut: prototype screen; Malkhut: write-up (2 readers) |
| `pas.ei.compensation_state` | E–I (intellectual) compensation state | (b) | **WORK OUT** | read at Malkhut: write-up; Tiferet: Borderline coordinate (2 readers) |
| `pas.rf.compensation_state` | R–F (emotional) compensation state | (b) | **WORK OUT** | read at Malkhut: write-up; Tiferet: Borderline coordinate (2 readers) |
| `pas.au.compensation_state` | A–U (social) compensation state | (b) | **WORK OUT** | read at Malkhut: write-up; Tiferet: Borderline coordinate (2 readers) |
| `pas.contact_stability` | Contact stability | (b) | **WORK OUT** | read at Malkhut: write-up; Tiferet: Borderline coordinate (2 readers) |
| `pas.ei.first_pole_share` | E-I: share of PASQ answers choosing the first pole | (b) | **REMOVE** | nothing reads it |
| `pas.rf.first_pole_share` | R-F: share of PASQ answers choosing the first pole | (b) | **REMOVE** | nothing reads it |
| `pas.au.first_pole_share` | A-U: share of PASQ answers choosing the first pole | (b) | **REMOVE** | nothing reads it |
| `pas.hl.first_pole_share` | H-L items: share choosing the first pole | (b) | **REMOVE** | nothing reads it |
| `pas.ei.compensation_scaled` | E-I: PASQB compensated answers, scaled to 12 | (b) | **REMOVE** | nothing reads it |
| `pas.rf.compensation_scaled` | R-F: PASQB compensated answers, scaled to 12 | (b) | **REMOVE** | nothing reads it |
| `pas.au.compensation_scaled` | A-U: PASQB compensated answers, scaled to 12 | (b) | **REMOVE** | nothing reads it |
| `pas.ei.modification_score` | E-I: pasqc mean | (b) | **REMOVE** | nothing reads it |
| `pas.rf.modification_score` | R-F: pasqc mean | (b) | **REMOVE** | nothing reads it |
| `pas.au.modification_score` | A-U: pasqc mean | (b) | **REMOVE** | nothing reads it |
| `pas.ei.awareness` | E-I: awareness (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.rf.awareness` | R-F: awareness (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.au.awareness` | A-U: awareness (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.ei.defended_tension` | E-I: defended tension (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.rf.defended_tension` | R-F: defended tension (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.au.defended_tension` | A-U: defended tension (pasqbs mean) | (b) | **REMOVE** | nothing reads it |
| `pas.contact_instability` | PAS contact instability signal | (i) | **WORK OUT** | read at Tiferet: Borderline coordinate (1 reader). Borderline's feeds.py already computes it from the feed value when a feed is fixed (feeds.computed) |
| `pas.repression` | PAS repression signal | (i) | **WORK OUT** | read at Tiferet: Borderline coordinate (1 reader). Borderline's feeds.py already computes it (feeds.computed) |
| `pas.episodic` | PAS episodic signal | (g) | **WORK OUT** | read at Tiferet: Borderline coordinate (1 reader). Borderline's feeds.py already computes it (feeds.computed) |
| `pas.regression` | PAS regression toward the primitive | (i) | **WORK OUT** | read at Malkhut: scene; Tiferet: Borderline coordinate; the letters: symbols (6 readers). Borderline's feeds.py already computes it (feeds.computed) |
| `pas.stress` | PAS stress (mean of the four signals) | (c) | **WORK OUT** | read at Tiferet: Borderline coordinate (1 reader). Borderline's feeds.py already computes it (feeds.computed) |
| `qcae.perspective_taking` | Perspective taking | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate (16 readers) |
| `qcae.online_simulation` | Online simulation | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers) |
| `qcae.cognitive` | Cognitive empathy | (c) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (17 readers) |
| `qcae.emotion_contagion` | Emotion contagion | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate; the letters: symbols (15 readers) |
| `qcae.peripheral_responsivity` | Peripheral responsivity | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers) |
| `qcae.proximal_responsivity` | Proximal responsivity | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up (7 readers) |
| `qcae.affective` | Affective empathy | (c) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (15 readers) |
| `qcae.total` | Total empathy | (c) | **REMOVE** | nothing reads it. A family pattern names its namespace (map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.]); checked: no read of this key; the store tests (uprofile/tests/test_durable.py, through the query tool and v_current) assert on it and must move to a stored key |
| `qcae.split` | Cognitive minus affective (each as share of its range) | (d) | **WORK OUT** | read at Malkhut: scene; Malkhut: write-up (3 readers) |
| `qcae.perspective_taking_stability` | Perspective-taking stability under arousal | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up; Tiferet: Borderline coordinate (3 readers) |
| `qcae.contagion_vs_perspective` | Contagion against perspective taking | (c) | **WORK OUT** | read at Tiferet: Borderline coordinate (2 readers). Borderline's feeds.py already computes it from the QCAE values when the feed is fixed |
| `raadsr.social_relatedness` | Autistic traits: social relatedness | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate (19 readers) |
| `raadsr.circumscribed_interests` | Autistic traits: circumscribed interests | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up (11 readers) |
| `raadsr.language` | Autistic traits: language | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up (10 readers) |
| `raadsr.sensory_motor` | Autistic traits: sensory-motor | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; Malkhut: write-up; Tiferet: Borderline coordinate (13 readers) |
| `raadsr.total` | Autistic traits: total | (c) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (11 readers). The published cut point is set on this sum |
| `raadsr.autistic_overlap` | Autistic overlap signal | (c) | **WORK OUT** | read at Tiferet: Borderline coordinate (1 reader). Borderline's feeds.py already computes it (feeds.computed) |
| `soir.behavior` | Sociosexual behaviour | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (22 readers) |
| `soir.attitude` | Sociosexual attitude | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (13 readers) |
| `soir.desire` | Sociosexual desire | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (21 readers) |
| `soir.global` | Sociosexual orientation, global | (c) | **WORK OUT** | read at Malkhut: scene; Malkhut: write-up (3 readers) |
| `soir.desire_behavior_gap` | Behaviour minus desire | (d) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `soir.norm.sex` | Norm row: sex | (m) | **WORK OUT** | Provenance of the norm position (T8, 2026-12-19: worked out from the answers the take points to) |
| `soir.norm.group` | Norm row: age group | (m) | **WORK OUT** | Provenance of the norm position (T8, 2026-12-19: worked out from the answers the take points to) |
| `soir.norm.age_outside_table` | Age outside the norm table | (m) | **WORK OUT** | Provenance of the norm position (T8, 2026-12-19: worked out from the answers the take points to) |
| `soir.norm.refused` | Why no norm position was read | (m) | **WORK OUT** | (T8, 2026-12-19: worked out from the answers the take points to) |
| `soir.norm.z.behavior` | Norm position of behavior (z) | (c) | **WORK OUT** | made where SOI-R's answers meet the subject's birth date and sex from Keter and the published table; data-chain finding 6 offered two fixes; the take-time one was taken (docs/ARCHITECTURE.md, since 2026-12-12) and T8 (2026-12-19) settled it Worked out on Tzadi since T8 (2026-12-19) from the answers the take points to. |
| `soir.norm.z.attitude` | Norm position of attitude (z) | (c) | **WORK OUT** | made where SOI-R's answers meet the subject's birth date and sex from Keter and the published table; data-chain finding 6 offered two fixes; the take-time one was taken (docs/ARCHITECTURE.md, since 2026-12-12) and T8 (2026-12-19) settled it Worked out on Tzadi since T8 (2026-12-19) from the answers the take points to. |
| `soir.norm.z.desire` | Norm position of desire (z) | (c) | **WORK OUT** | made where SOI-R's answers meet the subject's birth date and sex from Keter and the published table; data-chain finding 6 offered two fixes; the take-time one was taken (docs/ARCHITECTURE.md, since 2026-12-12) and T8 (2026-12-19) settled it Worked out on Tzadi since T8 (2026-12-19) from the answers the take points to. |
| `soir.norm.z.global` | Norm position of global (z) | (c) | **REMOVE** | nothing reads it. Made where SOI-R's answers meet the subject's birth date and sex from Keter and the published table; data-chain finding 6 offered two fixes; the take-time one was taken (docs/ARCHITECTURE.md, since 2026-12-12) and T8 (2026-12-19) settled it |
| `soir.norm.mean.behavior` | Published norm mean of behavior | (j) | **WORK OUT** | read at Malkhut: insights (1 reader). A table value: the insights can read it from norms.json given the stored row |
| `soir.norm.mean.attitude` | Published norm mean of attitude | (j) | **WORK OUT** | read at Malkhut: insights (1 reader). A table value: the insights can read it from norms.json given the stored row |
| `soir.norm.mean.desire` | Published norm mean of desire | (j) | **WORK OUT** | read at Malkhut: insights (1 reader). A table value: the insights can read it from norms.json given the stored row |
| `soir.norm.mean.global` | Published norm mean of global | (j) | **REMOVE** | nothing reads it |
| `anima_animus.input.sex_at_birth` | Sex at birth (copy of subject.sex_at_birth) | (j) | **REMOVE** | nothing reads it. The scorer can read subject.* directly |
| `anima_animus.input.sex_now` | Sex now | (a) | **WORK OUT** | X21 (2026-12-20, decided by delegation, statement 28): the answer row is its one home; the reading function makes the key again from it. Read at Da'at (clarity map), the forms and the symbol dimensions |
| `anima_animus.input.gender_identity` | Gender identity (copy of subject.gender_identity) | (j) | **REMOVE** | nothing reads it. The scorer can read subject.* directly |
| `anima_animus.input.orientation` | Sexual orientation | (a) | **WORK OUT** | X21 (2026-12-20, decided by delegation, statement 28): the answer row is its one home; the reading function makes the key again from it. Read at Da'at (clarity map), the forms and the symbol dimensions |
| `anima_animus.input.presentation` | Own presentation | (a) | **WORK OUT** | X21 (2026-12-20, decided by delegation, statement 28): the answer row is its one home; the reading function makes the key again from it. Read at Da'at (clarity map), the forms and the symbol dimensions |
| `anima_animus.input.partner_presentation` | Preferred partner presentation | (a) | **WORK OUT** | X21 (2026-12-20, decided by delegation, statement 28): the answer row is its one home; the reading function makes the key again from it. Read at Da'at (clarity map), the forms and the symbol dimensions |
| `anima_animus.figure.step.1` | Routing step 1's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.step.2` | Routing step 2's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.step.3` | Routing step 3's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.step.4` | Routing step 4's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.step.5` | Routing step 5's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.step.6` | Routing step 6's figure | (i) | **WORK OUT** | read at Malkhut: scene (1 reader) |
| `anima_animus.figure.operative` | Operative figure (anima / animus / both) | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (31 readers) |
| `anima_animus.figure.basis` | Which routing step decided | (i) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (3 readers) |
| `anima_animus.figure.divergent` | Some step gave the other figure | (e) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (14 readers) |
| `anima_animus.figure.divergent_steps` | Steps that gave the other figure | (e) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (2 readers) |
| `anima_animus.anima.stage.1` | Anima stage 1: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (14 readers) |
| `anima_animus.anima.stage.2` | Anima stage 2: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (9 readers) |
| `anima_animus.anima.stage.3` | Anima stage 3: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (10 readers) |
| `anima_animus.anima.stage.4` | Anima stage 4: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (11 readers) |
| `anima_animus.anima.face` | Anima face (positive / negative) | (g) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (12 readers) |
| `anima_animus.animus.stage.1` | Animus stage 1: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (12 readers) |
| `anima_animus.animus.stage.2` | Animus stage 2: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (8 readers) |
| `anima_animus.animus.stage.3` | Animus stage 3: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (9 readers) |
| `anima_animus.animus.stage.4` | Animus stage 4: share of the stage spread | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene; the letters: symbols (10 readers) |
| `anima_animus.animus.face` | Animus face (positive / negative) | (g) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (11 readers) |
| `anima_animus.polarity.self` | Masculine–feminine polarity, self-rated (TMF) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene (11 readers) |
| `anima_animus.polarity.observer` | Polarity as rated by an observer | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: scene (10 readers) |
| `anima_animus.polarity.gap` | Self minus observer polarity | (d) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up; the letters: symbols (21 readers) |
| `anima_animus.type.IS` | Type mode IS (introverted sensation) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.ES` | Type mode ES (extraverted sensation) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.IN` | Type mode IN (introverted intuition) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.EN` | Type mode EN (extraverted intuition) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.IT` | Type mode IT (introverted thinking) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.ET` | Type mode ET (extraverted thinking) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.IF` | Type mode IF (introverted feeling) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.type.EF` | Type mode EF (extraverted feeling) | (b) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (3 readers) |
| `anima_animus.anima.stage_mean.1` | Anima stage 1 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.anima.stage_mean.2` | Anima stage 2 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.anima.stage_mean.3` | Anima stage 3 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.anima.stage_mean.4` | Anima stage 4 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.animus.stage_mean.1` | Animus stage 1 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.animus.stage_mean.2` | Animus stage 2 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.animus.stage_mean.3` | Animus stage 3 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.animus.stage_mean.4` | Animus stage 4 mean | (b) | **REMOVE** | nothing reads it |
| `anima_animus.anima.face_score` | Anima face score (positive less negative) | (d) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [anima_animus.anima.]); checked: no read of this key |
| `anima_animus.animus.face_score` | Animus face score (positive less negative) | (d) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [anima_animus.animus.]); checked: no read of this key |
| `anima_animus.polarity.observer_scores` | Each observer's polarity | (b) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [anima_animus.polarity.]); checked: no read of this key |
| `anima_animus.type.dominant` | Type mode ranked dominant | (h) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (6 readers) |
| `anima_animus.type.auxiliary` | Type mode ranked auxiliary | (h) | **WORK OUT** | read at Malkhut: prototype screen; Malkhut: write-up (2 readers) |
| `anima_animus.type.inferior` | Type mode ranked inferior | (h) | **WORK OUT** | read at Malkhut: insights; Malkhut: prototype screen; Malkhut: scene; Malkhut: write-up (8 readers) |
| `aacs.continuum` | Masculine–feminine placement (direct) | (b) | **WORK OUT** | read at Malkhut: insights (2 readers) |
| `borderline.coordinate` | Borderline coordinate (composite) | (c) | **MEET** | the one mixing point (statement 17): Borderline's answers meet what descends to Tiferet |
| `borderline.dsm.1` | DSM criterion 1: frantic efforts to avoid abandonment | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (9 readers) |
| `borderline.dsm.2` | DSM criterion 2: unstable, intense relationships | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (11 readers) |
| `borderline.dsm.3` | DSM criterion 3: identity disturbance | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (11 readers) |
| `borderline.dsm.4` | DSM criterion 4: impulsivity | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (11 readers) |
| `borderline.dsm.5` | DSM criterion 5: self-harm / suicidal behaviour | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (10 readers) |
| `borderline.dsm.6` | DSM criterion 6: affective instability | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (9 readers) |
| `borderline.dsm.7` | DSM criterion 7: chronic emptiness | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (11 readers) |
| `borderline.dsm.8` | DSM criterion 8: intense anger | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (10 readers) |
| `borderline.dsm.9` | DSM criterion 9: stress-related paranoia or dissociation | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up; the letters: symbols (10 readers) |
| `borderline.dsm.count` | DSM criteria at or above 0.5 | (e) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: scene (11 readers) |
| `borderline.ampd.identity` | AMPD Section III: identity | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]); checked: no read of this key |
| `borderline.ampd.self_direction` | AMPD Section III: self direction | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]); checked: no read of this key |
| `borderline.ampd.empathy` | AMPD Section III: empathy | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]); checked: no read of this key |
| `borderline.ampd.intimacy` | AMPD Section III: intimacy | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]); checked: no read of this key |
| `borderline.ampd.negative_affectivity` | AMPD Section III: negative affectivity | (n) | **WORK OUT** | read at Malkhut: scene (2 readers). Nothing produces it today: holds no value |
| `borderline.ampd.antagonism` | AMPD Section III: antagonism | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (3 readers). Nothing produces it today: holds no value |
| `borderline.ampd.disinhibition` | AMPD Section III: disinhibition | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*]); checked: no read of this key |
| `borderline.icd11.severity` | ICD-11 PD severity | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.icd11.pattern.1` | ICD-11 borderline pattern descriptor 1 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.2` | ICD-11 borderline pattern descriptor 2 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.3` | ICD-11 borderline pattern descriptor 3 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.4` | ICD-11 borderline pattern descriptor 4 | (b) | **REMOVE** | nothing reads it. Modules/exams/defs/borderline_pas.json names it as the profile_key of icd11bp.1-4; the generated items.json must file those answers under their own items, not this key |
| `borderline.icd11.pattern.5` | ICD-11 borderline pattern descriptor 5 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.6` | ICD-11 borderline pattern descriptor 6 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.7` | ICD-11 borderline pattern descriptor 7 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.8` | ICD-11 borderline pattern descriptor 8 | (f) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.9` | ICD-11 borderline pattern descriptor 9 | (b) | **REMOVE** | nothing reads it. Modules/exams/defs/borderline_pas.json names it as the profile_key of icd11bp.1-4; the generated items.json must file those answers under their own items, not this key |
| `borderline.icd11.pattern.count` | ICD-11 borderline pattern: descriptors ≥ 0.5 | (e) | **REMOVE** | nothing reads it |
| `borderline.icd11.pattern.score` | ICD-11 borderline pattern: mean of nine descriptors | (c) | **REMOVE** | nothing reads it. The coordinate computes its ICD-11 component itself |
| `borderline.cptsd.ptsd` | ITQ: ptsd | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.cptsd.*]); checked: no read of this key |
| `borderline.cptsd.affect_dysregulation` | ITQ: affect dysregulation | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (3 readers). Nothing produces it today: holds no value |
| `borderline.cptsd.negative_self_concept` | ITQ: negative self concept | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (3 readers). Nothing produces it today: holds no value |
| `borderline.cptsd.disturbed_relationships` | ITQ: disturbed relationships | (n) | **WORK OUT** | read at Malkhut: insights (1 reader). Nothing produces it today: holds no value |
| `borderline.cptsd.impairment` | ITQ: impairment | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (map forms [borderline.cptsd.*]); checked: no read of this key |
| `borderline.bollas.turbulence_as_primary_object` | Bollas: turbulence as primary object | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.borderline_objects` | Bollas: borderline objects | (b) | **WORK OUT** | read at Malkhut: write-up (1 reader) |
| `borderline.bollas.widening_gyre` | Bollas: widening gyre | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.merger_through_affliction` | Bollas: merger through affliction | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.fullness_and_emptiness` | Bollas: fullness and emptiness | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.screen_objects_and_the_contractual_false_self` | Bollas: screen objects and the contractual false self | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.vertiginous_self` | Bollas: vertiginous self | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.catastrophe_affinity` | Bollas: catastrophe affinity | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.retreat_and_return` | Bollas: retreat and return | (b) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (4 readers) |
| `borderline.bollas.total` | Bollas constructs, mean | (c) | **REMOVE** | nothing reads it. A family pattern names its namespace (map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*]); checked: no read of this key |
| `borderline.features.1` | Borderline feature 1 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (6 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.2` | Borderline feature 2 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.3` | Borderline feature 3 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.4` | Borderline feature 4 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (6 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.5` | Borderline feature 5 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (7 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.6` | Borderline feature 6 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.7` | Borderline feature 7 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.8` | Borderline feature 8 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (6 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.9` | Borderline feature 9 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.10` | Borderline feature 10 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (4 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.11` | Borderline feature 11 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (4 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.12` | Borderline feature 12 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (6 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.13` | Borderline feature 13 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.14` | Borderline feature 14 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.15` | Borderline feature 15 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (6 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.16` | Borderline feature 16 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.17` | Borderline feature 17 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.18` | Borderline feature 18 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene (4 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.19` | Borderline feature 19 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (4 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.20` | Borderline feature 20 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (5 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.21` | Borderline feature 21 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.22` | Borderline feature 22 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.23` | Borderline feature 23 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (4 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.features.24` | Borderline feature 24 (Southward & Cheavens) | (a) | **WORK OUT** | read at Malkhut: insights (3 readers). Corrected after verification: the raw PAI-BOR answers are stored as answer rows like every other questionnaire; an old take's stored feature is read as stored |
| `borderline.paibor.total` | PAI-BOR total | (c) | **REMOVE** | nothing reads it. Not stored, but the scorer reads the total in memory for the high / low group that sets the centrality weights in the coordinate |
| `borderline.paibor.affective_instability` | PAI-BOR affective instability | (b) | **REMOVE** | nothing reads it |
| `borderline.paibor.identity_problems` | PAI-BOR identity problems | (b) | **REMOVE** | nothing reads it |
| `borderline.paibor.negative_relationships` | PAI-BOR negative relationships | (b) | **REMOVE** | nothing reads it |
| `borderline.paibor.self_harm` | PAI-BOR self harm | (b) | **REMOVE** | nothing reads it |
| `borderline.states.anxiety` | Related state: anxiety | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers). Nothing produces it today: holds no value |
| `borderline.states.narcissistic` | Related state: narcissistic | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers). Nothing produces it today: holds no value |
| `borderline.states.ptsd` | Related state: ptsd | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers). Nothing produces it today: holds no value |
| `borderline.states.cptsd` | Related state: cptsd | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up (2 readers). Nothing produces it today: holds no value |
| `borderline.states.depressive` | Related state: depressive | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers). Nothing produces it today: holds no value |
| `borderline.states.dissociative` | Related state: dissociative | (n) | **WORK OUT** | read at Malkhut: insights; Malkhut: scene; Malkhut: write-up (5 readers). Nothing produces it today: holds no value |
| `borderline.flags.self_harm_positive` | Self-harm item marked | (g) | **WORK OUT** | read at Malkhut: insights; Malkhut: write-up; Yesod: gather (4 readers). Corrected after verification: worked out on Resh from dcs.5a and dcs.5b at every opening, whatever the gates decide, once step 0b stores the two answers; stored as now until then; the gather keeps raising it through closed gates |
| `borderline.pid5bf.detachment` | PID-5-BF detachment | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.pid5bf.psychoticism` | PID-5-BF psychoticism | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.msi_bpd.count` | MSI-BPD: items answered yes | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.msi_bpd.criteria` | MSI-BPD: criteria with a yes | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.itq.ptsd_met` | ITQ: PTSD met | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.itq.cptsd_met` | ITQ: complex PTSD met | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value |
| `borderline.feeds.pas.contact.state` | Feed pas.contact: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.pas.compensation.state` | Feed pas.compensation: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.pas.digit_symbol.state` | Feed pas.digit_symbol: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.pas.regression.state` | Feed pas.regression: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.raadsr.social_relatedness.state` | Feed raadsr.social_relatedness: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.raadsr.sensory_motor.state` | Feed raadsr.sensory_motor: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.qcae.contagion_vs_perspective.state` | Feed qcae.contagion_vs_perspective: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.jyotish.dasha.state` | Feed jyotish.dasha: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `borderline.feeds.jyotish.sade_sati.state` | Feed jyotish.sade_sati: on / fixed / off | (m) | BOOKKEEPING | The record of how the coordinate was made |
| `journal.entries_count` | Entries | (l) | **WORK OUT** | the entries are the essence (T11 of docs/OPEN-ITEMS.md); counted from them when the vessel is opened |
| `journal.words` | Own words | (l) | **WORK OUT** | the entries are the essence (T11 of docs/OPEN-ITEMS.md); counted from them when the vessel is opened |
| `journal.quoted_words` | Quoted words | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.mean_words` | Mean words per entry | (l) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [journal.]); checked: no read of this key |
| `journal.median_words` | Median words per entry | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.max_words` | Longest entry (words) | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.first` | First entry (UTC) | (l) | **REMOVE** | no reader reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them. Read only to make `journal.span_days` for a journal take stored before its entries were kept |
| `journal.last` | Last entry (UTC) | (l) | **REMOVE** | no reader reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them. Read only to make `journal.span_days` for a journal take stored before its entries were kept |
| `journal.first_local` | First entry (local) | (l) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [journal.]); checked: no read of this key |
| `journal.last_local` | Last entry (local) | (l) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [journal.]); checked: no read of this key |
| `journal.span_days` | Days from first to last entry | (l) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: insights; Malkhut: prototype screen; Malkhut: write-up (8 readers) |
| `journal.active_days` | Days with an entry | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.max_gap_days` | Longest gap between entries (days) | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.titled` | Entries with a title | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.time_inferred` | Entries whose time was inferred | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.with_quotes` | Entries with quoted material | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.by_year` | Entries per year | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.sources` | Journal sources | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `journal.conversations` | Distinct journals / blogs | (l) | **REMOVE** | nothing reads it; the entries are the essence (T11 of docs/OPEN-ITEMS.md), so it can be counted from them |
| `consistency.divergences` | Flagged divergences (with prompt, explanation) | (m) | **MEET** | made at Da'at, where answers from several exams meet |
| `consistency.comparisons` | Every comparison made, with its size | (m) | **MEET** | made at Da'at, where answers from several exams meet |
| `consistency.count` | Divergences flagged | (e) | **WORK OUT** | read at Malkhut: write-up (3 readers) |
| `consistency.unexplained` | Divergences without an explanation | (e) | **WORK OUT** | read at Malkhut: write-up (2 readers) |
| `consistency.severity` | Weighted size of flagged divergences | (c) | **REMOVE** | nothing reads it. A family pattern names its namespace (modules/insights/engine.py [consistency.]); checked: no read of this key |
| `consistency.asked_once` | Answers derived under ask-once | (m) | **MEET** | made at Da'at, where answers from several exams meet |
| `consistency.compared` | Overlap groups compared | (e) | **REMOVE** | nothing reads it. Nothing reads the stored key; the trace on consistency.check.run reads it from the in-memory result, so run() keeps computing it in memory and only the stored take leaves it out |
| `consistency.score.total` | Consistency score, all exams | (c) | **WORK OUT** | read at Da'at: clarity and fidelity; Malkhut: prototype screen (2 readers) |
| `consistency.score.qcae` | Consistency score, qcae | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.raadsr` | Consistency score, raadsr | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.soir` | Consistency score, soir | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.pasq` | Consistency score, pasq | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.anima_animus` | Consistency score, anima_animus | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.jyotish` | Consistency score, jyotish | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.aacs` | Consistency score, aacs | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader) |
| `consistency.score.paibor` | Consistency score: PAI-BOR | (c) | **WORK OUT** | read at Da'at: clarity and fidelity (1 reader). Registered only through the family consistency.score.* (status proposed), so it was outside the audit's 360 keys; found after verification (verify/paibor_score.py) |
| `intake.messages` | Messages in the chat export | (l) | ESSENCE | Judged a first reading of the page (the export's own manifest) |
| `intake.coverage` | Export coverage (complete / sample) | (m) | BOOKKEEPING |  |
| `intake.chunks_total` | Chunks exported | (l) | ESSENCE | Judged a first reading of the page (the export's own manifest) |
| `intake.actors` | Actors (speakers) | (l) | ESSENCE | Judged a first reading of the page (the export's own manifest) |
| `intake.span_days` | Days covered | (l) | **WORK OUT** | read at Malkhut: insights (1 reader) |
| `intake.first_day` | First day | (l) | ESSENCE | Judged a first reading of the page (the export's own manifest) |
| `intake.last_day` | Last day | (l) | ESSENCE | Judged a first reading of the page (the export's own manifest) |
| `intake.reactions` | Reactions | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (modules/insights/engine.py [intake.]); checked: no read of this key |
| `intake.subject` | Which actor is the subject | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (modules/insights/engine.py [intake.]); checked: no read of this key |
| `intake.subject_share` | Subject's share of the messages | (n) | **REMOVE** | nothing reads it. Nothing produces it today: holds no value; a family pattern names its namespace (modules/insights/engine.py [intake.]); checked: no read of this key |
| `insights.active` | Insights that fired, by rank | (i) | **MEET** | made at Malkhut, where every sphere's data meets |
| `insights.unlock` | Exams that would unlock rules | (m) | BOOKKEEPING |  |
| `insights.blocked` | Rules blocked until a value is defined | (m) | BOOKKEEPING |  |
| `symbol.active` | Active symbols (bindings matched) | (i) | **MEET** | made at the letters, where every sphere's data meets |
| `subject.birth.date` | Birth date | (a) | ESSENCE |  |
| `subject.birth.time` | Birth clock time | (a) | ESSENCE |  |
| `subject.birth.time_uncertainty_min` | Birth time uncertainty (minutes) | (a) | ESSENCE |  |
| `subject.birth.place` | Birth place name | (a) | ESSENCE |  |
| `subject.birth.lat` | Birth latitude | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.lon` | Birth longitude | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.tz` | Birth time zone | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.geonameid` | GeoNames id of the place | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.utc` | Birth instant in UTC | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.utc_offset` | UTC offset at birth | (i) | **DOUBTFUL** | kept stored as Keter's given (T16 of `docs/OPEN-ITEMS.md`, 2026-12-13); see the doubtful cases |
| `subject.birth.offset_source` | Where the offset came from | (m) | BOOKKEEPING |  |
| `subject.birth.time_check` | tz database reading of the local time | (m) | BOOKKEEPING |  |
| `subject.sex_at_birth` | Sex at birth | (a) | ESSENCE |  |
| `subject.gender_identity` | Gender identity | (a) | ESSENCE |  |

## Changes since the earlier audit

The earlier version counted 288 keys (commit `569c2de`). Since then (commit `46f85e9`):

- 91 readings that sat in takes' side blocks were registered under their home modules: Jyotish 12,
  Babylonian 26, PAS 21, QCAE 1, RAADS-R 1, SOI-R 12, Anima / Animus 11, Borderline 6, consistency 1.
- 19 keys were taken out: the 13 copied Borderline feed values, the 4 feed switches of the feeds that
  rise to Tiferet from below (SOI-R behaviour and gap, Anima/Animus projection and stage), the
  Borderline autistic-overlap state (now `raadsr.autistic_overlap`) and Borderline's sexual avoidance.
- Borderline was separated: criterion 4 no longer takes the SOI-R blend; AMPD empathy and intimacy
  come only from their own items (LPFS-BF, which is not asked, so nothing produces them now); the
  coordinate reads only what descends to Tiferet.

288 + 91 − 19 = 360; with the family-registered `consistency.score.paibor`, 361. Some categories were judged again under the fuller reading: the running Jyotish
periods, Sade Sati phase and dhaiya, and the Babylonian eclipse kind and Jupiter moved from (k) to (i),
and "Moon sign uncertain" from (k) to (j), because they can be rebuilt from stored values without the
ephemeris; the consistency counts and scores moved
from (m) to (e) and (c), because they are worked from the stored comparisons; the anima and animus
face moved from (b) to (g), now that the face scores are keys. The earlier outcome KEEP is split into
MEET, BOOKKEEPING and DOUBTFUL, and MOVE TO THE PASSAGE is now WORK OUT AT THE PASSAGE.

## Appendix: every key

Category letters as in the table "Where the 361 keys come from". "Made from" names the answers, the
keys or the source. "Sphere" is the sphere of the key's module. "Read by" lists the readers found as
described in "Who reads them"; "pattern" marks readers that name a family such as
`jyotish.positions.*` rather than the key, as the scan found them (not all of them read the key).

| # | Key | Plain name | Category | Made from | Sphere | Read by (working tree) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `jyotish.lagna` | Lagna: sign rising at birth | (g) banding | jyotish.positions.Asc (30-degree bands; already a field of the position) | Chokhmah | map clarity; map familiar; map metals; map skybox; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/sky.py; rule NEXT-BABYLONIAN-TO-JYOTISH; template BAB-WU-INTRO; template BAB-WU-NEXT; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 2 | `jyotish.moon_sign` | Moon sign | (g) banding | jyotish.positions.Moon (30-degree bands; already a field of the position) | Chokhmah | map clarity; map familiar; map forms; map metals; map skybox; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/sky.py; symbol luna; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 3 | `jyotish.janma_nakshatra` | Birth nakshatra (Moon's lunar mansion) | (g) banding | jyotish.positions.Moon (13 deg 20 min bands; already a field of the position) | Chokhmah | map clarity; map familiar; map skybox; modules/visualizer/resolver/sky.py; template TIME-CHART; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 4 | `jyotish.positions.Sun` | Sun: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map familiar; map forms; map metals; map skybox; symbol metal_gold; symbol sol; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 5 | `jyotish.positions.Moon` | Moon: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map familiar; map forms; map metals; map skybox; symbol luna; symbol metal_silver; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 6 | `jyotish.positions.Mars` | Mars: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map forms; map metals; map skybox; symbol metal_iron; symbol planet_mars; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 7 | `jyotish.positions.Mercury` | Mercury: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map forms; map metals; map skybox; symbol mercurius; symbol metal_quicksilver; symbol planet_mercury; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 8 | `jyotish.positions.Jupiter` | Jupiter: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map familiar; map forms; map metals; map skybox; symbol metal_tin; symbol planet_jupiter; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 9 | `jyotish.positions.Venus` | Venus: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map familiar; map forms; map metals; map skybox; symbol metal_copper; symbol planet_venus; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 10 | `jyotish.positions.Saturn` | Saturn: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map forms; map metals; map skybox; symbol metal_lead; symbol planet_saturn; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 11 | `jyotish.positions.RahuMean` | Rahu (mean node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map metals; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 12 | `jyotish.positions.RahuTrue` | Rahu (true node): sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 13 | `jyotish.positions.KetuMean` | Ketu (mean node + 180°): sidereal longitude (sign, nakshatra, pada, retrograde) | (f) same answers, another heading | jyotish.positions.RahuMean + 180 degrees | Chokhmah | map metals; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 14 | `jyotish.positions.Asc` | Ascendant: sidereal longitude (sign, nakshatra, pada, retrograde) | (k) chart engine | birth instant, latitude, longitude (Swiss Ephemeris, Lahiri) | Chokhmah | map familiar; map skybox; pattern: map clarity [jyotish.positions.*]; map forms [jyotish.positions.*]; modules/symbols/lexicon/alchemy.json [jyotish.positions.*]; modules/visualizer/resolver/fidelity.py [jyotish.positions.%]; ui/prototype/js/app.js [jyotish.positions.] |
| 15 | `jyotish.mahadasha` | Running major period lord | (i) lookup or routing | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Chokhmah | map clarity; map familiar; map forms; map metals; map motion; map skybox; map style; modules/borderline/feeds.py (feed jyotish.dasha, recorded only); modules/insights/engine.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; modules/visualizer/resolver/style.py; rule JY-AD; rule JY-BIRTH-TIME; rule JY-MD; rule JY-MD-AD-SAME; rule JY-MD-ENDS; rule JY-SATURN-DOUBLE; rule NEXT-JYOTISH-PERIODS; rule X-SATURN-SPLIT-COG; symbol cw_sleeping_venus; symbol dante_heaven_jupiter; symbol dante_heaven_mars; symbol dante_heaven_mercury; symbol dante_heaven_moon; symbol dante_heaven_saturn; symbol dante_heaven_sun; symbol dante_heaven_venus; symbol luna; symbol metal_copper; symbol metal_gold; symbol metal_iron; symbol metal_lead; symbol metal_quicksilver; symbol metal_silver; symbol metal_tin; symbol nigredo; symbol planet_jupiter; symbol planet_mars; symbol planet_mercury; symbol planet_saturn; symbol planet_venus; symbol senex; symbol sol; template TIME-MD; template TIME-MD-NOWIN; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 16 | `jyotish.antardasha` | Running sub-period lord | (i) lookup or routing | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Chokhmah | map familiar; map forms; map metals; map motion; map skybox; modules/borderline/feeds.py (feed jyotish.dasha, recorded only); modules/descent/asof.py; modules/visualizer/resolver/metal.py; rule JY-AD; rule JY-AD-ENDS-SOON; rule JY-MD-AD-SAME; rule JY-PD; rule NEXT-JYOTISH-PERIODS; rule X-RETAKE-AFTER-PERIOD-CHANGE; symbol cauda_pavonis; symbol dante_heaven_jupiter; symbol dante_heaven_mars; symbol dante_heaven_mercury; symbol dante_heaven_moon; symbol dante_heaven_saturn; symbol dante_heaven_sun; symbol dante_heaven_venus; symbol metal_copper; symbol metal_gold; symbol metal_iron; symbol metal_lead; symbol metal_quicksilver; symbol metal_silver; symbol metal_tin; template TIME-AD; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 17 | `jyotish.pratyantardasha` | Running sub-sub-period lord | (i) lookup or routing | the engine's period lists and the as-of date (the period holding the date; outside the stored sub-period lists, laid out as modules/descent/asof.py period_lists does) | Chokhmah | map forms; map metals; map motion; map skybox; modules/borderline/feeds.py (feed jyotish.dasha, recorded only); modules/descent/asof.py; modules/insights/profile.py; modules/visualizer/resolver/metal.py; rule JY-PD; rule JY-PD-ENDS-SOON; template TIME-PD; template WHOLE-TIMING; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 18 | `jyotish.sade_sati_phase` | Sade Sati phase now | (i) lookup or routing | jyotish.saturn.transits and the as-of date | Chokhmah | map forms; map metals; map motion; map skybox; modules/borderline/feeds.py; modules/descent/asof.py; modules/insights/profile.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; rule JY-SATURN-DOUBLE; rule JY-SS-NEXT; rule JY-SS-PHASE; rule X-CRITERIA-IN-SADE-SATI; rule X-DS-LOW-SADE-SATI; rule X-JOURNAL-BEFORE-SADE-SATI; symbol albedo; symbol metal_lead; symbol mortificatio; symbol nigredo; symbol planet_saturn; symbol putrefactio; symbol senex; template TIME-NOSADE; template TIME-SADE; template TIME-SADE-NOWIN; ui/prototype/js/app.js; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 19 | `jyotish.dhaiya` | Dhaiya (Saturn 4th / 8th from Moon) now | (i) lookup or routing | jyotish.saturn.transits and the as-of date | Chokhmah | map forms; map metals; map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; rule JY-DHAIYA; symbol metal_lead; template TIME-DHAIYA; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 20 | `jyotish.frame.ramc` | Right ascension of the meridian at birth | (k) chart engine | the ephemeris angles at the birth instant and place | Chokhmah | none; pattern: map skybox [jyotish.frame.*] |
| 21 | `jyotish.frame.mc` | Midheaven longitude at birth | (k) chart engine | the ephemeris angles at the birth instant and place | Chokhmah | map skybox; modules/visualizer/resolver/sky.py; pattern: map skybox [jyotish.frame.*] |
| 22 | `jyotish.frame.obliquity` | Obliquity of the ecliptic on the birth date | (k) chart engine | the ephemeris angles at the birth instant and place | Chokhmah | none; pattern: map skybox [jyotish.frame.*] |
| 23 | `jyotish.frame.asc_azimuth` | Compass direction of the rising point | (i) lookup or routing | jyotish.positions.Asc, jyotish.frame.mc / ramc / obliquity and the latitude of the birth observation the engine ran on, read through the take's pointer (jyotish.py frame()) | Chokhmah | map skybox; modules/visualizer/resolver/sky.py; pattern: map skybox [jyotish.frame.*] |
| 24 | `jyotish.frame.ecliptic_tilt` | Height of the ecliptic's highest point | (i) lookup or routing | jyotish.positions.Asc, jyotish.frame.mc / ramc / obliquity and the latitude of the birth observation the engine ran on, read through the take's pointer (jyotish.py frame()) | Chokhmah | map skybox; modules/visualizer/resolver/sky.py; pattern: map skybox [jyotish.frame.*] |
| 25 | `jyotish.ayanamsa_deg` | Lahiri offset (sidereal frame) on the birth date | (m) bookkeeping or quality | the Lahiri offset on the birth date: which sidereal frame the positions are in | Chokhmah | map familiar; map skybox; modules/visualizer/resolver/sky.py; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 26 | `jyotish.periods.mahadasha` | List of major periods | (k) chart engine | the engine's own list, as it computed it (its day-rounding comes from the full birth instant and cannot be rebuilt from the stored positions) | Chokhmah | map motion; map skybox; modules/descent/asof.py; pattern: modules/insights/engine.py [jyotish.periods.*] |
| 27 | `jyotish.periods.antardasha` | List of sub-periods in the running major period | (k) chart engine | the engine's own list, as it computed it (its day-rounding comes from the full birth instant and cannot be rebuilt from the stored positions) | Chokhmah | map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; pattern: modules/insights/engine.py [jyotish.periods.*] |
| 28 | `jyotish.periods.pratyantardasha` | List of sub-sub-periods in the running sub-period | (k) chart engine | the engine's own list, as it computed it (its day-rounding comes from the full birth instant and cannot be rebuilt from the stored positions) | Chokhmah | map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py; pattern: modules/insights/engine.py [jyotish.periods.*] |
| 29 | `jyotish.pratyantardasha_window` | Start and end of the running sub-sub-period | (i) lookup or routing | jyotish.periods.pratyantardasha and the as-of date | Chokhmah | map skybox; modules/insights/profile.py; modules/visualizer/resolver/sky.py; pattern: map clarity [jyotish.*]; modules/borderline/feeds.py [jyotish.]; modules/descent/asof.py [jyotish.]; modules/insights/engine.py [jyotish.%]; modules/insights/profile.py [jyotish.]; modules/visualizer/resolver/metal.py [jyotish.]; modules/visualizer/resolver/sky.py [jyotish.] |
| 30 | `jyotish.saturn.transits` | Saturn's stays in the signs around the natal Moon | (k) chart engine | Saturn's ephemeris positions over 90 years against the natal Moon's sign | Chokhmah | map motion; map skybox; modules/descent/asof.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/sky.py |
| 31 | `jyotish.saturn.sade_sati_cycles` | Sade Sati cycles | (i) lookup or routing | jyotish.saturn.transits (phases joined, gaps under 400 days closed) | Chokhmah | map skybox; modules/descent/asof.py |
| 32 | `babylonian.input_level` | Which birth inputs were given | (m) bookkeeping or quality | which birth fields were entered | Hod | rule BAB-MONTH; rule NEXT-BABYLONIAN-TO-JYOTISH; template BAB-WU-DATE; template BAB-WU-INTRO; template BAB-WU-NEXT; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 33 | `babylonian.sun_sign` | Babylonian Sun sign | (g) banding | babylonian.positions.Sun (its sign field) | Hod | map familiar; map skybox; modules/visualizer/resolver/sky.py; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 34 | `babylonian.moon_sign` | Babylonian Moon sign | (g) banding | babylonian.positions.Moon (its sign field) | Hod | map familiar; map skybox; modules/visualizer/resolver/sky.py; rule BAB-OMEN-SIGN-PLACE; rule BAB-OMEN-SIGN-REGION; template BAB-WU-OMEN-SIGN-PLACE; template BAB-WU-OMEN-SIGN-REGION; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 35 | `babylonian.moon_sign_uncertain` | Moon may change sign within the birth window | (j) copy of another value | babylonian.positions.Moon (its sign_uncertain field) | Hod | map familiar; map skybox; modules/visualizer/resolver/sky.py; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 36 | `babylonian.positions.Moon` | Moon: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | map familiar; map skybox; rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 37 | `babylonian.positions.Sun` | Sun: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | map familiar; map skybox; rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 38 | `babylonian.positions.Jupiter` | Jupiter: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 39 | `babylonian.positions.Venus` | Venus: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 40 | `babylonian.positions.Mercury` | Mercury: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 41 | `babylonian.positions.Saturn` | Saturn: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 42 | `babylonian.positions.Mars` | Mars: Babylonian sidereal longitude | (k) chart engine | the reading instant (Swiss Ephemeris) | Hod | rule BAB-SKY (bab_sky over babylonian.positions.*); pattern: modules/insights/engine.py [babylonian.positions.%]; modules/insights/rules/babylonian.json [babylonian.positions.*]; modules/writeup/templates/babylonian.json [babylonian.positions.*] |
| 43 | `babylonian.month` | Babylonian month of the birth | (k) chart engine | the reconstructed calendar: lunations and sunsets from the ephemeris | Hod | modules/insights/engine.py; rule BAB-ECLIPSE; rule BAB-MONTH; template BAB-WU-DATE; template BAB-WU-ECLIPSE; template BAB-WU-NO-ECLIPSE; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 44 | `babylonian.day` | Day of the Babylonian month | (k) chart engine | the reconstructed calendar: lunations and sunsets from the ephemeris | Hod | map skybox; modules/insights/engine.py; rule BAB-MONTH; template BAB-WU-DATE; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 45 | `babylonian.eclipse.kind` | Eclipse within a month of birth | (i) lookup or routing | babylonian.eclipses (the birth-month eclipse, lunar first) | Hod | modules/insights/engine.py; rule BAB-ECLIPSE; template BAB-WU-ECLIPSE; template BAB-WU-NO-ECLIPSE |
| 46 | `babylonian.eclipse.land` | Land the eclipse month concerns | (i) lookup or routing | babylonian.eclipses (each entry already carries its land) | Hod | rule BAB-ECLIPSE; template BAB-WU-ECLIPSE |
| 47 | `babylonian.eclipse.jupiter_present` | Jupiter visible at the eclipse | (i) lookup or routing | babylonian.eclipses (the birth-month eclipse, lunar first) | Hod | rule BAB-ECLIPSE; template BAB-WU-ECLIPSE |
| 48 | `babylonian.visibility.Jupiter` | Jupiter visible or not on the birth date | (k) chart engine | heliacal computation: whether the planet is seen the night before or after | Hod | none; pattern: modules/insights/engine.py [babylonian.visibility.]; modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*] |
| 49 | `babylonian.visibility.Venus` | Venus visible or not on the birth date | (k) chart engine | heliacal computation: whether the planet is seen the night before or after | Hod | none; pattern: modules/insights/engine.py [babylonian.visibility.]; modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*] |
| 50 | `babylonian.visibility.Mercury` | Mercury visible or not on the birth date | (k) chart engine | heliacal computation: whether the planet is seen the night before or after | Hod | none; pattern: modules/insights/engine.py [babylonian.visibility.]; modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*] |
| 51 | `babylonian.visibility.Saturn` | Saturn visible or not on the birth date | (k) chart engine | heliacal computation: whether the planet is seen the night before or after | Hod | none; pattern: modules/insights/engine.py [babylonian.visibility.]; modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*] |
| 52 | `babylonian.visibility.Mars` | Mars visible or not on the birth date | (k) chart engine | heliacal computation: whether the planet is seen the night before or after | Hod | none; pattern: modules/insights/engine.py [babylonian.visibility.]; modules/insights/rules/babylonian.json [babylonian.visibility.*]; modules/visualizer/resolver/sky.py [babylonian.visibility.]; modules/writeup/templates/babylonian.json [babylonian.visibility.*] |
| 53 | `babylonian.omens` | Omens whose protasis the birth sky meets | (i) lookup or routing | the stored positions, calendar and visibility looked up in modules/babylonian/data/omens.json | Hod | modules/insights/engine.py; rule BAB-OMEN-COME-FORTH; rule BAB-OMEN-PLACE; rule BAB-OMEN-SIGN-PLACE; rule BAB-OMEN-SIGN-REGION; template BAB-WU-OMEN-COME-FORTH; template BAB-WU-OMEN-PLACE; template BAB-WU-OMEN-SIGN-PLACE; template BAB-WU-OMEN-SIGN-REGION; template BAB-WU-OMENS; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 54 | `babylonian.ayanamsa_deg` | Sidereal offset on the reading date | (m) bookkeeping or quality | the frame offset on the reading date | Hod | map skybox; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 55 | `babylonian.reading_utc` | Instant the sky was read for | (m) bookkeeping or quality | the instant the sky was read for (birth, or local noon) | Hod | map skybox; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 56 | `babylonian.window` | Span the birth can fall in | (m) bookkeeping or quality | the span the birth can fall in, from what is known of its time and place | Hod | none; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 57 | `babylonian.calendar.se_year` | Seleucid Era year of the birth | (k) chart engine | the reconstructed calendar: lunations and sunsets from the ephemeris | Hod | modules/insights/engine.py (bab_date: rule BAB-MONTH, template BAB-WU-DATE) |
| 58 | `babylonian.calendar.intercalary` | Birth month is a repeated month | (k) chart engine | the reconstructed calendar: lunations and sunsets from the ephemeris | Hod | modules/insights/engine.py (bab_month, bab_eclipse: rules BAB-MONTH, BAB-ECLIPSE) |
| 59 | `babylonian.calendar.day_uncertain` | The span covers more than one Babylonian day | (e) count over a line | babylonian.calendar.dates (more than one day) | Hod | modules/insights/engine.py (bab_date: rule BAB-MONTH, template BAB-WU-DATE) |
| 60 | `babylonian.calendar.dates` | Every Babylonian day the span covers | (k) chart engine | the reconstructed calendar: lunations and sunsets from the ephemeris | Hod | modules/insights/engine.py (bab_date: rule BAB-MONTH, template BAB-WU-DATE) |
| 61 | `babylonian.lunar_three.na_day` | Day of the month's NA (full-moon moonset) | (k) chart engine | the month's moonrise and moonset times from the ephemeris | Hod | none |
| 62 | `babylonian.lunar_three.kur_day` | Day of the month's KUR (last crescent) | (k) chart engine | the month's moonrise and moonset times from the ephemeris | Hod | none |
| 63 | `babylonian.lunar_three.prev_month_days` | Length of the month before | (k) chart engine | the month's moonrise and moonset times from the ephemeris | Hod | none |
| 64 | `babylonian.moon.illuminated` | Moon's lit fraction | (k) chart engine | the ephemeris at the reading instant | Hod | map skybox; pattern: map skybox [babylonian.moon.*] |
| 65 | `babylonian.moon.waxing` | Moon waxing | (d) difference | babylonian.positions.Moon less babylonian.positions.Sun (under 180 degrees) | Hod | map skybox; pattern: map skybox [babylonian.moon.*] |
| 66 | `babylonian.moon.age_days` | Days since the new moon | (k) chart engine | the reading instant less the last conjunction (ephemeris) | Hod | none; pattern: map skybox [babylonian.moon.*] |
| 67 | `babylonian.solstice_equinox` | Nearest solstice or equinox | (k) chart engine | the ephemeris around the reading instant | Hod | none; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 68 | `babylonian.eclipses` | Eclipses within a month of the birth | (k) chart engine | the ephemeris around the reading instant | Hod | modules/insights/engine.py (bab_eclipse: rule BAB-ECLIPSE, template BAB-WU-ECLIPSE); pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 69 | `babylonian.normal_stars` | Positions of the Normal Stars | (k) chart engine | the ephemeris around the reading instant | Hod | none; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 70 | `babylonian.rise_set` | Sun and Moon rise and set on the birth day | (k) chart engine | the ephemeris around the reading instant | Hod | none; pattern: map clarity [babylonian.*]; map skybox [babylonian.*]; modules/insights/engine.py [babylonian.]; modules/visualizer/resolver/sky.py [babylonian.] |
| 71 | `babylonian.visibility_event.Jupiter` | Jupiter: nearest heliacal event | (k) chart engine | heliacal computation: the event nearest the reading | Hod | none |
| 72 | `babylonian.visibility_event.Venus` | Venus: nearest heliacal event | (k) chart engine | heliacal computation: the event nearest the reading | Hod | none |
| 73 | `babylonian.visibility_event.Mercury` | Mercury: nearest heliacal event | (k) chart engine | heliacal computation: the event nearest the reading | Hod | none |
| 74 | `babylonian.visibility_event.Saturn` | Saturn: nearest heliacal event | (k) chart engine | heliacal computation: the event nearest the reading | Hod | none |
| 75 | `babylonian.visibility_event.Mars` | Mars: nearest heliacal event | (k) chart engine | heliacal computation: the event nearest the reading | Hod | none |
| 76 | `babylonian.frame.known` | What the horizon frame rests on (full / place / date) | (i) lookup or routing | babylonian.input_level (full / place / date) | Hod | map skybox |
| 77 | `babylonian.frame.ramc` | Right ascension of the meridian at the reading | (k) chart engine | the ephemeris angles at the reading instant | Hod | map skybox |
| 78 | `babylonian.frame.obliquity` | Obliquity of the ecliptic on the reading date | (k) chart engine | the ephemeris angles at the reading instant | Hod | map skybox |
| 79 | `babylonian.frame.lat` | Latitude the frame was computed for | (j) copy of another value | the latitude of the birth observation the engine ran on, read through the take's pointer to it (none without a place) | Hod | map skybox |
| 80 | `pas.ei.primitive` | E–I (intellectual) primitive level | (b) sum or mean of answers | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (regression_value); modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-COMP; rule PAS-EI-E; rule PAS-EI-I; rule PAS-EI-MOD; rule PAS-EI-UNCOMP; rule PAS-FORM-LATER; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-I-SOCIAL; rule X-REPRESSION-CRITERIA; rule X-SLTDI-PAS-EI; server/examrunner/pipeline.py (pasqbs wording pole); symbol prima_materia; template PAS-CLUSTER; template PAS-PRIM-TEXT; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 81 | `pas.ei.compensation` | E–I (intellectual) compensation level | (b) sum or mean of answers | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (compensation_value); modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-COMP; rule PAS-EI-UNCOMP; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-I-SOCIAL; rule X-REPRESSION-CRITERIA; rule X-SLTDI-PAS-EI; symbol coagulatio; template PAS-CLUSTER; template PAS-EI; template WHOLE-PAS; ui/prototype/js/app.js |
| 82 | `pas.ei.modification` | E–I (intellectual) modification level | (b) sum or mean of answers | pasqc: 4 answers (banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (contact_value, regression_value); modules/visualizer/resolver/motion.py; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-EI-MOD; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-EI; ui/prototype/js/app.js |
| 83 | `pas.rf.primitive` | R–F (emotional) primitive level | (b) sum or mean of answers | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (regression_value); rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule PAS-RF-COMP; rule PAS-RF-F; rule PAS-RF-MOD; rule PAS-RF-R; rule PAS-RF-UNCOMP; rule X-CI-PAS-R; rule X-CONTAGION-LOW-PAS-R; rule X-CONTAGION-PAS-F; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; server/examrunner/pipeline.py (pasqbs wording pole); symbol prima_materia; template PAS-CLUSTER; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 84 | `pas.rf.compensation` | R–F (emotional) compensation level | (b) sum or mean of answers | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (compensation_value); modules/visualizer/resolver/motion.py; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule PAS-RF-COMP; rule PAS-RF-UNCOMP; rule X-CONTAGION-LOW-PAS-R; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; symbol coagulatio; template PAS-CLUSTER; template PAS-RF; template WHOLE-PAS; ui/prototype/js/app.js |
| 85 | `pas.rf.modification` | R–F (emotional) modification level | (b) sum or mean of answers | pasqc: 4 answers (banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (contact_value, regression_value); rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule PAS-RF-MOD; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-RF; ui/prototype/js/app.js |
| 86 | `pas.au.primitive` | A–U (social) primitive level | (b) sum or mean of answers | PASQ: 20 answers (share choosing one pole, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (regression_value); rule PAS-A-UNDISCIPLINED; rule PAS-AU-A; rule PAS-AU-COMP; rule PAS-AU-MOD; rule PAS-AU-U; rule PAS-AU-UNCOMP; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-PRIMITIVE-CHANGED; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-A-PT-HIGH; rule X-PAS-U-SOCIAL; rule X-REPRESSION-CRITERIA; server/examrunner/pipeline.py (pasqbs wording pole); symbol prima_materia; template PAS-CLUSTER; template PAS-SHAPE; template WHOLE-PAS; ui/prototype/js/app.js |
| 87 | `pas.au.compensation` | A–U (social) compensation level | (b) sum or mean of answers | PASQB: 12 answers for the pole (share compensated, banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (compensation_value); modules/visualizer/resolver/motion.py; rule PAS-A-UNDISCIPLINED; rule PAS-AU-COMP; rule PAS-AU-UNCOMP; rule PAS-BASIC-CLUSTER; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-PAS-A-PT-HIGH; rule X-PAS-U-SOCIAL; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-AU; template PAS-CLUSTER; template WHOLE-PAS; ui/prototype/js/app.js |
| 88 | `pas.au.modification` | A–U (social) modification level | (b) sum or mean of answers | pasqc: 4 answers (banded); or the Wechsler subtest scores | Binah | map clarity; map forms; map motion; modules/borderline/feeds.py via pas/signals.py (contact_value, regression_value); rule PAS-A-UNDISCIPLINED; rule PAS-AU-MOD; rule PAS-COMP-MAX; rule PAS-COMP-NONE; rule PAS-LATE-SURFACE; rule PAS-MOD-UPLUS; rule PAS-REPRESSION; rule X-DESIRE-HELD-PAS-COMP; rule X-REPRESSION-CRITERIA; symbol coagulatio; template PAS-AU; ui/prototype/js/app.js |
| 89 | `pas.digit_symbol` | Digit Symbol reading | (b) sum or mean of answers | Wechsler: Digit Symbol score against the Normal Level (from the 10 entered scores) | Binah | map clarity; map forms; map motion; modules/borderline/data/ruling_adapter.json; modules/borderline/feeds.py; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule PAS-DS-HIGH; rule PAS-DS-LOW; rule PAS-DS-MODERATE; rule PAS-DS-VERY-HIGH; rule PAS-DS-VERY-LOW; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-DS-EXTREME-MOOD; rule X-DS-LOW-SADE-SATI; template PAS-DS; ui/prototype/js/app.js; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 90 | `pas.normal_level` | Normal Level (NL29) | (b) sum or mean of answers | Wechsler: weighted sum of the 10 entered subtest scores | Binah | modules/pas/supplement.py (apply: a Wechsler take is current); pas.formula (made from it); pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 91 | `pas.formula` | PAS formula string, e.g. 15.1(EccF+ucAcc+) | (f) same answers, another heading | pas.normal_level + the nine readings written as one string | Binah | template PAS-CHANGE; ui/prototype/js/app.js; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 92 | `pas.ei.compensation_state` | E–I (intellectual) compensation state | (b) sum or mean of answers | pasqbs: 4 answers cut at 0.5, read against pas.ei.compensation | Binah | modules/borderline/feeds.py via pas/signals.py (compensation_value); template PAS-EI |
| 93 | `pas.rf.compensation_state` | R–F (emotional) compensation state | (b) sum or mean of answers | pasqbs: 4 answers cut at 0.5, read against pas.rf.compensation | Binah | modules/borderline/feeds.py via pas/signals.py (compensation_value); template PAS-RF |
| 94 | `pas.au.compensation_state` | A–U (social) compensation state | (b) sum or mean of answers | pasqbs: 4 answers cut at 0.5, read against pas.au.compensation | Binah | modules/borderline/feeds.py via pas/signals.py (compensation_value); template PAS-AU |
| 95 | `pas.contact_stability` | Contact stability | (b) sum or mean of answers | pasqc: mean of 3 answers (items 13-15) | Binah | modules/borderline/feeds.py via pas/signals.py (contact_value); template PAS-CONTACT-STABILITY; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 96 | `pas.ei.first_pole_share` | E-I: share of PASQ answers choosing the first pole | (b) sum or mean of answers | PASQ: share of 20 answers choosing the first pole | Binah | none |
| 97 | `pas.rf.first_pole_share` | R-F: share of PASQ answers choosing the first pole | (b) sum or mean of answers | PASQ: share of 20 answers choosing the first pole | Binah | none |
| 98 | `pas.au.first_pole_share` | A-U: share of PASQ answers choosing the first pole | (b) sum or mean of answers | PASQ: share of 20 answers choosing the first pole | Binah | none |
| 99 | `pas.hl.first_pole_share` | H-L items: share choosing the first pole | (b) sum or mean of answers | PASQ: share of the 10 H-L answers choosing the first pole | Binah | none |
| 100 | `pas.ei.compensation_scaled` | E-I: PASQB compensated answers, scaled to 12 | (b) sum or mean of answers | PASQB: 12 x compensated / answered | Binah | none |
| 101 | `pas.rf.compensation_scaled` | R-F: PASQB compensated answers, scaled to 12 | (b) sum or mean of answers | PASQB: 12 x compensated / answered | Binah | none |
| 102 | `pas.au.compensation_scaled` | A-U: PASQB compensated answers, scaled to 12 | (b) sum or mean of answers | PASQB: 12 x compensated / answered | Binah | none |
| 103 | `pas.ei.modification_score` | E-I: pasqc mean | (b) sum or mean of answers | pasqc: mean of 4 answers after reversal | Binah | none |
| 104 | `pas.rf.modification_score` | R-F: pasqc mean | (b) sum or mean of answers | pasqc: mean of 4 answers after reversal | Binah | none |
| 105 | `pas.au.modification_score` | A-U: pasqc mean | (b) sum or mean of answers | pasqc: mean of 4 answers after reversal | Binah | none |
| 106 | `pas.ei.awareness` | E-I: awareness (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 107 | `pas.rf.awareness` | R-F: awareness (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 108 | `pas.au.awareness` | A-U: awareness (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 109 | `pas.ei.defended_tension` | E-I: defended tension (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 110 | `pas.rf.defended_tension` | R-F: defended tension (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 111 | `pas.au.defended_tension` | A-U: defended tension (pasqbs mean) | (b) sum or mean of answers | pasqbs: mean of 2 answers | Binah | none |
| 112 | `pas.contact_instability` | PAS contact instability signal | (i) lookup or routing | 1 - pas.contact_stability, else the three modification readings (pas/signals.py) | Binah | modules/borderline/feeds.py; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 113 | `pas.repression` | PAS repression signal | (i) lookup or routing | the compensation states, else primitive strength x compensation level (pas/signals.py) | Binah | modules/borderline/feeds.py; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 114 | `pas.episodic` | PAS episodic signal | (g) banding | pas.digit_symbol at l+ or h+ (pas/signals.py) | Binah | modules/borderline/feeds.py; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 115 | `pas.regression` | PAS regression toward the primitive | (i) lookup or routing | primitive strength x (1 - modification level), mean over dimensions (pas/signals.py) | Binah | map forms; map motion; modules/borderline/data/ruling_adapter.json; modules/borderline/feeds.py; modules/visualizer/resolver/motion.py; symbol solutio; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 116 | `pas.stress` | PAS stress (mean of the four signals) | (c) total of totals / mix of keys | mean of pas.contact_instability, repression, episodic, regression (pas/signals.py) | Binah | modules/borderline/feeds.py; pattern: map clarity [pas.*]; map motion [pas.*]; modules/insights/engine.py [pas.%]; modules/visualizer/resolver/fidelity.py [pas.]; modules/visualizer/resolver/form.py [pas.%]; modules/visualizer/resolver/motion.py [pas.%]; server/examrunner/pipeline.py [pas.%] |
| 117 | `qcae.perspective_taking` | Perspective taking | (b) sum or mean of answers | 10 answers (items 1-10) | Chesed | map clarity; map forms; map motion; modules/borderline/feeds.py via qcae/signals.py (feed_value); modules/visualizer/resolver/motion.py; rule QCAE-CONTAGION-OVER-PT; rule QCAE-CONTAGION-UNSTABLE-PT; rule QCAE-PT-HIGH; rule QCAE-PT-LOW; rule QCAE-PT-UNDER-AROUSAL; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-LANGUAGE-PT-LOW; rule X-PAS-A-PT-HIGH; rule X-PT-LOW-SR; template QCAE-PERSPECTIVE_TAKING; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 118 | `qcae.online_simulation` | Online simulation | (b) sum or mean of answers | 9 answers (items 11-19) | Chesed | map clarity; map forms; rule QCAE-OS-HIGH; rule QCAE-OS-LOW; template QCAE-ONLINE_SIMULATION; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 119 | `qcae.cognitive` | Cognitive empathy | (c) total of totals / mix of keys | qcae.perspective_taking + qcae.online_simulation | Chesed | map clarity; map motion; modules/visualizer/resolver/motion.py; rule QCAE-BOTH-HIGH; rule QCAE-BOTH-LOW; rule QCAE-CHANGE-COG; rule QCAE-SPLIT-AFF; rule QCAE-SPLIT-COG; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-SATURN-SPLIT-COG; rule X-SOCIAL-COST-NOT-READING; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; template CH-QCAE-COG; template QCAE-BAL; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 120 | `qcae.emotion_contagion` | Emotion contagion | (b) sum or mean of answers | 4 answers (items 20-23) | Chesed | map clarity; map forms; map motion; modules/borderline/feeds.py via qcae/signals.py (feed_value); modules/visualizer/resolver/motion.py; rule QCAE-CONTAGION-OVER-PT; rule QCAE-CONTAGION-UNSTABLE-PT; rule QCAE-EC-HIGH; rule QCAE-EC-LOW; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-CONTAGION-LOW-PAS-R; rule X-CONTAGION-PAS-F; symbol solutio; template QCAE-EMOTION_CONTAGION; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 121 | `qcae.peripheral_responsivity` | Peripheral responsivity | (b) sum or mean of answers | 4 answers (items 24-27) | Chesed | map clarity; map forms; rule QCAE-PER-HIGH; rule QCAE-PER-LOW; template QCAE-PERIPHERAL_RESPONSIVITY; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 122 | `qcae.proximal_responsivity` | Proximal responsivity | (b) sum or mean of answers | 4 answers (items 28-31) | Chesed | map clarity; map forms; map motion; modules/visualizer/resolver/motion.py; rule QCAE-PROX-HIGH; rule QCAE-PROX-LOW; template QCAE-PROXIMAL_RESPONSIVITY; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 123 | `qcae.affective` | Affective empathy | (c) total of totals / mix of keys | the three affective subscales | Chesed | map motion; modules/visualizer/resolver/motion.py; rule QCAE-BOTH-HIGH; rule QCAE-BOTH-LOW; rule QCAE-CHANGE-AFF; rule QCAE-SPLIT-AFF; rule QCAE-SPLIT-COG; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-SATURN-SPLIT-COG; rule X-SPLIT-COG-PAS-F; rule X-SPLIT-COG-PAS-R; template CH-QCAE-COG; template QCAE-BAL; ui/prototype/js/app.js; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 124 | `qcae.total` | Total empathy | (c) total of totals / mix of keys | qcae.cognitive + qcae.affective | Chesed | none; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 125 | `qcae.split` | Cognitive minus affective (each as share of its range) | (d) difference | qcae.cognitive and qcae.affective, each as share of its range, subtracted | Chesed | map forms; template QCAE-BAL; template WHOLE-QCAE; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 126 | `qcae.perspective_taking_stability` | Perspective-taking stability under arousal | (b) sum or mean of answers | 6 perspective-under-arousal answers (borderline_pas exam, ptarousal block) | Chesed | modules/borderline/feeds.py via qcae/signals.py (feed_value); rule QCAE-PT-UNDER-AROUSAL; template QCAE-STAB; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 127 | `qcae.contagion_vs_perspective` | Contagion against perspective taking | (c) total of totals / mix of keys | qcae.emotion_contagion and perspective-taking weakness (qcae/signals.py) | Chesed | modules/borderline/data/ruling_adapter.json; modules/borderline/feeds.py; pattern: map clarity [qcae.*]; modules/insights/engine.py [qcae.]; ui/prototype/js/app.js [qcae.] |
| 128 | `raadsr.social_relatedness` | Autistic traits: social relatedness | (b) sum or mean of answers | 39 answers (normative items reverse-keyed) | Gevurah | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/engine.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-SENSORY-WITHOUT-SOCIAL; rule RAADSR-SR; rule RAADSR-SUBSCALE-ONLY; rule X-AUTISTIC-SIGNATURE-CONFIRMED; rule X-AUTISTIC-SIGNATURE-UNCONFIRMED; rule X-BORDERLINE-OR-AUTISTIC-SOCIAL; rule X-PAS-I-SOCIAL; rule X-PAS-U-SOCIAL; rule X-PT-LOW-SR; rule X-SOCIAL-COST-NOT-READING; template RAADSR-SOCIAL_RELATEDNESS; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 129 | `raadsr.circumscribed_interests` | Autistic traits: circumscribed interests | (b) sum or mean of answers | 14 answers (normative items reverse-keyed) | Gevurah | map clarity; map forms; map motion; modules/insights/engine.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-CI; rule RAADSR-SUBSCALE-ONLY; rule X-CI-PAS-R; template RAADSR-CIRCUMSCRIBED_INTERESTS; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 130 | `raadsr.language` | Autistic traits: language | (b) sum or mean of answers | 7 answers (normative items reverse-keyed) | Gevurah | map clarity; map forms; map motion; modules/insights/engine.py; modules/visualizer/resolver/motion.py; rule RAADSR-LANG; rule RAADSR-SUBSCALE-ONLY; rule X-LANGUAGE-PT-LOW; template RAADSR-LANGUAGE; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 131 | `raadsr.sensory_motor` | Autistic traits: sensory-motor | (b) sum or mean of answers | 20 answers (normative items reverse-keyed) | Gevurah | map clarity; map forms; map motion; modules/borderline/feeds.py; modules/insights/engine.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule RAADSR-SENSORY-WITHOUT-SOCIAL; rule RAADSR-SM; rule RAADSR-SUBSCALE-ONLY; rule X-BORDERLINE-OR-SENSORY; template RAADSR-SENSORY_MOTOR; template WHOLE-RAADSR; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 132 | `raadsr.total` | Autistic traits: total | (c) total of totals / mix of keys | the four subscales (all 80 answers) | Gevurah | map forms; modules/insights/engine.py; modules/profile/uprofile/query.py (--population, --history) and test_durable.py; rule RAADSR-CROSSED-CUT; rule RAADSR-RETEST-DUE; rule RAADSR-SUBSCALE-ONLY; rule RAADSR-TOTAL; template CH-RAADSR; template RAADSR-TOTAL; template WHOLE-RAADSR; ui/prototype/js/app.js; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 133 | `raadsr.autistic_overlap` | Autistic overlap signal | (c) total of totals / mix of keys | raadsr.social_relatedness and raadsr.sensory_motor against their cut points (raadsr/signals.py) | Gevurah | modules/borderline/feeds.py; pattern: map clarity [raadsr.*]; modules/insights/engine.py [raadsr.]; ui/prototype/js/app.js [raadsr.] |
| 134 | `soir.behavior` | Sociosexual behaviour | (b) sum or mean of answers | 3 answers (items 1-3) | Netzach | map clarity; map forms; map motion; modules/insights/engine.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule SOIR-ATTITUDE-OVER-BEHAVIOR; rule SOIR-BEHAVIOR-OVER-ATTITUDE; rule SOIR-BEHAVIOR-OVER-DESIRE; rule SOIR-DESIRE-OVER-BEHAVIOR; rule SOIR-NORM-POSITION; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DESIRE-AHEAD-CLOSENESS; rule X-DESIRE-HELD-PAS-COMP; symbol green_lion; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; modules/insights/engine.py [soir.]; ui/prototype/js/app.js [soir.] |
| 135 | `soir.attitude` | Sociosexual attitude | (b) sum or mean of answers | 3 answers (items 4-6) | Netzach | map clarity; map forms; map motion; modules/insights/engine.py; modules/visualizer/resolver/motion.py; rule SOIR-ATTITUDE-OVER-BEHAVIOR; rule SOIR-BEHAVIOR-OVER-ATTITUDE; rule SOIR-DESIRE-OVER-ATTITUDE; rule SOIR-NORM-POSITION; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; modules/insights/engine.py [soir.]; ui/prototype/js/app.js [soir.] |
| 136 | `soir.desire` | Sociosexual desire | (b) sum or mean of answers | 3 answers (items 7-9) | Netzach | map clarity; map forms; map motion; modules/insights/engine.py; modules/visualizer/resolver/motion.py; rule SOIR-BEHAVIOR-OVER-DESIRE; rule SOIR-DESIRE-OVER-ATTITUDE; rule SOIR-DESIRE-OVER-BEHAVIOR; rule SOIR-NORM-POSITION; rule SOIR-RECORD-SCORING; rule X-BEHAVIOR-AHEAD-CONTAGION; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-DS-EXTREME; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DESIRE-AHEAD-CLOSENESS; rule X-DESIRE-HELD-PAS-COMP; symbol sulphur; template CH-SOIR; template SOIR-FACETS; template SOIR-ORDER; ui/prototype/js/app.js; pattern: map clarity [soir.*]; modules/insights/engine.py [soir.]; ui/prototype/js/app.js [soir.] |
| 137 | `soir.global` | Sociosexual orientation, global | (c) total of totals / mix of keys | mean of the 9 answers = mean of the three facets | Netzach | map motion; modules/visualizer/resolver/motion.py; template SOIR-GLOBAL; pattern: map clarity [soir.*]; modules/insights/engine.py [soir.]; ui/prototype/js/app.js [soir.] |
| 138 | `soir.desire_behavior_gap` | Behaviour minus desire | (d) difference | soir.behavior - soir.desire | Netzach | map forms; pattern: map clarity [soir.*]; modules/insights/engine.py [soir.]; ui/prototype/js/app.js [soir.] |
| 139 | `soir.norm.sex` | Norm row: sex | (m) bookkeeping or quality | which norm row was read (from subject.* at the take's date) | Netzach | modules/insights/engine.py (soir_norm_group: rule SOIR-NORM-POSITION) |
| 140 | `soir.norm.group` | Norm row: age group | (m) bookkeeping or quality | which norm row was read (from subject.* at the take's date) | Netzach | modules/insights/engine.py (soir_norm_group: rule SOIR-NORM-POSITION) |
| 141 | `soir.norm.age_outside_table` | Age outside the norm table | (m) bookkeeping or quality | which norm row was read (from subject.* at the take's date) | Netzach | modules/insights/engine.py (soir_norm_group: rule SOIR-NORM-POSITION) |
| 142 | `soir.norm.refused` | Why no norm position was read | (m) bookkeeping or quality | why no norm position was read | Netzach | modules/insights/engine.py |
| 143 | `soir.norm.z.behavior` | Norm position of behavior (z) | (c) total of totals / mix of keys | soir.behavior (the answers) against the norm row chosen by Keter's age and sex | Netzach | modules/insights/engine.py (soir_norm_z / soir_norm_far: rule SOIR-NORM-POSITION); pattern: modules/insights/engine.py [soir.norm.z.*] |
| 144 | `soir.norm.z.attitude` | Norm position of attitude (z) | (c) total of totals / mix of keys | soir.attitude (the answers) against the norm row chosen by Keter's age and sex | Netzach | modules/insights/engine.py (soir_norm_z / soir_norm_far: rule SOIR-NORM-POSITION); pattern: modules/insights/engine.py [soir.norm.z.*] |
| 145 | `soir.norm.z.desire` | Norm position of desire (z) | (c) total of totals / mix of keys | soir.desire (the answers) against the norm row chosen by Keter's age and sex | Netzach | modules/insights/engine.py (soir_norm_z / soir_norm_far: rule SOIR-NORM-POSITION); pattern: modules/insights/engine.py [soir.norm.z.*] |
| 146 | `soir.norm.z.global` | Norm position of global (z) | (c) total of totals / mix of keys | soir.global against the norm row | Netzach | none; pattern: modules/insights/engine.py [soir.norm.z.*] |
| 147 | `soir.norm.mean.behavior` | Published norm mean of behavior | (j) copy of another value | the published mean of the norm row (modules/soir/norms.json) | Netzach | modules/insights/engine.py (soir_norm_frac: rule SOIR-NORM-POSITION) |
| 148 | `soir.norm.mean.attitude` | Published norm mean of attitude | (j) copy of another value | the published mean of the norm row (modules/soir/norms.json) | Netzach | modules/insights/engine.py (soir_norm_frac: rule SOIR-NORM-POSITION) |
| 149 | `soir.norm.mean.desire` | Published norm mean of desire | (j) copy of another value | the published mean of the norm row (modules/soir/norms.json) | Netzach | modules/insights/engine.py (soir_norm_frac: rule SOIR-NORM-POSITION) |
| 150 | `soir.norm.mean.global` | Published norm mean of global | (j) copy of another value | the published mean of the norm row (modules/soir/norms.json) | Netzach | none |
| 151 | `anima_animus.input.sex_at_birth` | Sex at birth (copy of subject.sex_at_birth) | (j) copy of another value | subject.sex_at_birth (About you), copied | Yesod | none |
| 152 | `anima_animus.input.sex_now` | Sex now | (a) one answer | one routing question | Yesod | map clarity |
| 153 | `anima_animus.input.gender_identity` | Gender identity (copy of subject.gender_identity) | (j) copy of another value | subject.gender_identity (About you), copied | Yesod | none |
| 154 | `anima_animus.input.orientation` | Sexual orientation | (a) one answer | one routing question | Yesod | map clarity; map forms; symbol syzygy |
| 155 | `anima_animus.input.presentation` | Own presentation | (a) one answer | one routing question | Yesod | map clarity; map forms; symbol mixtum_compositum; symbol rebis; symbol syzygy |
| 156 | `anima_animus.input.partner_presentation` | Preferred partner presentation | (a) one answer | one routing question | Yesod | map clarity |
| 157 | `anima_animus.figure.step.1` | Routing step 1's figure | (i) lookup or routing | routing rule 1 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 158 | `anima_animus.figure.step.2` | Routing step 2's figure | (i) lookup or routing | routing rule 2 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 159 | `anima_animus.figure.step.3` | Routing step 3's figure | (i) lookup or routing | routing rule 3 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 160 | `anima_animus.figure.step.4` | Routing step 4's figure | (i) lookup or routing | routing rule 4 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 161 | `anima_animus.figure.step.5` | Routing step 5's figure | (i) lookup or routing | routing rule 5 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 162 | `anima_animus.figure.step.6` | Routing step 6's figure | (i) lookup or routing | routing rule 6 applied to stored answers | Yesod | map familiar; pattern: modules/visualizer/resolver/familiar.py [anima_animus.figure.step.%] |
| 163 | `anima_animus.figure.operative` | Operative figure (anima / animus / both) | (i) lookup or routing | figure.step.1-6: the first step that answers | Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/binder.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-ANIMUS-STAGE; rule AA-BOTH; rule AA-DIVERGENT; rule AA-FACE-NEGATIVE-ANIMA; rule AA-FACE-NEGATIVE-ANIMUS; rule AA-FACE-POSITIVE; rule AA-STAGE-MOVED-UP; rule AA-TYPE-CARRIER; rule X-FIRST-STAGE-IDENTITY; rule X-NEGATIVE-FACE-CRITERIA; symbol anima_figure; symbol animus_figure; symbol castlevania_rebis; symbol mixtum_compositum; symbol rebis; symbol red_king; symbol self_mandala; symbol syzygy; symbol white_queen; template AA-ANIMA-STAGE; template AA-ANIMUS-STAGE; template AA-FIGURE; template WHOLE-FIGURE; ui/prototype/js/app.js |
| 164 | `anima_animus.figure.basis` | Which routing step decided | (i) lookup or routing | figure.step.1-6: which step answered first | Yesod | map familiar; rule AA-DIVERGENT; template AA-FIGURE |
| 165 | `anima_animus.figure.divergent` | Some step gave the other figure | (e) count over a line | figure.step.1-6 against figure.operative | Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-DIVERGENT; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; symbol anima_figure; symbol animus_figure; symbol castlevania_rebis; symbol separatio; symbol syzygy; template AA-FIGURE; ui/prototype/js/app.js |
| 166 | `anima_animus.figure.divergent_steps` | Steps that gave the other figure | (e) count over a line | figure.step.1-6 against figure.operative | Yesod | map familiar; rule AA-DIVERGENT |
| 167 | `anima_animus.anima.stage.1` | Anima stage 1: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 1, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; modules/insights/engine.py (anima_animus.%s.stage.%d); modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol individuation; symbol mixtum_compositum; symbol transmutation; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 168 | `anima_animus.anima.stage.2` | Anima stage 2: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 2, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol cw_sleeping_venus; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 169 | `anima_animus.anima.stage.3` | Anima stage 3: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 3, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/motion.py; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol dante_beatrice; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 170 | `anima_animus.anima.stage.4` | Anima stage 4: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 4, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMA-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol anima_figure; symbol cw_virgo_lucifera; symbol dante_beatrice; symbol rebis; pattern: map clarity [anima_animus.anima.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.anima.stage.*]; modules/writeup/templates/changes.json [anima_animus.anima.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.anima.stage.*]; ui/prototype/js/app.js [anima_animus.anima.stage.] |
| 171 | `anima_animus.anima.face` | Anima face (positive / negative) | (g) banding | the sign of anima_animus.anima.face_score | Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-FACE-NEGATIVE-ANIMA; rule AA-FACE-POSITIVE; rule X-NEGATIVE-FACE-CRITERIA; symbol anima_figure; symbol shadow; template AA-ANIMA-STAGE; ui/prototype/js/app.js; pattern: modules/insights/engine.py [anima_animus.anima.] |
| 172 | `anima_animus.animus.stage.1` | Animus stage 1: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 1, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/form.py; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol individuation; symbol mixtum_compositum; symbol transmutation; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 173 | `anima_animus.animus.stage.2` | Animus stage 2: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 2, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 174 | `anima_animus.animus.stage.3` | Animus stage 3: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 3, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol dante_virgil; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 175 | `anima_animus.animus.stage.4` | Animus stage 4: share of the stage spread | (b) sum or mean of answers | 3 answers of stage 4, divided by the sum over the 4 stages | Yesod | map clarity; map familiar; map forms; map motion; rule AA-ANIMUS-STAGE; rule AA-STAGE-FLAT; rule AA-STAGE-MOVED-UP; symbol animus_figure; symbol dante_bernard; symbol rebis; pattern: map clarity [anima_animus.animus.stage.*]; modules/writeup/templates/anima_animus.json [anima_animus.animus.stage.*]; modules/writeup/templates/synthesis.json [anima_animus.animus.stage.*]; ui/prototype/js/app.js [anima_animus.animus.stage.] |
| 176 | `anima_animus.animus.face` | Animus face (positive / negative) | (g) banding | the sign of anima_animus.animus.face_score | Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule AA-FACE-NEGATIVE-ANIMUS; rule AA-FACE-POSITIVE; rule X-NEGATIVE-FACE-CRITERIA; symbol animus_figure; symbol shadow; template AA-ANIMUS-STAGE; pattern: modules/insights/engine.py [anima_animus.animus.] |
| 177 | `anima_animus.polarity.self` | Masculine–feminine polarity, self-rated (TMF) | (b) sum or mean of answers | 6 answers (TMF self form) | Yesod | map clarity; map familiar; map forms; map motion; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule AA-OBSERVER-MISSING; rule AA-POLARITY-DIRECTION; ui/prototype/js/app.js; pattern: modules/insights/engine.py [anima_animus.polarity.] |
| 178 | `anima_animus.polarity.observer` | Polarity as rated by an observer | (b) sum or mean of answers | 6 answers per observer (observer form, answered by another person), mean over observers | Yesod | map clarity; map familiar; map motion; modules/insights/engine.py; modules/visualizer/resolver/fidelity.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; rule AA-OBSERVER-MISSING; rule AA-POLARITY-DIRECTION; ui/prototype/js/app.js; pattern: modules/insights/engine.py [anima_animus.polarity.] |
| 179 | `anima_animus.polarity.gap` | Self minus observer polarity | (d) difference | polarity.self - polarity.observer | Yesod | map familiar; map forms; map motion; map style; modules/insights/engine.py; modules/visualizer/resolver/binder.py; modules/visualizer/resolver/familiar.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; modules/visualizer/resolver/norm.py; modules/visualizer/resolver/style.py; rule AA-POLARITY-DIRECTION; rule AA-POLARITY-GAP-LARGE; rule AA-POLARITY-GAP-SMALL; rule X-POLARITY-GAP-CLOSENESS; rule X-POLARITY-GAP-DIVERGENCES; symbol coniunctio; symbol projection_alchemical; symbol shadow; template AA-POLARITY; ui/prototype/js/app.js; pattern: modules/insights/engine.py [anima_animus.polarity.] |
| 180 | `anima_animus.type.IS` | Type mode IS (introverted sensation) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 181 | `anima_animus.type.ES` | Type mode ES (extraverted sensation) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 182 | `anima_animus.type.IN` | Type mode IN (introverted intuition) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 183 | `anima_animus.type.EN` | Type mode EN (extraverted intuition) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 184 | `anima_animus.type.IT` | Type mode IT (introverted thinking) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 185 | `anima_animus.type.ET` | Type mode ET (extraverted thinking) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 186 | `anima_animus.type.IF` | Type mode IF (introverted feeling) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 187 | `anima_animus.type.EF` | Type mode EF (extraverted feeling) | (b) sum or mean of answers | 3 answers (type_modes) | Yesod | map clarity; map familiar; rule AA-TYPE-CARRIER-LOW; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 188 | `anima_animus.anima.stage_mean.1` | Anima stage 1 mean | (b) sum or mean of answers | mean of the stage's anima answers | Yesod | none |
| 189 | `anima_animus.anima.stage_mean.2` | Anima stage 2 mean | (b) sum or mean of answers | mean of the stage's anima answers | Yesod | none |
| 190 | `anima_animus.anima.stage_mean.3` | Anima stage 3 mean | (b) sum or mean of answers | mean of the stage's anima answers | Yesod | none |
| 191 | `anima_animus.anima.stage_mean.4` | Anima stage 4 mean | (b) sum or mean of answers | mean of the stage's anima answers | Yesod | none |
| 192 | `anima_animus.animus.stage_mean.1` | Animus stage 1 mean | (b) sum or mean of answers | mean of the stage's animus answers | Yesod | none |
| 193 | `anima_animus.animus.stage_mean.2` | Animus stage 2 mean | (b) sum or mean of answers | mean of the stage's animus answers | Yesod | none |
| 194 | `anima_animus.animus.stage_mean.3` | Animus stage 3 mean | (b) sum or mean of answers | mean of the stage's animus answers | Yesod | none |
| 195 | `anima_animus.animus.stage_mean.4` | Animus stage 4 mean | (b) sum or mean of answers | mean of the stage's animus answers | Yesod | none |
| 196 | `anima_animus.anima.face_score` | Anima face score (positive less negative) | (d) difference | mean of the positive-face answers - mean of the negative-face answers | Yesod | none; pattern: modules/insights/engine.py [anima_animus.anima.] |
| 197 | `anima_animus.animus.face_score` | Animus face score (positive less negative) | (d) difference | mean of the positive-face answers - mean of the negative-face answers | Yesod | none; pattern: modules/insights/engine.py [anima_animus.animus.] |
| 198 | `anima_animus.polarity.observer_scores` | Each observer's polarity | (b) sum or mean of answers | each observer's 6 answers | Yesod | none; pattern: modules/insights/engine.py [anima_animus.polarity.] |
| 199 | `anima_animus.type.dominant` | Type mode ranked dominant | (h) ranking | the eight type.* mode scores, ranked | Yesod | map forms; map motion; rule AA-TYPE-CARRIER; rule X-SLTDI-PAS-EI; template AA-TYPE; ui/prototype/js/app.js; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 200 | `anima_animus.type.auxiliary` | Type mode ranked auxiliary | (h) ranking | the eight type.* mode scores, ranked | Yesod | template AA-TYPE; ui/prototype/js/app.js; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 201 | `anima_animus.type.inferior` | Type mode ranked inferior | (h) ranking | the eight type.* mode scores, ranked | Yesod | map familiar; map forms; map motion; modules/visualizer/resolver/motion.py; rule AA-TYPE-CARRIER; rule AA-TYPE-CARRIER-LOW; template AA-TYPE; ui/prototype/js/app.js; pattern: map familiar [anima_animus.type.]; modules/insights/engine.py [anima_animus.type.]; modules/visualizer/resolver/motion.py [anima_animus.type.%]; modules/visualizer/resolver/norm.py [anima_animus.type.] |
| 202 | `aacs.continuum` | Masculine–feminine placement (direct) | (b) sum or mean of answers | mean of the six 0-10 answers / 10 (at least 5 answered) | Yesod | modules/insights/engine.py; rule AACS-SIDE; pattern: modules/insights/engine.py [aacs.] |
| 203 | `borderline.coordinate` | Borderline coordinate (composite) | (c) total of totals / mix of keys | Borderline's own readings and the signals of PAS, QCAE, RAADS-R and Jyotish (feeds.py) | Tiferet | map forms; map motion; modules/visualizer/resolver/form.py; modules/visualizer/resolver/motion.py; rule BL-COORDINATE-CHANGED; rule BL-COORDINATE-HIGH; template BL-COORD; template CH-BL; template WHOLE-BL; ui/prototype/js/app.js; pattern: map clarity [borderline.*]; modules/insights/engine.py [borderline.] |
| 204 | `borderline.dsm.1` | DSM criterion 1: frantic efforts to avoid abandonment | (b) sum or mean of answers | 2 answers (dcs.1a, dcs.1b) | Tiferet | map forms; map motion; rule BL-DSM-1-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 205 | `borderline.dsm.2` | DSM criterion 2: unstable, intense relationships | (b) sum or mean of answers | 2 answers (dcs.2a, dcs.2b) | Tiferet | map forms; map motion; rule BL-DSM-2-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol projection_alchemical; symbol separatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 206 | `borderline.dsm.3` | DSM criterion 3: identity disturbance | (b) sum or mean of answers | 2 answers (dcs.3a, dcs.3b) | Tiferet | map forms; map motion; rule BL-DSM-3-HIGH; rule BL-DSM-3-LOW; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol coagulatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 207 | `borderline.dsm.4` | DSM criterion 4: impulsivity | (b) sum or mean of answers | 2 answers (dcs.4a, dcs.4b) | Tiferet | map forms; map motion; rule BL-DSM-4-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol green_lion; symbol sulphur; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 208 | `borderline.dsm.5` | DSM criterion 5: self-harm / suicidal behaviour | (b) sum or mean of answers | 2 answers (dcs.5a, dcs.5b) | Tiferet | map forms; map motion; rule BL-DSM-5-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol mortificatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 209 | `borderline.dsm.6` | DSM criterion 6: affective instability | (b) sum or mean of answers | 2 answers (dcs.6a, dcs.6b) | Tiferet | map forms; map motion; rule BL-DSM-6-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 210 | `borderline.dsm.7` | DSM criterion 7: chronic emptiness | (b) sum or mean of answers | 2 answers (dcs.7a, dcs.7b) | Tiferet | map forms; map motion; rule BL-DSM-7-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol ascensio_animae; symbol caput_mortuum; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 211 | `borderline.dsm.8` | DSM criterion 8: intense anger | (b) sum or mean of answers | 2 answers (dcs.8a, dcs.8b) | Tiferet | map forms; map motion; rule BL-DSM-8-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol calcinatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 212 | `borderline.dsm.9` | DSM criterion 9: stress-related paranoia or dissociation | (b) sum or mean of answers | 2 answers (dcs.9a, dcs.9b) | Tiferet | map forms; map motion; rule BL-DSM-9-HIGH; rule BL-DSM-TOP; rule X-BEHAVIOR-AHEAD-CRITERION-4; rule X-BEHAVIOR-AHEAD-IMPULSE; rule X-DIVERGENT-FIGURE-RELATIONSHIPS; rule X-DS-EXTREME-MOOD; symbol sublimatio; template BL-TOPCRIT; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 213 | `borderline.dsm.count` | DSM criteria at or above 0.5 | (e) count over a line | borderline.dsm.1-9 at or above 0.5 | Tiferet | map clarity; map motion; modules/visualizer/resolver/norm.py; rule BL-DSM-BELOW; rule BL-DSM-FIVE; rule X-BORDERLINE-EMPATHY-SIGNATURE; rule X-BORDERLINE-OR-AUTISTIC-SOCIAL; rule X-BORDERLINE-OR-SENSORY; rule X-CRITERIA-IN-SADE-SATI; rule X-NEGATIVE-FACE-CRITERIA; rule X-REPRESSION-CRITERIA; pattern: modules/visualizer/resolver/motion.py [borderline.dsm.%] |
| 214 | `borderline.ampd.identity` | AMPD Section III: identity | (n) nothing produces it | LPFS-BF, which the app does not ask | Tiferet | none; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 215 | `borderline.ampd.self_direction` | AMPD Section III: self direction | (n) nothing produces it | LPFS-BF, which the app does not ask | Tiferet | none; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 216 | `borderline.ampd.empathy` | AMPD Section III: empathy | (n) nothing produces it | LPFS-BF, which the app does not ask | Tiferet | none; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 217 | `borderline.ampd.intimacy` | AMPD Section III: intimacy | (n) nothing produces it | LPFS-BF, which the app does not ask | Tiferet | none; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 218 | `borderline.ampd.negative_affectivity` | AMPD Section III: negative affectivity | (n) nothing produces it | PID-5-BF, which the app does not ask | Tiferet | map motion; modules/visualizer/resolver/motion.py; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 219 | `borderline.ampd.antagonism` | AMPD Section III: antagonism | (n) nothing produces it | PID-5-BF, which the app does not ask | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-AMPD-ANTAGONISM; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 220 | `borderline.ampd.disinhibition` | AMPD Section III: disinhibition | (n) nothing produces it | PID-5-BF, which the app does not ask | Tiferet | none; pattern: map forms [borderline.ampd.*]; modules/symbols/lexicon/alchemy.json [borderline.ampd.*] |
| 221 | `borderline.icd11.severity` | ICD-11 PD severity | (n) nothing produces it | PDS-ICD-11, which the app does not ask | Tiferet | none |
| 222 | `borderline.icd11.pattern.1` | ICD-11 borderline pattern descriptor 1 | (f) same answers, another heading | borderline.dsm.1 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 223 | `borderline.icd11.pattern.2` | ICD-11 borderline pattern descriptor 2 | (f) same answers, another heading | borderline.dsm.2 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 224 | `borderline.icd11.pattern.3` | ICD-11 borderline pattern descriptor 3 | (f) same answers, another heading | borderline.dsm.3 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 225 | `borderline.icd11.pattern.4` | ICD-11 borderline pattern descriptor 4 | (b) sum or mean of answers | 2 answers (icd11bp.1, icd11bp.2) | Tiferet | none |
| 226 | `borderline.icd11.pattern.5` | ICD-11 borderline pattern descriptor 5 | (f) same answers, another heading | borderline.dsm.5 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 227 | `borderline.icd11.pattern.6` | ICD-11 borderline pattern descriptor 6 | (f) same answers, another heading | borderline.dsm.6 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 228 | `borderline.icd11.pattern.7` | ICD-11 borderline pattern descriptor 7 | (f) same answers, another heading | borderline.dsm.7 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 229 | `borderline.icd11.pattern.8` | ICD-11 borderline pattern descriptor 8 | (f) same answers, another heading | borderline.dsm.8 (the same two answers under the ICD-11 heading) | Tiferet | none |
| 230 | `borderline.icd11.pattern.9` | ICD-11 borderline pattern descriptor 9 | (b) sum or mean of answers | 4 answers (dcs.9a, dcs.9b, icd11bp.3, icd11bp.4) | Tiferet | none |
| 231 | `borderline.icd11.pattern.count` | ICD-11 borderline pattern: descriptors ≥ 0.5 | (e) count over a line | borderline.icd11.pattern.1-9 at or above 0.5 | Tiferet | none |
| 232 | `borderline.icd11.pattern.score` | ICD-11 borderline pattern: mean of nine descriptors | (c) total of totals / mix of keys | mean of borderline.icd11.pattern.1-9 | Tiferet | none |
| 233 | `borderline.cptsd.ptsd` | ITQ: ptsd | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | none; pattern: map forms [borderline.cptsd.*] |
| 234 | `borderline.cptsd.affect_dysregulation` | ITQ: affect dysregulation | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 235 | `borderline.cptsd.negative_self_concept` | ITQ: negative self concept | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 236 | `borderline.cptsd.disturbed_relationships` | ITQ: disturbed relationships | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | rule BL-CPTSD-ALL; pattern: map forms [borderline.cptsd.*] |
| 237 | `borderline.cptsd.impairment` | ITQ: impairment | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | none; pattern: map forms [borderline.cptsd.*] |
| 238 | `borderline.bollas.turbulence_as_primary_object` | Bollas: turbulence as primary object | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-TURBULENCE; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 239 | `borderline.bollas.borderline_objects` | Bollas: borderline objects | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 240 | `borderline.bollas.widening_gyre` | Bollas: widening gyre | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-WIDENING; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 241 | `borderline.bollas.merger_through_affliction` | Bollas: merger through affliction | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-MERGER-AFFLICTION; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 242 | `borderline.bollas.fullness_and_emptiness` | Bollas: fullness and emptiness | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-FULLNESS-EMPTINESS; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 243 | `borderline.bollas.screen_objects_and_the_contractual_false_self` | Bollas: screen objects and the contractual false self | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-SCREEN-SELF; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 244 | `borderline.bollas.vertiginous_self` | Bollas: vertiginous self | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-VERTIGINOUS; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 245 | `borderline.bollas.catastrophe_affinity` | Bollas: catastrophe affinity | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-CATASTROPHE; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 246 | `borderline.bollas.retreat_and_return` | Bollas: retreat and return | (b) sum or mean of answers | 2 answers (bollas block) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-BOLLAS-RETREAT-RETURN; template BL-BOLLAS; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 247 | `borderline.bollas.total` | Bollas constructs, mean | (c) total of totals / mix of keys | mean of the nine Bollas constructs | Tiferet | none; pattern: map forms [borderline.bollas.*]; modules/symbols/lexicon/alchemy.json [borderline.bollas.*] |
| 248 | `borderline.features.1` | Borderline feature 1 (Southward & Cheavens) | (a) one answer | PAI-BOR item 1 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule BL-FEATURE-1; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 249 | `borderline.features.2` | Borderline feature 2 (Southward & Cheavens) | (a) one answer | PAI-BOR item 2 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-FIRST-STAGE-IDENTITY; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 250 | `borderline.features.3` | Borderline feature 3 (Southward & Cheavens) | (a) one answer | PAI-BOR item 3 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 251 | `borderline.features.4` | Borderline feature 4 (Southward & Cheavens) | (a) one answer | PAI-BOR item 4 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule BL-FEATURE-4; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 252 | `borderline.features.5` | Borderline feature 5 (Southward & Cheavens) | (a) one answer | PAI-BOR item 5 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule BL-FEATURE-5; rule X-FIRST-STAGE-IDENTITY; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 253 | `borderline.features.6` | Borderline feature 6 (Southward & Cheavens) | (a) one answer | PAI-BOR item 6 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 254 | `borderline.features.7` | Borderline feature 7 (Southward & Cheavens) | (a) one answer | PAI-BOR item 7 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 255 | `borderline.features.8` | Borderline feature 8 (Southward & Cheavens) | (a) one answer | PAI-BOR item 8 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 256 | `borderline.features.9` | Borderline feature 9 (Southward & Cheavens) | (a) one answer | PAI-BOR item 9 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 257 | `borderline.features.10` | Borderline feature 10 (Southward & Cheavens) | (a) one answer | PAI-BOR item 10 (answer row, 0-3), reversed where keyed, rescaled to 0-1; without PAI-BOR, the mean of its mapped DSM / Bollas answers (params.json mapped_from_free_items) | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 258 | `borderline.features.11` | Borderline feature 11 (Southward & Cheavens) | (a) one answer | PAI-BOR item 11 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-FIRST-STAGE-IDENTITY; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 259 | `borderline.features.12` | Borderline feature 12 (Southward & Cheavens) | (a) one answer | PAI-BOR item 12 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 260 | `borderline.features.13` | Borderline feature 13 (Southward & Cheavens) | (a) one answer | PAI-BOR item 13 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 261 | `borderline.features.14` | Borderline feature 14 (Southward & Cheavens) | (a) one answer | PAI-BOR item 14 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 262 | `borderline.features.15` | Borderline feature 15 (Southward & Cheavens) | (a) one answer | PAI-BOR item 15 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 263 | `borderline.features.16` | Borderline feature 16 (Southward & Cheavens) | (a) one answer | PAI-BOR item 16 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 264 | `borderline.features.17` | Borderline feature 17 (Southward & Cheavens) | (a) one answer | PAI-BOR item 17 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 265 | `borderline.features.18` | Borderline feature 18 (Southward & Cheavens) | (a) one answer | PAI-BOR item 18 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | map motion; rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 266 | `borderline.features.19` | Borderline feature 19 (Southward & Cheavens) | (a) one answer | PAI-BOR item 19 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-FIRST-STAGE-IDENTITY; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 267 | `borderline.features.20` | Borderline feature 20 (Southward & Cheavens) | (a) one answer | PAI-BOR item 20 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule X-DESIRE-AHEAD-CLOSENESS; rule X-POLARITY-GAP-CLOSENESS; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 268 | `borderline.features.21` | Borderline feature 21 (Southward & Cheavens) | (a) one answer | PAI-BOR item 21 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 269 | `borderline.features.22` | Borderline feature 22 (Southward & Cheavens) | (a) one answer | PAI-BOR item 22 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 270 | `borderline.features.23` | Borderline feature 23 (Southward & Cheavens) | (a) one answer | PAI-BOR item 23 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; rule BL-FEATURE-23; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 271 | `borderline.features.24` | Borderline feature 24 (Southward & Cheavens) | (a) one answer | PAI-BOR item 24 (answer row, 0-3), reversed where keyed, rescaled to 0-1 | Tiferet | rule BL-CORE-EMOTION; rule BL-CORE-IDENTITY; rule BL-CORE-INTERPERSONAL; pattern: map forms [borderline.features.*]; modules/symbols/lexicon/alchemy.json [borderline.features.*]; modules/visualizer/resolver/motion.py [borderline.features.%] |
| 272 | `borderline.paibor.total` | PAI-BOR total | (c) total of totals / mix of keys | the 24 PAI-BOR answers (sum of the raw 0-3 answers, reversed where keyed); in old takes, from borderline.features.* with the 0-1 rescale undone by value_range | Tiferet | none |
| 273 | `borderline.paibor.affective_instability` | PAI-BOR affective instability | (b) sum or mean of answers | 6 PAI-BOR answers (stored as borderline.features.*) | Tiferet | none |
| 274 | `borderline.paibor.identity_problems` | PAI-BOR identity problems | (b) sum or mean of answers | 6 PAI-BOR answers (stored as borderline.features.*) | Tiferet | none |
| 275 | `borderline.paibor.negative_relationships` | PAI-BOR negative relationships | (b) sum or mean of answers | 6 PAI-BOR answers (stored as borderline.features.*) | Tiferet | none |
| 276 | `borderline.paibor.self_harm` | PAI-BOR self harm | (b) sum or mean of answers | 6 PAI-BOR answers (stored as borderline.features.*) | Tiferet | none |
| 277 | `borderline.states.anxiety` | Related state: anxiety | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 278 | `borderline.states.narcissistic` | Related state: narcissistic | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 279 | `borderline.states.ptsd` | Related state: ptsd | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 280 | `borderline.states.cptsd` | Related state: cptsd | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 281 | `borderline.states.depressive` | Related state: depressive | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-DEPRESSIVE; rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 282 | `borderline.states.dissociative` | Related state: dissociative | (n) nothing produces it | a screener the app does not ask (GAD-7, B-PNI, ITQ, PHQ-9, DES-B) | Tiferet | map forms; map motion; modules/visualizer/resolver/motion.py; rule BL-STATE-TOP (top_key over borderline.states.*); template BL-TOPSTATE (top_key over borderline.states.*); pattern: map forms [borderline.states.*]; modules/insights/rules/borderline.json [borderline.states.*]; modules/symbols/lexicon/alchemy.json [borderline.states.*]; modules/writeup/templates/borderline.json [borderline.states.*]; ui/prototype/js/app.js [borderline.states.] |
| 283 | `borderline.flags.self_harm_positive` | Self-harm item marked | (g) banding | dcs.5a, dcs.5b: either at 1 (Rarely) or above | Tiferet | modules/descent/gather.py; rule BL-SELF-HARM-MARKED; template BL-SELFHARM; template WHOLE-SELFHARM; pattern: modules/visualizer/resolver/binder.py [borderline.flags.]; modules/visualizer/resolver/motion.py [borderline.flags.] |
| 284 | `borderline.pid5bf.detachment` | PID-5-BF detachment | (n) nothing produces it | PID-5-BF, which the app does not ask | Tiferet | none |
| 285 | `borderline.pid5bf.psychoticism` | PID-5-BF psychoticism | (n) nothing produces it | PID-5-BF, which the app does not ask | Tiferet | none |
| 286 | `borderline.msi_bpd.count` | MSI-BPD: items answered yes | (n) nothing produces it | MSI-BPD, which the app does not ask | Tiferet | none |
| 287 | `borderline.msi_bpd.criteria` | MSI-BPD: criteria with a yes | (n) nothing produces it | MSI-BPD, which the app does not ask | Tiferet | none |
| 288 | `borderline.itq.ptsd_met` | ITQ: PTSD met | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | none |
| 289 | `borderline.itq.cptsd_met` | ITQ: complex PTSD met | (n) nothing produces it | ITQ, which the app does not ask | Tiferet | none |
| 290 | `borderline.feeds.pas.contact.state` | Feed pas.contact: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 291 | `borderline.feeds.pas.compensation.state` | Feed pas.compensation: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 292 | `borderline.feeds.pas.digit_symbol.state` | Feed pas.digit_symbol: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 293 | `borderline.feeds.pas.regression.state` | Feed pas.regression: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 294 | `borderline.feeds.raadsr.social_relatedness.state` | Feed raadsr.social_relatedness: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 295 | `borderline.feeds.raadsr.sensory_motor.state` | Feed raadsr.sensory_motor: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 296 | `borderline.feeds.qcae.contagion_vs_perspective.state` | Feed qcae.contagion_vs_perspective: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 297 | `borderline.feeds.jyotish.dasha.state` | Feed jyotish.dasha: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 298 | `borderline.feeds.jyotish.sade_sati.state` | Feed jyotish.sade_sati: on / fixed / off | (m) bookkeeping or quality | feeds.py: whether the feed was on, fixed or off for this run | Tiferet | none |
| 299 | `journal.entries_count` | Entries | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; ui/prototype/js/app.js; pattern: modules/insights/engine.py [journal.] |
| 300 | `journal.words` | Own words | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; rule WRITING-BOTH; rule WRITING-NONE; ui/prototype/js/app.js; pattern: modules/insights/engine.py [journal.] |
| 301 | `journal.quoted_words` | Quoted words | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 302 | `journal.mean_words` | Mean words per entry | (l) writing statistics | journal.words / journal.entries_count | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 303 | `journal.median_words` | Median words per entry | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 304 | `journal.max_words` | Longest entry (words) | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 305 | `journal.first` | First entry (UTC) | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 306 | `journal.last` | Last entry (UTC) | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 307 | `journal.first_local` | First entry (local) | (l) writing statistics | journal.first in the entry's local zone | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 308 | `journal.last_local` | Last entry (local) | (l) writing statistics | journal.last in the entry's local zone | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 309 | `journal.span_days` | Days from first to last entry | (l) writing statistics | (epoch of the last entry - epoch of the first) / 86400, rounded to 2 places (modules/intake/readings.py journal_counts; for a take stored before its entries, from journal.first and journal.last); not whole days + 1 as intake.span_days | Hod | map clarity; rule JOURNAL-RHYTHM; rule JOURNAL-SHORT-SPAN; rule JOURNAL-SPARSE; rule JOURNAL-VOLUME; rule X-JOURNAL-BEFORE-SADE-SATI; template WRITE-JOURNAL; ui/prototype/js/app.js; pattern: modules/insights/engine.py [journal.] |
| 310 | `journal.active_days` | Days with an entry | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 311 | `journal.max_gap_days` | Longest gap between entries (days) | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 312 | `journal.titled` | Entries with a title | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 313 | `journal.time_inferred` | Entries whose time was inferred | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 314 | `journal.with_quotes` | Entries with quoted material | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 315 | `journal.by_year` | Entries per year | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 316 | `journal.sources` | Journal sources | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 317 | `journal.conversations` | Distinct journals / blogs | (l) writing statistics | counted from the journal entries (modules/intake/readings.py journal_counts, which modules/intake/cli.py journal_stats calls) | Hod | none; pattern: modules/insights/engine.py [journal.] |
| 318 | `consistency.divergences` | Flagged divergences (with prompt, explanation) | (m) bookkeeping or quality | the flagged comparisons, with the owner's explanations | Da'at | map clarity; modules/insights/engine.py; modules/visualizer/resolver/fidelity.py; rule NEXT-CONSISTENCY-RUN; rule NEXT-DIVERGENCES; rule X-POLARITY-GAP-DIVERGENCES; server/examrunner/app.py; server/examrunner/runner.py; template CONS-SOME; ui/prototype/js/app.js; pattern: modules/insights/engine.py [consistency.] |
| 319 | `consistency.comparisons` | Every comparison made, with its size | (m) bookkeeping or quality | pairs and groups of answers across exams (overlap registry), each with its magnitude | Da'at | none; pattern: modules/insights/engine.py [consistency.] |
| 320 | `consistency.count` | Divergences flagged | (e) count over a line | the length of consistency.divergences | Da'at | modules/consistency/check.py (trace on run, in memory); template CONS-NONE; template CONS-SOME; pattern: modules/insights/engine.py [consistency.] |
| 321 | `consistency.unexplained` | Divergences without an explanation | (e) count over a line | consistency.divergences without an explanation | Da'at | modules/consistency/cli.py (explain prints it); template CONS-SOME; pattern: modules/insights/engine.py [consistency.] |
| 322 | `consistency.severity` | Weighted size of flagged divergences | (c) total of totals / mix of keys | consistency.comparisons: weighted magnitude of the flagged ones | Da'at | none; pattern: modules/insights/engine.py [consistency.] |
| 323 | `consistency.asked_once` | Answers derived under ask-once | (m) bookkeeping or quality | answers filled from another exam under ask-once | Da'at | none; pattern: modules/insights/engine.py [consistency.] |
| 324 | `consistency.compared` | Overlap groups compared | (e) count over a line | the length of consistency.comparisons | Da'at | none; pattern: modules/insights/engine.py [consistency.] |
| 325 | `consistency.score.total` | Consistency score, all exams | (c) total of totals / mix of keys | consistency.comparisons: 1 - weighted mean magnitude | Da'at | modules/visualizer/resolver/fidelity.py; ui/prototype/js/app.js; pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 326 | `consistency.score.qcae` | Consistency score, qcae | (c) total of totals / mix of keys | consistency.comparisons that qcae took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 327 | `consistency.score.raadsr` | Consistency score, raadsr | (c) total of totals / mix of keys | consistency.comparisons that raadsr took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 328 | `consistency.score.soir` | Consistency score, soir | (c) total of totals / mix of keys | consistency.comparisons that soir took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 329 | `consistency.score.pasq` | Consistency score, pasq | (c) total of totals / mix of keys | consistency.comparisons that pasq took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 330 | `consistency.score.anima_animus` | Consistency score, anima_animus | (c) total of totals / mix of keys | consistency.comparisons that anima_animus took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 331 | `consistency.score.jyotish` | Consistency score, jyotish | (c) total of totals / mix of keys | consistency.comparisons that jyotish took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 332 | `consistency.score.aacs` | Consistency score, aacs | (c) total of totals / mix of keys | consistency.comparisons that aacs took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 333 | `consistency.score.paibor` | Consistency score: PAI-BOR | (c) total of totals / mix of keys | consistency.comparisons that paibor took part in | Da'at | modules/visualizer/resolver/fidelity.py (consistency.score.<exam>); pattern: modules/visualizer/resolver/fidelity.py [consistency.score.%]; ui/prototype/js/app.js [consistency.score.] |
| 334 | `intake.messages` | Messages in the chat export | (l) writing statistics | the chat export manifest | Hod | rule INTAKE-VOLUME; rule WRITING-BOTH; rule WRITING-NONE; pattern: modules/insights/engine.py [intake.] |
| 335 | `intake.coverage` | Export coverage (complete / sample) | (m) bookkeeping or quality | the chat export manifest (complete or sample) | Hod | rule INTAKE-SAMPLE; pattern: modules/insights/engine.py [intake.] |
| 336 | `intake.chunks_total` | Chunks exported | (l) writing statistics | the chat export manifest | Hod | none; pattern: modules/insights/engine.py [intake.] |
| 337 | `intake.actors` | Actors (speakers) | (l) writing statistics | the chat export manifest | Hod | rule INTAKE-VOLUME; pattern: modules/insights/engine.py [intake.] |
| 338 | `intake.span_days` | Days covered | (l) writing statistics | intake.last_day - intake.first_day + 1 | Hod | rule INTAKE-VOLUME; pattern: modules/insights/engine.py [intake.] |
| 339 | `intake.first_day` | First day | (l) writing statistics | the chat export manifest | Hod | template WRITE-CHAT; pattern: modules/insights/engine.py [intake.] |
| 340 | `intake.last_day` | Last day | (l) writing statistics | the chat export manifest | Hod | template WRITE-CHAT; pattern: modules/insights/engine.py [intake.] |
| 341 | `intake.reactions` | Reactions | (n) nothing produces it | chat intake analysis: no built code writes it | Hod | none; pattern: modules/insights/engine.py [intake.] |
| 342 | `intake.subject` | Which actor is the subject | (n) nothing produces it | chat intake analysis: no built code writes it | Hod | none; pattern: modules/insights/engine.py [intake.] |
| 343 | `intake.subject_share` | Subject's share of the messages | (n) nothing produces it | chat intake analysis: no built code writes it | Hod | none; pattern: modules/insights/engine.py [intake.] |
| 344 | `insights.active` | Insights that fired, by rank | (i) lookup or routing | the insight rules applied to the gathered profile | Malkhut | none |
| 345 | `insights.unlock` | Exams that would unlock rules | (m) bookkeeping or quality | insights engine: what more answers would let run | Malkhut | none |
| 346 | `insights.blocked` | Rules blocked until a value is defined | (m) bookkeeping or quality | insights engine: what more answers would let run | Malkhut | none |
| 347 | `symbol.active` | Active symbols (bindings matched) | (i) lookup or routing | the symbol bindings matched against the gathered profile | the letters (symbols) | map clarity; map familiar; map forms; map metals; map style; modules/descent/gather.py; modules/visualizer/resolver/form.py; modules/visualizer/resolver/metal.py; modules/visualizer/resolver/style.py; modules/writeup/engine.py; ui/prototype/js/app.js |
| 348 | `subject.birth.date` | Birth date | (a) one answer | one field on the About you screen | Keter | map familiar; modules/insights/engine.py |
| 349 | `subject.birth.time` | Birth clock time | (a) one answer | one field on the About you screen | Keter | none |
| 350 | `subject.birth.time_uncertainty_min` | Birth time uncertainty (minutes) | (a) one answer | one field on the About you screen | Keter | none |
| 351 | `subject.birth.place` | Birth place name | (a) one answer | one field on the About you screen | Keter | none |
| 352 | `subject.birth.lat` | Birth latitude | (i) lookup or routing | subject.birth.place through the GeoNames gazetteer (or a point given with the place) | Keter | map skybox; modules/visualizer/resolver/sky.py |
| 353 | `subject.birth.lon` | Birth longitude | (i) lookup or routing | subject.birth.place through the GeoNames gazetteer (or a point given with the place) | Keter | map skybox; modules/visualizer/resolver/familiar.py; modules/visualizer/resolver/sky.py |
| 354 | `subject.birth.tz` | Birth time zone | (i) lookup or routing | the point through the time-zone provider | Keter | map skybox; modules/visualizer/resolver/sky.py |
| 355 | `subject.birth.geonameid` | GeoNames id of the place | (i) lookup or routing | subject.birth.place through the GeoNames gazetteer (or a point given with the place) | Keter | none |
| 356 | `subject.birth.utc` | Birth instant in UTC | (i) lookup or routing | subject.birth.date + time + tz (server/examrunner/birthtime.py) | Keter | map skybox; modules/visualizer/resolver/sky.py |
| 357 | `subject.birth.utc_offset` | UTC offset at birth | (i) lookup or routing | subject.birth.date + time + tz (server/examrunner/birthtime.py) | Keter | none |
| 358 | `subject.birth.offset_source` | Where the offset came from | (m) bookkeeping or quality | birthtime.py: how the offset was found | Keter | none |
| 359 | `subject.birth.time_check` | tz database reading of the local time | (m) bookkeeping or quality | birthtime.py: how the offset was found | Keter | none |
| 360 | `subject.sex_at_birth` | Sex at birth | (a) one answer | one field on the About you screen | Keter | map clarity; pattern: modules/insights/engine.py [subject.] |
| 361 | `subject.gender_identity` | Gender identity | (a) one answer | one field on the About you screen | Keter | map clarity; pattern: modules/insights/engine.py [subject.] |
