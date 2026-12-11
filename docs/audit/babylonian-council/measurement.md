# Babylonian council: measurement position

Councilor: measurement (psychometrics and fidelity). Remit: how the Babylonian values behave in
the fidelity and clarity model (`modules/visualizer/resolver/fidelity.py`,
`modules/visualizer/maps/clarity.json`, `docs/visualizer/clarity-and-scene.md`), their consistency
with the Jyotish confidence (0.925) and the other modules, and with the decisions council's
fidelity formula `F_m = C_m·(0.30R + 0.30K + 0.40Q)` (`docs/audit/decisions-council/resolution.md`
§4). Written without reading the other two positions.

Yardstick: the owner's launch instruction (a real, tradition-grounded Babylonian reading as the sky
complement to Jyotish, modelled on the Chaldeans' warning to Alexander) and ruling D7, "It should
not override but complement; higher fidelity" (`implementation_plan.md:215-221`): the birth chart's
fidelity is `1 − (1 − f_j)(1 − f_b)`, and where one reading must be chosen the higher fidelity
leads, Jyotish on a tie. The owner's TODO also ordains a *lower* confidence for the Babylonian
reading than for Jyotish (`docs/research/babylonian-sky/integration.md:3`). Neither is reopened.

Access marks as in the decisions council: **repo** (read here, with line numbers), **run** (computed
here; the scripts are described in §0 so anyone can repeat them), **recall** (stated from knowledge
of the published work, not re-read). Confidence: **high** (the evidence decides it), **medium** (a
defensible choice among close options), **low** (a placeholder or a judgment no data in hand can
settle).

## 0. What I ran

1. **The resolver**, on the three Babylonian samples alone and added to `sample_jyotish_only.json`
   (Jyotish 5/5 inputs, birth-time uncertainty u = 15, 60, 120 min) and to `sample_full.json`,
   with the test helpers `with_babylonian` and `babylonian_full`
   (`modules/visualizer/resolver/tests/test_resolver.py:236-257`), the confidence overwritten per
   run. Output: `clarity.jyotish`, `clarity.babylonian`, `clarity.total`, `emergence_name`,
   `sky.tradition`, `familiar.tradition`, `sky_detail`.
2. **The driver's `window` command** (`modules/babylonian/build/drv_bab astrofait window JD0 JD1 38`)
   on 1,460 dates (every other day, 2000-2007): how often each body's sign changes inside the
   date-only window (00:00 at UTC+14 to 24:00 at UTC−12, 50 hours; `modules/babylonian/cli.py:61-63`)
   and inside one civil day (24 hours).
3. **The engine** (`python -m babylonian chart`) on 100 random dates 1950-2019. For each date, the
   date-only reading and the date + place reading (one of 12 cities) were each compared with 12
   exact-instant readings spread evenly over the same window: the "truth" a birth at that instant
   would give. Agreement = share of the 12 instants at which the lower-level value equals the exact
   one. A first pass (150 dates, 6 instants including the window ends) gave the same picture.
   Caveat: the visibility code was being switched to the Swiss Ephemeris `swehel` module (D2,
   commit d090b0b) while this ran, so the visibility rows may move by a point or two; nothing
   below depends on them.

## 1. Confidence values (D3: date 0.35, date + place 0.45, full 0.55)

The values sit in four places that must stay equal: `modules/babylonian/engine.py:24`,
`modules/profile/uprofile/ingest.py:52`, `clarity.json` `tables.babylonian.confidence_by_input_level`
(`:1431-1436`) and the fallback `tables.reliability.babylonian` (`:1392`, 0.35) (repo).

### 1.1 What the values do (run)

Babylonian coverage is items answered / 3 (date, place, time; `clarity-and-scene.md` §2.2), so it is
1/3, 2/3, 1 by level. `n_eff` is fixed at 1 (`fidelity.py:146-147`), so R = 0.393; there is no
retest, self-observer, cross-module or divergence evidence, so K is the prior 0.5. Only Q varies.

| Level | C | F_b (current) | `clarity.total` alone | Stage alone | `sky_detail` |
|---|---|---|---|---|---|
| date | 0.333 | 0.136 | 0.019 | membrane | 0.109 |
| date + place | 0.667 | 0.299 | 0.042 | membrane | 0.239 |
| full | 1.000 | 0.488 | 0.068 | membrane | 0.391 |

- **Q moves F only a little.** ΔF = C·0.40·ΔQ: changing the date-only Q by 0.17 moves F_b by 0.023
  and `clarity.total` by 0.003. Coverage, not confidence, sets the gap between levels: date-only
  F_b is 28% of full F_b.
- **No gate depends on these values.** `clarity.gate.babylonian` is coverage > 0. The insights rule
  NEXT-CONFIDENCE-LOW (`modules/insights/rules/data.json:122-130`, threshold 0.5) would have fired on
  0.35 and 0.45, but birth readings are excluded from `min_confidence()`
  (`modules/insights/engine.py:445, 552-554`). No emergence stage changes: a birth chart alone
  stays in membrane at any value, and with the full profile the Babylonian reading moves the total
  from 0.755 to 0.765 (Q 0.55) or 0.767 (Q 0.70), stage figure either way.
- **chart_lead in practice is decided at the full level only.** The server runs Jyotish only when
  time and place are both known (`server/examrunner/pipeline.py:370-381`), and then the Babylonian
  reading is `full` too. So the date and date + place values never compete with Jyotish outside
  synthetic tests (`test_resolver.py:515-521` sets Jyotish to 1/5 inputs by hand). At full level,
  with one birth-time source each and no retest data, Jyotish and Babylonian have equal C, R, K, and
  the lead turns on Q alone: Q_j = 1 − 0.6·min(1, u/120) (`clarity-and-scene.md:171`) against Q_b.
  The Babylonian reading leads when u > 200·(1 − Q_b): **u > 90 min at Q_b = 0.55** (80 at 0.60,
  60 at 0.70). Confirmed by the run: u = 60 Jyotish leads, u = 120 Babylonian leads (sky and
  familiar).

| Jyotish 5/5 + Babylonian full (current) | F_j | F_b | Lead | `total` |
|---|---|---|---|---|
| u = 15 | 0.638 | 0.488 | jyotish | 0.114 |
| u = 60 | 0.548 | 0.488 | jyotish | 0.108 |
| u = 120 | 0.428 | 0.488 | babylonian | 0.099 |

### 1.2 What Q should mean here

In this model Q is not the same kind of number for every module, but within each family it is
consistent:

- For the questionnaires Q is the instrument's reliability (alphas, `clarity-and-scene.md` §2.5) and
  does **not** fall when items are missing; coverage carries completeness. A half-answered QCAE keeps
  Q = 0.80 and gets C = 0.5.
- For Jyotish Q is the **precision** of the computed chart given the birth time: it depends on u
  only, not on which inputs are missing (a missing place lowers C, not Q). The 0.6 is the share of
  the Jyotish reading that hangs on the hour (lagna and whole-sign houses), lost at 120 min because
  "Lagna changes sign about every 2 hours" (`clarity-and-scene.md:171`). Jyotish carries no
  discount for the tradition itself: the project builds tradition readings and does not measure
  their validity.

On either footing, the Babylonian Q should be **the confidence in what the reading at that level
shows**, with the missing inputs already counted once by coverage. The D3 steps (0.35, 0.45, 0.55)
count the missing inputs a second time. Classical test theory keeps the two apart: reliability is
a property of the scores obtained, completeness is not part of it (Lord & Novick 1968, *Statistical
Theories of Mental Test Scores*, ch. 3; recall).

That leaves two parts: a **level-free factor V** for the reading as a reconstruction (the
owner-ordained "lower confidence": a modern calendar the scribes never kept, the 19-year cycle run
2,300 years past its last attested use, `docs/modules/babylonian.md:81-84`; 21 of 35 omen records
`proposed`, `modules/babylonian/data/omens.json`, run; "has come forth" read as first visibility,
`babylonian.md:190-191`), and a **precision factor p(level)** for how often what is shown is right.

### 1.3 How precise each level is (run)

Agreement of the shown value with the exact-instant value, over the window (100 dates × 12 instants):

| Element (the horoscopes' components, `docs/modules/babylonian.md:5-10`) | date | date + place |
|---|---|---|
| Moon's sign (shown as a range when uncertain) | 0.78 | 0.90 |
| Sun, Jupiter, Venus, Mercury, Saturn, Mars signs | 0.98-1.00 | 0.99-1.00 |
| Month (with intercalary flag) | 0.98 | 0.99 |
| **Day of the month** (shown as one value, no flag) | **0.50** | **0.76** |
| Lunar Three | 0.99 | 0.99 |
| Nearest solstice or equinox | 0.99 | 1.00 |
| Birth-month eclipse (kind, land, Jupiter present) | 0.99 | 0.99 |
| Visibility of the five planets | 0.98 | 1.00 |
| Watch; Moon to Normal Star | not shown | not shown |

Mean over the six components each level shows (date line = month and day): **p = 0.94 (date),
0.97 (date + place), 1.00 (full, exact time)**. The engine already withholds what it cannot know
(Moon sign flagged, watch and Moon–Normal Star absent, sign omens only when the sign is certain,
`modules/babylonian/reading.py:33`), so what it shows is right most of the time at every level. The
one weak element is the day of the month (§2).

For comparison, the content each level holds out of the full reading (missing components counted
as 0): 0.77 (date), 0.79 (date + place), 1.00 (full). Coverage gives these levels 0.33 and 0.67.

### 1.4 The full value

With V = Q_full, the constraints are:

1. **Lower than Jyotish** (TODO; `implementation_plan.md:207-208`): with full data and the default
   u = 15, Jyotish leads (plan D7 text: "with full data that is Jyotish"). Holds for any Q_full
   below 0.925.
2. **Where the lead should turn.** The lagna moves 0.2507°/min (`clarity.json:1425`); at ±u minutes
   its window is 0.5u degrees, so the lagna sign is in doubt with probability about u/60 and always
   in doubt from u = 60. The Jyotish formula itself has lost three quarters of its time-dependent
   weight at u = 90. A crossover between 60 and 90 min is defensible; 90 (Q_full 0.55) keeps Jyotish
   leading for every birth time known to within an hour and a half, which honours "with full data
   that is Jyotish" for ordinary birth records, while the Babylonian reading, which names no lagna,
   takes the sky once the lagna is indeterminate past that.
3. **The complement formula assumes independent evidence.** `1 − (1 − f_j)(1 − f_b)` is a noisy-OR
   (Pearl 1988, *Probabilistic Reasoning in Intelligent Systems*, §4.3; recall), exact only when
   the two readings fail independently. They share the birth data and the ephemeris, so an error in
   the birth time hits both. The owner's formula is in force; the measurement consequence is not to
   raise Q_full above what the reconstruction earns, since every 0.05 on Q_full adds to the joint
   chart fidelity (0.815 at 0.55, 0.836 at 0.70 with Jyotish u = 15) evidence that is partly the
   same evidence counted again.
4. **Time dependence of the Babylonian reading itself.** From §1.3, about 21% of the reading's
   content needs the hour (1 − 0.79), against Jyotish's 60%, and it resolves at the scale of hours
   (thirds of day or night, sunset), not minutes. So a fixed Q_full that ignores u is acceptable:
   letting it fall with u on a 12-hour scale would move the crossover from 90 to about 93 min.

V cannot be estimated from data in hand: it is a judgment. 0.55 meets all four constraints and I
keep it.

### 1.5 Vote

| Level | Value | Derivation | Confidence |
|---|---|---|---|
| date | **0.52** | 0.55 × 0.94 | medium |
| date + place | **0.53** | 0.55 × 0.97 | medium |
| full | **0.55** (keep) | V; crossover with Jyotish at u = 90 min | medium |
| fallback `tables.reliability.babylonian` | **0.52** (= date) | used only when an observation has neither a confidence nor a known `input_level` | medium |

Effect (run): F_b date 0.136 → 0.159, date + place 0.299 → 0.320, full unchanged at 0.488;
`clarity.total` alone 0.019 → 0.022 and 0.042 → 0.045; no change of stage, gate or lead in any case
run. If the engine later flags the uncertain day (§2), p rises to about 0.99 at both lower levels and
the three values converge on 0.55; that would be a recalculation, not a new decision.

Dissent I expect and answer: "a date-only reading should look much less confident than a full one".
It already does: its fidelity is a third of the full reading's, through coverage. Q is the
confidence in what is shown, and what is shown is right 94% of the time.

### 1.6 Observations for the owner (not voted; nothing here adds a rule)

- **Coverage is the lever that matters.** Coverage 1/3 and 2/3 under-reads the content the lower
  levels hold (0.77 and 0.79 of the full reading, §1.3). If the owner wants date-only and
  date + place readings to weigh nearer what they contain, the coverage term (items_total 3) is the
  place, not the confidence. Not in my remit's vote.
- **Date, zone and time without a place** gets `input_level: date` and confidence 0.35 but
  `items_answered: 2` (`modules/babylonian/cli.py:52, 66`; run: date 1990-01-01, 23:00 UTC). It
  carries the exact instant (Moon exact, day exact at Babylon), so it is at least as precise as
  date + place. Taking the confidence from the number of inputs (2 → the date + place value) rather
  than the level label removes the inversion.
- **Birth-time sources.** Jyotish takes `n_eff` = `birth_time_sources` (`fidelity.py:144-145`); the
  Babylonian full reading, which uses the same time, stays at 1 (`:146-147`). With two sources Jyotish
  gains R 0.393 → 0.632 and a retest K, the Babylonian reading gains nothing. Using the same
  `birth_time_sources` for the full Babylonian reading would treat the shared evidence alike.
- **The server's "leading" chart** is Jyotish whenever both are computed
  (`server/examrunner/pipeline.py:373-374`), while the scene's `sky.tradition` follows fidelity
  (`skybox.json` rule 54). For u > 90 min they disagree. The `time_uncertainty_min` the server has is
  passed to Jyotish only (`:397-398`).
- **No Jyotish–Babylonian cross-check pair.** Adding one to `tables.cross_checks` would raise K for
  both by a computation agreeing with itself (same ephemeris, same birth data): shared-method
  dependence of the kind Yen 1993 (*J. Educ. Meas.* 30(3), 187-213; recall) describes for items.
  I recommend against it if it is ever proposed.

## 2. The date-only frame

### 2.1 The frame itself: it does not overclaim

`sphere.py` (`modules/visualizer/astrofait/sphere.py:18-25, 229-252`), the skybox rule for the date
frame (`modules/visualizer/maps/skybox.json:1451-1463`, `resolver/sky.py:360-366`) and
`docs/visualizer/astrofait-render.md` §5.1 draw ecliptic-up with the Sun at the east point, no
horizon, no below-horizon dimming (1.0), no diurnal turn, no day or night (`sky.day_birth` only for
`full`), uniform brightness (no dig bala), `conventional: true`, and the east point declared a frame
reference, not an ascendant. No hour-dependent quantity is drawn as known. **Vote: keep the frame.**
Confidence: high.

### 2.2 Where the date-only reading does claim more than the input supports (run)

1. **The "44% of days" figure is wrong for the date-only window.** It is the share for one 24-hour
   civil day (horoscopes.md:377, "43.9% of civil days"). The date-only window without a zone is
   50 hours, and the Moon's sign changes inside it on **91.6%** of 1,460 dates (24-hour window:
   43.2%). The Sun's sign is in doubt on 7.1% of date-only readings, Mercury 8.5%, Venus 7.4%, Mars
   3.9%. The figure appears in `implementation_plan.md:42`, `docs/modules/babylonian.md:52-53`,
   `docs/visualizer/familiar.md:335` and `skybox.json:1504`. The engine and the skybox behave
   correctly (they read the real range); the text overstates how often the Moon is known, and with
   it how often the familiar comes from the Moon (about 8% of date-only readings, not 56%).
   Recommend correcting the text: date only without a zone ≈ 92%, with a zone or a place ≈ 44%.
   Confidence: high.
2. **The day of the month is shown as one value.** The 50-hour window spans three Babylonian days on
   every date (100 of 100); the shown day is right for 50% of the window. With a place, the civil day
   always contains a sunset, so two days are possible on every date and the shown day is right 76%
   of the time (a birth after local sunset belongs to the next day, `babylonian.md:59-60`; run:
   Seattle 1990-01-01, noon day 3, 23:00 day 4). The positions carry `sign_uncertain` and
   `lon_range`; the calendar carries nothing. Recommend the same treatment: the window's day range
   (and month, when a month boundary falls inside: 7% of date-only, 6% of date + place readings)
   beside the noon value. Confidence: high.
3. **Two omen conditions are read at the noon moment only.** `moon_come_forth` (day 1,
   `reading.py:19-20`) inherits item 2: in the first pass it was selected on 9 of 150 date-only
   readings and failed for part of the window on all 9. `moon_latitude_rising` (`:29-30`) failed for
   part of the window on 10 of the 34 readings that selected it. Overall 8% (second pass) to 15%
   (first pass, window ends included) of date-only readings, and 7% of date + place readings, show
   an omen that does not hold over the whole window; an omen that is shown holds on average over
   99.5% of it. The sign omens already avoid this (`reading.py:33`, only when the sign is certain).
   Recommend evaluating these conditions over the window as the sign lines are, so a condition that
   holds for only part of the window is shown as such. Confidence: medium (the size is small; the
   treatment should match the one already in the engine).
4. **The armillary shows every body to the arcminute.** The hover text prints degree and minute at
   the reading moment (`armillary.html:144, 344`). At date-only the window moves the Sun about 2.1°,
   Mars about 1.5° and a fast Mercury several degrees, so the minute is false precision for every
   body, not only the Moon, whose window is already shown (`:347`). `objects[].lon_range` is in the
   sphere JSON for every Babylonian body. Recommend showing the window range for every body when the
   frame is `date` or `place` (or the degree without minutes). Confidence: medium.
5. **The place frame dims bodies below a conventional noon horizon in the skybox.** The skybox does
   not turn (`resolver/sky.py:345-358`, `below_horizon_dim` 0.35, rule 45), so which bodies are dimmed
   is the noon answer to a question the input cannot answer; the armillary turns the same frame
   (`astrofait-render.md` §5.1), and the skybox keeps the night dome for the same reason. This is the
   place frame, not the date frame, but it is the one hour-dependent quantity the conventional frames
   still draw. Recommend dim 1.0 for `place`, as for `date`, unless the skybox turns the sky.
   Confidence: medium.

None of these is a disclaimer or a restriction: each shows a value at the precision the input
gives, as the engine already does for the signs.

## 3. Sign colours and familiar creatures

**Sign colours** (`skybox.json:2184`, `tables.babylonian_signs`, status `proposed`): twelve hues 30°
apart, no colour attested. Measured (run): the smallest CIE76 ΔE*ab between any two is 14.2
(adjacent pairs 14-42), well above a just-noticeable difference of about 2.3 (Sharma 2003, *Digital
Color Imaging Handbook*, ch. 1; recall), so all twelve are told apart; L* runs 35-64. An even hue
wheel encodes identity and the cyclic order of the zodiac and nothing else, which is all the sources
support; the emphasis the reading does support (the Sun's sign, the Moon's) is carried by opacity
(`skybox.json` rule 50). **Vote: keep.** Confidence: low (the choice of hues is design's remit).

**Familiar creatures for the seven proposed signs** (`modules/visualizer/maps/familiar.json:5723`
ff.): the identities are the Assyriology councilor's remit. **Defer.** One measurement note for the
council: two rows map a sign onto another sign's creature, Twins → lion (= Lion) and Scales →
scorpion (= Scorpion), so for four of twelve signs the creature does not identify the sign. Scales →
scorpion rests on an attested equivalence ("Pincer of the Scorpion", Rochberg 1998 p. 57, cited at
`familiar.json` Scales); Twins → lion rests on a recall-only source. Also, since the Moon's sign is
in doubt on about 92% of date-only readings (§2.2), the date-only familiar is almost always the
Sun's sign creature, that is, a creature of the birth month.

## 4. Votes

| Item | Value | Confidence |
|---|---|---|
| 1. Confidence, date | 0.52 (from 0.35) | medium |
| 1. Confidence, date + place | 0.53 (from 0.45) | medium |
| 1. Confidence, full | 0.55 (keep) | medium |
| 1. Fallback `reliability.babylonian` | 0.52 (= date) | medium |
| 2. Date-only frame | keep as is | high |
| 2. "44% of days" text | correct: ≈ 92% date only, ≈ 44% with a zone or place | high |
| 2. Day (and month) of the Babylonian calendar | show the window's range, as for signs | high |
| 2. Day-1 and Moon-latitude omens | evaluate over the window, as the sign omens are | medium |
| 2. Armillary hover at `date` / `place` | window range (or whole degrees) for every body | medium |
| 2. `place` frame below-horizon dimming (skybox) | 1.0 unless the sky turns | medium |
| 3. Sign colours | keep the even hue wheel | low |
| 3. Familiar creatures (seven signs) | defer (Assyriology); note on Twins/Lion and Scales/Scorpion | — |
