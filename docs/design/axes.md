# Axes: every dimension the system measures

Internal document, written for the owner (VISION.md, fourteenth statement: "explicitly list every
axis we are testing for, and list all dimensions measured"). The tables were generated from the
registries, not from memory:

- `modules/profile/uprofile/registry/axes.json`, the axis registry: one row per profile key, with
  type, levels, range, unit, aggregation and status;
- `modules/structure/tree.json`, `ruling.namespace_stations`, for the station of each key;
- the exam definitions (`modules/exams/defs/*.json`) and the scorers, for the source items.

The rules used to fill the columns the registry does not hold (plain name, measured or derived,
shown to subject) are set out in the section "How the columns were filled". Scores, ranges and formulas are shown
in full because this document is internal. What the subject sees on screen is a separate matter,
recorded in each table's last column.

[`dimensionality.md`](dimensionality.md) explains how each stage transforms these keys.

## The answer in short

- **288 profile keys** are registered (`axes.json`, 15 namespaces).
- **155** are continuous (sums, means, 0–1 shares, raw counts), **18** are circular (planet
  longitudes, 0–360°), **15** are ordinal, **57** are categorical, **4** are boolean, and **39** are
  dates, times, text, lists or open values.
- **168** are measured (computed straight from the instrument's own answers, or by an engine from
  the birth data), **100** are derived from other keys, and **17** are bookkeeping. **3** have no
  producer in the code.
- **21** registered keys are not produced by the app today. 17 Borderline keys need instruments the
  app does not give (LPFS-BF, PID-5-BF, PDS-ICD-11, ITQ, GAD-7, PHQ-9, DES-B, B-PNI). One QCAE key
  is written only to `extra`. Three `intake.*` keys have no producer.
- **The psychological core**: **97 measured keys** come from questions the app asks: Borderline 45,
  Anima/Animus 24, PAS 15, QCAE 5, RAADS-R 4, SOI-R 3, AACS 1. Of these, 77 are continuous,
  12 ordinal, 7 categorical and 1 boolean. Two sum-to-one constraints leave **95 free values**.
  Counting the derived ones too, **104 continuous psychological keys** are produced today.
- **One 3-D view can show 7 of them at once**: x, y and z position, hue, marker size, marker shape
  and opacity. An 8th, time, can be added by animation or by trails. Everything beyond that needs
  presets, free assignment, small multiples, a parallel-coordinates view, or a projection (section
  "Representation").

Terms:

- **Continuous**: a number on a scale where in-between values mean something.
- **Ordinal**: ordered levels with no fixed distance between them (u+ u o c c+).
- **Categorical**: unordered levels (anima / animus).
- **Circular**: an angle, where 359° sits next to 0°.
- **Measured**: computed from the instrument's own items, or by an engine from the birth data.
- **Derived**: computed from other profile keys; the keys used are named in the table.
- **Bookkeeping**: describes the run, not the person (for example a feed switched on or off).
- **Station**: the sefirah the namespace sits at.

The **"Shown to subject"** column follows `TODO.md` §2. Instrument scores are never shown on
screen (the subject reads words), while dates, periods and dasha lords are exact. Chart placements
appear by name.

## Per-module tables

Each table has one row per profile key, in the order of `axes.json`. "Range or values" comes from
the registry's `min`, `max` or `levels`. Where the registry gives none, the unit is shown instead.

### subject.* — About you (Keter)

14 keys (`axes.json`). Station: Keter.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `subject.birth.date` | Birth date | date | date YYYY-MM-DD | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered) | Yes (own entry) |
| `subject.birth.time` | Birth clock time | time of day (cyclic) | local clock time HH:MM | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered) | Yes (own entry) |
| `subject.birth.time_uncertainty_min` | Birth time uncertainty (minutes) | continuous | 0 – open | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered) | Yes (own entry) |
| `subject.birth.place` | Birth place name | text / categorical | place name | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered) | Yes (own entry) |
| `subject.birth.lat` | Birth latitude | continuous (geographic) | -90 – 90 | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: geocoder from place | Yes (own entry) |
| `subject.birth.lon` | Birth longitude | continuous (geographic) | -180 – 180 | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: geocoder from place | Yes (own entry) |
| `subject.birth.tz` | Birth time zone | text / categorical | IANA zone or UTC±HH:MM | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: time-zone provider from place | Yes (own entry) |
| `subject.birth.geonameid` | GeoNames id of the place | identifier | GeoNames id | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: geocoder | Yes (own entry) |
| `subject.birth.utc` | Birth instant in UTC | date | UTC instant YYYY-MM-DDTHH:MMZ | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: date + time + tz | Yes (own entry) |
| `subject.birth.utc_offset` | UTC offset at birth | text / categorical | ±HH:MM | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived: date + time + tz | Yes (own entry) |
| `subject.birth.offset_source` | Where the offset came from | categorical | tzdb / tzdb_fold / manual | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived (bookkeeping) | Yes (own entry) |
| `subject.birth.time_check` | tz database reading of the local time | categorical | ok / ambiguous / nonexistent / manual | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | derived (bookkeeping) | Yes (own entry) |
| `subject.sex_at_birth` | Sex at birth | categorical | male / female / intersex / unknown | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered once) | Yes (own entry) |
| `subject.gender_identity` | Gender identity | categorical | man / woman / non-binary / unknown | — | About you (PUT /api/me/birth, PUT /api/me/demographics) | measured (entered once) | Yes (own entry) |

### jyotish.* — Jyotish engine (Chokhmah)

19 keys (`axes.json`). Station: Chokhmah.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `jyotish.lagna` | Lagna: sign rising at birth | categorical | Mesha / Vrishabha / Mithuna / Karka / Simha / Kanya / Tula / Vrischika / Dhanu / Makara / Kumbha / Meena | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Asc (lon // 30) | Yes, as names |
| `jyotish.moon_sign` | Moon sign | categorical | Mesha / Vrishabha / Mithuna / Karka / Simha / Kanya / Tula / Vrischika / Dhanu / Makara / Kumbha / Meena | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Moon (lon // 30) | Yes, as names |
| `jyotish.janma_nakshatra` | Birth nakshatra (Moon's lunar mansion) | categorical | 27 levels (Ashwini … Revati) | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Moon (lon // 13°20′) | Yes, as names |
| `jyotish.positions.Sun` | Sun: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Moon` | Moon: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Mars` | Mars: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Mercury` | Mercury: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Jupiter` | Jupiter: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Venus` | Venus: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.Saturn` | Saturn: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.RahuMean` | Rahu (mean node): sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.RahuTrue` | Rahu (true node): sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.positions.KetuMean` | Ketu (mean node + 180°): sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | derived from positions.RahuMean (+180°) | As names (sign, nakshatra) |
| `jyotish.positions.Asc` | Ascendant: sidereal longitude (sign, nakshatra, pada, retrograde) | circular (degrees) | 0 – 360 | position on the 360° circle (no high/low) | Jyotish engine (Swiss Ephemeris), birth date + time + place | measured (engine) | As names (sign, nakshatra) |
| `jyotish.mahadasha` | Running major period lord | categorical | Ketu / Venus / Sun / Moon / Mars / Rahu / Jupiter / Saturn / Mercury | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Moon + birth instant + as-of date (Vimshottari) | Yes, exact (lord and dates) |
| `jyotish.antardasha` | Running sub-period lord | categorical | Ketu / Venus / Sun / Moon / Mars / Rahu / Jupiter / Saturn / Mercury | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Moon + birth instant + as-of date (Vimshottari) | Yes, exact (lord and dates) |
| `jyotish.pratyantardasha` | Running sub-sub-period lord | categorical | Ketu / Venus / Sun / Moon / Mars / Rahu / Jupiter / Saturn / Mercury | categorical (no high/low) | Jyotish engine, from the birth data | derived from positions.Moon + birth instant + as-of date (Vimshottari) | Yes, exact (lord and dates) |
| `jyotish.sade_sati_phase` | Sade Sati phase now | categorical | rising (12th) / peak (1st) / setting (2nd) / none | categorical (no high/low) | Jyotish engine, from the birth data | derived from moon_sign + Saturn's sign on the as-of date | Yes, exact (phase and dates) |
| `jyotish.dhaiya` | Dhaiya (Saturn 4th / 8th from Moon) now | categorical | dhaiya (4th) / dhaiya (8th) / none | categorical (no high/low) | Jyotish engine, from the birth data | derived from moon_sign + Saturn's sign on the as-of date | Yes, exact (phase and dates) |

### babylonian.* — Babylonian engine (Chokhmah)

22 keys (`axes.json`). Station: Chokhmah.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `babylonian.input_level` | Which birth inputs were given | categorical | date / date_place / full | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | bookkeeping (from what was entered) | Yes, as names |
| `babylonian.sun_sign` | Babylonian Sun sign | categorical | HiredMan / Stars / Twins / Crab / Lion / Furrow / Scales / Scorpion / Pabilsag / GoatFish / GreatOne / Tails | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | derived from positions.Sun | Yes, as names |
| `babylonian.moon_sign` | Babylonian Moon sign | categorical | HiredMan / Stars / Twins / Crab / Lion / Furrow / Scales / Scorpion / Pabilsag / GoatFish / GreatOne / Tails | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | derived from positions.Moon | Yes, as names |
| `babylonian.moon_sign_uncertain` | Moon may change sign within the birth window | boolean | flag | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | derived from positions.Moon + input level | No |
| `babylonian.positions.Moon` | Moon: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Sun` | Sun: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Jupiter` | Jupiter: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Venus` | Venus: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Mercury` | Mercury: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Saturn` | Saturn: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.positions.Mars` | Mars: Babylonian sidereal longitude | circular (degrees) | 0 – 360 | position on the 360° circle | Babylonian engine, from birth date (+ place, + time) | measured (engine) | As names (sign) |
| `babylonian.month` | Babylonian month of the birth | categorical | Nisannu / Ayyaru / Simanu / Duzu / Abu / Ululu / Tashritu / Arahsamnu / Kislimu / Tebetu / Shabatu / Addaru | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine calendar) | Yes, as names |
| `babylonian.day` | Day of the Babylonian month | ordinal (cyclic) | 1 – 30 | day 1–30 (cyclic) | Babylonian engine, from birth date (+ place, + time) | measured (engine calendar) | Yes, as names |
| `babylonian.eclipse.kind` | Eclipse within a month of birth | categorical | lunar / solar / none | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine eclipse search) | Yes, as names |
| `babylonian.eclipse.land` | Land the eclipse month concerns | categorical | Akkad / Elam / Amurru / Subartu / none | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | derived from eclipse month (Enuma Anu Enlil scheme) | Yes, as names |
| `babylonian.eclipse.jupiter_present` | Jupiter visible at the eclipse | boolean | flag | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine) | Yes, as names |
| `babylonian.visibility.Jupiter` | Jupiter visible or not on the birth date | categorical | visible / invisible | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine: heliacal events) | Yes, as names |
| `babylonian.visibility.Venus` | Venus visible or not on the birth date | categorical | visible / invisible | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine: heliacal events) | Yes, as names |
| `babylonian.visibility.Mercury` | Mercury visible or not on the birth date | categorical | visible / invisible | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine: heliacal events) | Yes, as names |
| `babylonian.visibility.Saturn` | Saturn visible or not on the birth date | categorical | visible / invisible | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine: heliacal events) | Yes, as names |
| `babylonian.visibility.Mars` | Mars visible or not on the birth date | categorical | visible / invisible | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | measured (engine: heliacal events) | Yes, as names |
| `babylonian.omens` | Omens whose protasis the birth sky meets | list | omen ids (modules/babylonian/data/omens.json) | categorical (no high/low) | Babylonian engine, from birth date (+ place, + time) | derived from the reading (omens.json) | Yes, as names |

### pas.* — PAS (Binah)

16 keys (`axes.json`). Station: Binah.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pas.ei.primitive` | E–I (intellectual) primitive level | ordinal | E+ / E / I / I+ / X | pole and strength (e.g. E+ E I I+; X/Y/Z = tie) | Wechsler subtest deviation from NL, or PASQ 20 items/dimension | measured | No (words only) |
| `pas.ei.compensation` | E–I (intellectual) compensation level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQB 12 items/dimension | measured | No (words only) |
| `pas.ei.modification` | E–I (intellectual) modification level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQ-derived | measured | No (words only) |
| `pas.rf.primitive` | R–F (emotional) primitive level | ordinal | R+ / R / F / F+ / Y | pole and strength (e.g. E+ E I I+; X/Y/Z = tie) | Wechsler subtest deviation from NL, or PASQ 20 items/dimension | measured | No (words only) |
| `pas.rf.compensation` | R–F (emotional) compensation level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQB 12 items/dimension | measured | No (words only) |
| `pas.rf.modification` | R–F (emotional) modification level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQ-derived | measured | No (words only) |
| `pas.au.primitive` | A–U (social) primitive level | ordinal | A+ / A / U / U+ / Z | pole and strength (e.g. E+ E I I+; X/Y/Z = tie) | Wechsler subtest deviation from NL, or PASQ 20 items/dimension | measured | No (words only) |
| `pas.au.compensation` | A–U (social) compensation level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQB 12 items/dimension | measured | No (words only) |
| `pas.au.modification` | A–U (social) modification level | ordinal | u+ / u / o / c / c+ | u+ u (uncompensated) · o · c c+ (compensated) | Wechsler subtest deviation, or PASQ-derived | measured | No (words only) |
| `pas.digit_symbol` | Digit Symbol reading | ordinal | l+ / l / m / h / h+ | l+ l m h h+ (low → high) | Wechsler Digit Symbol deviation from NL | measured | No (words only) |
| `pas.normal_level` | Normal Level (NL29) | continuous | Wechsler weighted-score points, unrounded, one decimal | higher = higher Wechsler baseline | 10 Wechsler weighted subtest scores | measured (weighted sum of subtests) | No (words only) |
| `pas.formula` | PAS formula string, e.g. 15.1(EccF+ucAcc+) | text | '<NL>(<nine readings>)', e.g. 15.1(EccF+ucAcc+) | text | NL + the nine readings | derived from normal_level + nine readings | No (words only) |
| `pas.ei.compensation_state` | E–I (intellectual) compensation state | categorical | none / suppressed / repressed | none / suppressed / repressed | pasqbs 4 items/dimension (draft) | measured (uses the compensation level) | No (words only) |
| `pas.rf.compensation_state` | R–F (emotional) compensation state | categorical | none / suppressed / repressed | none / suppressed / repressed | pasqbs 4 items/dimension (draft) | measured (uses the compensation level) | No (words only) |
| `pas.au.compensation_state` | A–U (social) compensation state | categorical | none / suppressed / repressed | none / suppressed / repressed | pasqbs 4 items/dimension (draft) | measured (uses the compensation level) | No (words only) |
| `pas.contact_stability` | Contact stability | continuous | 0 – 1 | higher = more stable contact | pasqc 15 items (draft) | measured | No (words only) |

### consistency.* — consistency check (Da'at)

14 keys (`axes.json`). Station: Da'at.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `consistency.divergences` | Flagged divergences (with prompt, explanation) | list | divergence records | — | consistency check over item answers (90 active overlap groups) | derived (quality): flagged comparisons | No (scores); divergences come back as a follow-up prompt |
| `consistency.count` | Divergences flagged | continuous | 0 – open | higher = more divergence | consistency check over item answers (90 active overlap groups) | derived: len(divergences) | No (scores); divergences come back as a follow-up prompt |
| `consistency.unexplained` | Divergences without an explanation | continuous | 0 – open | higher = more divergence | consistency check over item answers (90 active overlap groups) | derived: divergences without explanation | No (scores); divergences come back as a follow-up prompt |
| `consistency.severity` | Weighted size of flagged divergences | continuous | 0 – 1 | higher = more divergence | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.asked_once` | Answers derived under ask-once | list | derived answers | — | consistency check over item answers (90 active overlap groups) | bookkeeping | No (scores); divergences come back as a follow-up prompt |
| `consistency.compared` | Overlap groups compared | continuous | 0 – open | — | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.total` | Consistency score, all exams | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.qcae` | Consistency score, qcae | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.raadsr` | Consistency score, raadsr | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.soir` | Consistency score, soir | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.pasq` | Consistency score, pasq | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.anima_animus` | Consistency score, anima_animus | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.jyotish` | Consistency score, jyotish | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |
| `consistency.score.aacs` | Consistency score, aacs | continuous | 0 – 1 | higher = more consistent | consistency check over item answers (90 active overlap groups) | derived (quality) | No (scores); divergences come back as a follow-up prompt |

### qcae.* — QCAE empathy (Chesed)

10 keys (`axes.json`). Station: Chesed.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `qcae.perspective_taking` | Perspective taking | continuous | 10 – 40 | higher = more | QCAE items 1–10 | measured | No (words only) |
| `qcae.online_simulation` | Online simulation | continuous | 9 – 36 | higher = more | QCAE items 11–19 (17 reversed) | measured | No (words only) |
| `qcae.cognitive` | Cognitive empathy | continuous | 19 – 76 | higher = more | QCAE items 1–19 | derived: perspective_taking + online_simulation | No (words only) |
| `qcae.emotion_contagion` | Emotion contagion | continuous | 4 – 16 | higher = more | QCAE items 20–23 | measured | No (words only) |
| `qcae.peripheral_responsivity` | Peripheral responsivity | continuous | 4 – 16 | higher = more | QCAE items 24–27 (24, 25, 27 reversed) | measured | No (words only) |
| `qcae.proximal_responsivity` | Proximal responsivity | continuous | 4 – 16 | higher = more | QCAE items 28–31 | measured | No (words only) |
| `qcae.affective` | Affective empathy | continuous | 12 – 48 | higher = more | QCAE items 20–31 | derived: three affective subscales | No (words only) |
| `qcae.total` | Total empathy | continuous | 31 – 124 | higher = more | QCAE 31 items | derived: cognitive + affective | No (words only) |
| `qcae.split` | Cognitive minus affective (each as share of its range) | continuous | -1 – 1 | + = cognitive leads, − = affective leads | QCAE 31 items | derived: cognitive, affective | No (words only) |
| `qcae.perspective_taking_stability` | Perspective-taking stability under arousal | continuous | 0 – 1 | higher = steadier | ptarousal 6 items (draft, borderline_pas exam) | measured; written to extra.proposed, not yet a profile value | No (words only) |

### raadsr.* — RAADS-R autistic traits (Gevurah)

5 keys (`axes.json`). Station: Gevurah.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `raadsr.social_relatedness` | Autistic traits: social relatedness | continuous | 0 – 117 | higher = more traits (cut point in raadsr/key.py CUT) | RAADS-R 39 items (0–3 each, 17 normative items reverse-keyed) | measured | No (words only) |
| `raadsr.circumscribed_interests` | Autistic traits: circumscribed interests | continuous | 0 – 42 | higher = more traits (cut point in raadsr/key.py CUT) | RAADS-R 14 items (0–3 each, 17 normative items reverse-keyed) | measured | No (words only) |
| `raadsr.language` | Autistic traits: language | continuous | 0 – 21 | higher = more traits (cut point in raadsr/key.py CUT) | RAADS-R 7 items (0–3 each, 17 normative items reverse-keyed) | measured | No (words only) |
| `raadsr.sensory_motor` | Autistic traits: sensory-motor | continuous | 0 – 60 | higher = more traits (cut point in raadsr/key.py CUT) | RAADS-R 20 items (0–3 each, 17 normative items reverse-keyed) | measured | No (words only) |
| `raadsr.total` | Autistic traits: total | continuous | 0 – 240 | higher = more traits (cut point in raadsr/key.py CUT) | RAADS-R 80 items (0–3 each, 17 normative items reverse-keyed) | derived: sum of the four subscales | No (words only) |

### borderline.* — Borderline composite with PAI-BOR (Tiferet)

109 keys (`axes.json`). Station: Tiferet.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `borderline.coordinate` | Borderline coordinate (composite) | continuous | observation.value_range, else 0-1 | higher = more borderline feature | weighted mean of components (rulings.json borderline_coordinate) | derived: dsm mean, PAI-BOR features, AMPD, ICD-11 severity, Bollas mean, feeds mean | No (words only) |
| `borderline.dsm.1` | DSM criterion 1: frantic efforts to avoid abandonment | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.1a, dcs.1b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.2` | DSM criterion 2: unstable, intense relationships | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.2a, dcs.2b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.3` | DSM criterion 3: identity disturbance | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.3a, dcs.3b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.4` | DSM criterion 4: impulsivity | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.4a, dcs.4b (0–4 frequency, past 2 years) | measured (blended with the SOI-R sex-area signal) | No (words only) |
| `borderline.dsm.5` | DSM criterion 5: self-harm / suicidal behaviour | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.5a, dcs.5b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.6` | DSM criterion 6: affective instability | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.6a, dcs.6b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.7` | DSM criterion 7: chronic emptiness | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.7a, dcs.7b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.8` | DSM criterion 8: intense anger | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.8a, dcs.8b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.9` | DSM criterion 9: stress-related paranoia or dissociation | continuous | observation.value_range, else 0-1 | higher = more borderline feature | dcs.9a, dcs.9b (0–4 frequency, past 2 years) | measured | No (words only) |
| `borderline.dsm.count` | DSM criteria at or above 0.5 | ordinal (count) | 0 – 9 | higher = more borderline feature | dsm.1–9 | derived: count of dsm.k ≥ 0.5 | No (words only) |
| `borderline.ampd.identity` | AMPD Section III: identity | continuous | observation.value_range, else 0-1 | higher = more borderline feature | LPFS-BF (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.ampd.self_direction` | AMPD Section III: self direction | continuous | observation.value_range, else 0-1 | higher = more borderline feature | LPFS-BF (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.ampd.empathy` | AMPD Section III: empathy | continuous | observation.value_range, else 0-1 | higher = more borderline feature | LPFS-BF (instrument not administered by the app (TODO.md §5)); without it, the QCAE signature feed | derived from qcae (feed) in the app; LPFS-BF would measure it (not administered) | No (words only) |
| `borderline.ampd.intimacy` | AMPD Section III: intimacy | continuous | observation.value_range, else 0-1 | higher = more borderline feature | LPFS-BF (instrument not administered by the app (TODO.md §5)); without it, the QCAE signature feed | derived from qcae (feed) in the app; LPFS-BF would measure it (not administered) | No (words only) |
| `borderline.ampd.negative_affectivity` | AMPD Section III: negative affectivity | continuous | observation.value_range, else 0-1 | higher = more borderline feature | PID-5-BF (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.ampd.antagonism` | AMPD Section III: antagonism | continuous | observation.value_range, else 0-1 | higher = more borderline feature | PID-5-BF (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.ampd.disinhibition` | AMPD Section III: disinhibition | continuous | observation.value_range, else 0-1 | higher = more borderline feature | PID-5-BF (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.icd11.severity` | ICD-11 PD severity | continuous | scale range of the severity instrument | higher = more borderline feature | PDS-ICD-11 (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.icd11.pattern.1` | ICD-11 borderline pattern descriptor 1 | continuous | 0 – 1 | higher = more borderline feature | dsm.1 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.2` | ICD-11 borderline pattern descriptor 2 | continuous | 0 – 1 | higher = more borderline feature | dsm.2 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.3` | ICD-11 borderline pattern descriptor 3 | continuous | 0 – 1 | higher = more borderline feature | dsm.3 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.4` | ICD-11 borderline pattern descriptor 4 | continuous | 0 – 1 | higher = more borderline feature | icd11bp.1–2 | measured | No (words only) |
| `borderline.icd11.pattern.5` | ICD-11 borderline pattern descriptor 5 | continuous | 0 – 1 | higher = more borderline feature | dsm.5 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.6` | ICD-11 borderline pattern descriptor 6 | continuous | 0 – 1 | higher = more borderline feature | dsm.6 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.7` | ICD-11 borderline pattern descriptor 7 | continuous | 0 – 1 | higher = more borderline feature | dsm.7 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.8` | ICD-11 borderline pattern descriptor 8 | continuous | 0 – 1 | higher = more borderline feature | dsm.8 | derived: copy of the DSM criterion's dcs score | No (words only) |
| `borderline.icd11.pattern.9` | ICD-11 borderline pattern descriptor 9 | continuous | 0 – 1 | higher = more borderline feature | dcs.9a, dcs.9b, icd11bp.3–4 | measured | No (words only) |
| `borderline.icd11.pattern.count` | ICD-11 borderline pattern: descriptors ≥ 0.5 | ordinal (count) | 0 – 9 | higher = more borderline feature | pattern.1–9 | derived from pattern.1–9 | No (words only) |
| `borderline.icd11.pattern.score` | ICD-11 borderline pattern: mean of nine descriptors | continuous | 0 – 1 | higher = more borderline feature | pattern.1–9 | derived from pattern.1–9 | No (words only) |
| `borderline.cptsd.ptsd` | ITQ: ptsd | continuous | 0 – 1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.cptsd.affect_dysregulation` | ITQ: affect dysregulation | continuous | 0 – 1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.cptsd.negative_self_concept` | ITQ: negative self concept | continuous | 0 – 1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.cptsd.disturbed_relationships` | ITQ: disturbed relationships | continuous | 0 – 1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.cptsd.impairment` | ITQ: impairment | continuous | 0 – 1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.bollas.turbulence_as_primary_object` | Bollas: turbulence as primary object | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.borderline_objects` | Bollas: borderline objects | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.widening_gyre` | Bollas: widening gyre | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.merger_through_affliction` | Bollas: merger through affliction | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.fullness_and_emptiness` | Bollas: fullness and emptiness | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.screen_objects_and_the_contractual_false_self` | Bollas: screen objects and the contractual false self | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.vertiginous_self` | Bollas: vertiginous self | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.catastrophe_affinity` | Bollas: catastrophe affinity | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.retreat_and_return` | Bollas: retreat and return | continuous | observation.value_range, else 0-1 | higher = more borderline feature | bollas 2 items (1–5 agreement) | measured | No (words only) |
| `borderline.bollas.total` | Bollas constructs, mean | continuous | 0 – 1 | higher = more borderline feature | bollas.* | derived: mean of the nine | No (words only) |
| `borderline.features.1` | Borderline feature 1 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 1 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.2` | Borderline feature 2 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 2 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.3` | Borderline feature 3 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 3 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.4` | Borderline feature 4 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 4 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.5` | Borderline feature 5 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 5 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.6` | Borderline feature 6 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 6 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.7` | Borderline feature 7 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 7 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.8` | Borderline feature 8 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 8 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.9` | Borderline feature 9 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 9 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.10` | Borderline feature 10 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 10 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.11` | Borderline feature 11 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 11 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.12` | Borderline feature 12 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 12 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.13` | Borderline feature 13 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 13 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.14` | Borderline feature 14 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 14 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.15` | Borderline feature 15 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 15 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.16` | Borderline feature 16 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 16 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.17` | Borderline feature 17 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 17 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.18` | Borderline feature 18 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 18 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.19` | Borderline feature 19 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 19 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.20` | Borderline feature 20 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 20 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.21` | Borderline feature 21 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 21 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.22` | Borderline feature 22 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 22 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.23` | Borderline feature 23 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 23 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.features.24` | Borderline feature 24 (Southward & Cheavens) | continuous | range open | higher = more borderline feature | PAI-BOR item 24 (0–3), or mapped draft items when PAI-BOR is absent | measured (one item) | No (words only) |
| `borderline.paibor.total` | PAI-BOR total | continuous | 0 – 72 | higher = more; raw sum | PAI-BOR 24 items | derived: sum of features (raw item scores) | No (words only) |
| `borderline.paibor.affective_instability` | PAI-BOR affective instability | continuous | 0 – 18 | higher = more; raw sum | PAI-BOR 6 items | derived: sum of features (raw item scores) | No (words only) |
| `borderline.paibor.identity_problems` | PAI-BOR identity problems | continuous | 0 – 18 | higher = more; raw sum | PAI-BOR 6 items | derived: sum of features (raw item scores) | No (words only) |
| `borderline.paibor.negative_relationships` | PAI-BOR negative relationships | continuous | 0 – 18 | higher = more; raw sum | PAI-BOR 6 items | derived: sum of features (raw item scores) | No (words only) |
| `borderline.paibor.self_harm` | PAI-BOR self harm | continuous | 0 – 18 | higher = more; raw sum | PAI-BOR 6 items | derived: sum of features (raw item scores) | No (words only) |
| `borderline.states.anxiety` | Related state: anxiety | continuous | observation.value_range, else 0-1 | higher = more borderline feature | GAD-7 (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.narcissistic` | Related state: narcissistic | continuous | observation.value_range, else 0-1 | higher = more borderline feature | B-PNI (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.ptsd` | Related state: ptsd | continuous | observation.value_range, else 0-1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.cptsd` | Related state: cptsd | continuous | observation.value_range, else 0-1 | higher = more borderline feature | ITQ (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.depressive` | Related state: depressive | continuous | observation.value_range, else 0-1 | higher = more borderline feature | PHQ-9 (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.dissociative` | Related state: dissociative | continuous | observation.value_range, else 0-1 | higher = more borderline feature | DES-B (instrument not administered by the app (TODO.md §5)) | measured (not administered) | No (words only) |
| `borderline.states.autistic_overlap` | Related state: autistic overlap | continuous | observation.value_range, else 0-1 | higher = more borderline feature | raadsr.social_relatedness, raadsr.sensory_motor (feeds) | derived from raadsr | No (words only) |
| `borderline.flags.self_harm_positive` | Self-harm item marked | boolean | flag | true / false | dcs.5a, dcs.5b at or above the positive threshold | measured (flag) | Raised in the analysis (TODO.md §2) |
| `borderline.sexual_avoidance` | Sexual avoidance (behaviour below desire) | continuous | observation.value_range, else 0-1 | higher = more borderline feature | soir.desire_behavior_gap feed | derived from soir | No (words only) |
| `borderline.feeds.pas.contact.state` | Feed pas.contact: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.pas.contact.value` | Feed pas.contact: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of pas.contact_stability / pas levels | No (words only) |
| `borderline.feeds.pas.compensation.state` | Feed pas.compensation: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.pas.compensation.value` | Feed pas.compensation: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of pas.*.compensation(+_state) | No (words only) |
| `borderline.feeds.pas.digit_symbol.state` | Feed pas.digit_symbol: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.pas.digit_symbol.value` | Feed pas.digit_symbol: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of pas.digit_symbol | No (words only) |
| `borderline.feeds.pas.regression.state` | Feed pas.regression: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.pas.regression.value` | Feed pas.regression: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of PAS regression (no key produces it) | No (words only) |
| `borderline.feeds.soir.behavior.state` | Feed soir.behavior: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.soir.behavior.value` | Feed soir.behavior: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of soir.behavior | No (words only) |
| `borderline.feeds.soir.desire_behavior_gap.state` | Feed soir.desire_behavior_gap: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.soir.desire_behavior_gap.value` | Feed soir.desire_behavior_gap: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of soir.desire_behavior_gap | No (words only) |
| `borderline.feeds.raadsr.social_relatedness.state` | Feed raadsr.social_relatedness: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.raadsr.social_relatedness.value` | Feed raadsr.social_relatedness: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of raadsr.social_relatedness | No (words only) |
| `borderline.feeds.raadsr.sensory_motor.state` | Feed raadsr.sensory_motor: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.raadsr.sensory_motor.value` | Feed raadsr.sensory_motor: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of raadsr.sensory_motor | No (words only) |
| `borderline.feeds.qcae.contagion_vs_perspective.state` | Feed qcae.contagion_vs_perspective: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.qcae.contagion_vs_perspective.value` | Feed qcae.contagion_vs_perspective: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of qcae.emotion_contagion, qcae.perspective_taking(_stability) | No (words only) |
| `borderline.feeds.anima_animus.projection.state` | Feed anima_animus.projection: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.anima_animus.projection.value` | Feed anima_animus.projection: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of anima_animus.polarity.gap | No (words only) |
| `borderline.feeds.anima_animus.stage.state` | Feed anima_animus.stage: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.anima_animus.stage.value` | Feed anima_animus.stage: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of anima_animus stage shares | No (words only) |
| `borderline.feeds.jyotish.dasha.state` | Feed jyotish.dasha: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.jyotish.dasha.value` | Feed jyotish.dasha: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of jyotish.mahadasha… | No (words only) |
| `borderline.feeds.jyotish.sade_sati.state` | Feed jyotish.sade_sati: on / fixed / off | categorical | on / fixed / off | configuration | borderline/feeds.py | bookkeeping (configuration per run) | No (words only) |
| `borderline.feeds.jyotish.sade_sati.value` | Feed jyotish.sade_sati: value passed | any | the source value, the fixed value, or null | as the source key | borderline/feeds.py | derived: copy of jyotish.sade_sati_phase | No (words only) |

### soir.* — SOI-R sociosexuality (Netzach)

5 keys (`axes.json`). Station: Netzach.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `soir.behavior` | Sociosexual behaviour | continuous | 1 – 9 | higher = less restricted | SOI-R items 1–3 | measured | No (words only) |
| `soir.attitude` | Sociosexual attitude | continuous | 1 – 9 | higher = less restricted | SOI-R items 4–6 (6 reversed) | measured | No (words only) |
| `soir.desire` | Sociosexual desire | continuous | 1 – 9 | higher = less restricted | SOI-R items 7–9 | measured | No (words only) |
| `soir.global` | Sociosexual orientation, global | continuous | 1 – 9 | higher = less restricted | SOI-R items 1–9 | derived: mean of the nine items (= mean of the three facets) | No (words only) |
| `soir.desire_behavior_gap` | Behaviour minus desire | continuous | -8 – 8 | + = behaviour above desire, − = below | SOI-R items 1–9 | derived: behavior − desire | No (words only) |

### journal.* — journal statistics (Hod)

19 keys (`axes.json`). Station: Hod.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `journal.entries_count` | Entries | continuous | 0 – open | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.words` | Own words | continuous | 0 – open | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.quoted_words` | Quoted words | continuous | words | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.mean_words` | Mean words per entry | continuous | words per entry | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | derived: words / entries_count | No |
| `journal.median_words` | Median words per entry | continuous | words per entry | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.max_words` | Longest entry (words) | continuous | words | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.first` | First entry (UTC) | date-time | ISO-8601 UTC | time | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.last` | Last entry (UTC) | date-time | ISO-8601 UTC | time | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.first_local` | First entry (local) | date-time | ISO-8601 local | time | intake stats --journal (modules/intake/cli.py journal_stats) | derived: first, in local time | No |
| `journal.last_local` | Last entry (local) | date-time | ISO-8601 local | time | intake stats --journal (modules/intake/cli.py journal_stats) | derived: last, in local time | No |
| `journal.span_days` | Days from first to last entry | continuous | days | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | derived: last − first | As a span in the write-up |
| `journal.active_days` | Days with an entry | continuous | days | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.max_gap_days` | Longest gap between entries (days) | continuous | days | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.titled` | Entries with a title | continuous | entries | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.time_inferred` | Entries whose time was inferred | continuous | entries | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.with_quotes` | Entries with quoted material | continuous | entries | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.by_year` | Entries per year | object | entries per year | — | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.sources` | Journal sources | list | source names | — | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |
| `journal.conversations` | Distinct journals / blogs | continuous | journals / blogs | higher = more writing | intake stats --journal (modules/intake/cli.py journal_stats) | measured (count from the entries) | No |

### intake.* — chat intake manifest (Hod)

10 keys (`axes.json`). Station: Hod.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `intake.messages` | Messages in the chat export | continuous | messages | higher = more | chat export manifest.json (uprofile ingest) | measured (from the manifest) | No |
| `intake.coverage` | Export coverage (complete / sample) | categorical | complete / sample | — | chat export manifest.json (uprofile ingest) | measured (from the manifest) | No |
| `intake.chunks_total` | Chunks exported | continuous | chunks | higher = more | chat export manifest.json (uprofile ingest) | measured (from the manifest) | No |
| `intake.actors` | Actors (speakers) | list | actor names | — | chat export manifest.json (uprofile ingest) | measured (from the manifest) | No |
| `intake.span_days` | Days covered | continuous | days | higher = more | chat export manifest.json (uprofile ingest) | derived: last_day − first_day + 1 | No |
| `intake.first_day` | First day | date | ISO date | time | chat export manifest.json (uprofile ingest) | measured (from the manifest) | As dates in the write-up |
| `intake.last_day` | Last day | date | ISO date | time | chat export manifest.json (uprofile ingest) | measured (from the manifest) | As dates in the write-up |
| `intake.reactions` | Reactions | continuous | 0 – open | higher = more | chat intake analysis | registered; no built code writes it as a value | No |
| `intake.subject` | Which actor is the subject | text | actor id | — | chat intake analysis | registered; no built code writes it as a value | No |
| `intake.subject_share` | Subject's share of the messages | continuous | 0 – 1 | higher = more | chat intake analysis | registered; no built code writes it as a value | No |

### anima_animus.* — Anima / Animus (Yesod)

40 keys (`axes.json`). Station: Yesod.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `anima_animus.input.sex_at_birth` | Sex at birth (copy of subject.sex_at_birth) | categorical | male / female / intersex / unknown | categorical (no high/low) | About you (subject.*) | derived: copy of subject.sex_at_birth | No (words only) |
| `anima_animus.input.sex_now` | Sex now | categorical | male / female / intersex / unknown | categorical (no high/low) | anima_animus routing item | measured | No (words only) |
| `anima_animus.input.gender_identity` | Gender identity (copy of subject.gender_identity) | categorical | man / woman / non-binary / unknown | categorical (no high/low) | About you (subject.*) | derived: copy of subject.gender_identity | No (words only) |
| `anima_animus.input.orientation` | Sexual orientation | categorical | heterosexual / homosexual / bisexual / asexual / other / unknown | categorical (no high/low) | anima_animus routing item | measured | No (words only) |
| `anima_animus.input.presentation` | Own presentation | ordinal | 1 – 7 | 1 very masculine … 7 very feminine | anima_animus routing item | measured | No (words only) |
| `anima_animus.input.partner_presentation` | Preferred partner presentation | ordinal | 1 – 7 | 1 very masculine … 7 very feminine (4 = no preference) | anima_animus routing item | measured | No (words only) |
| `anima_animus.figure.step.1` | Routing step 1's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 1 | No (words only) |
| `anima_animus.figure.step.2` | Routing step 2's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 2 | No (words only) |
| `anima_animus.figure.step.3` | Routing step 3's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 3 | No (words only) |
| `anima_animus.figure.step.4` | Routing step 4's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 4 | No (words only) |
| `anima_animus.figure.step.5` | Routing step 5's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 5 | No (words only) |
| `anima_animus.figure.step.6` | Routing step 6's figure | categorical | anima / animus | categorical (no high/low) | routing (anima_animus/routing.py) | derived from the inputs (and polarity) by routing rule 6 | No (words only) |
| `anima_animus.figure.operative` | Operative figure (anima / animus / both) | categorical | anima / animus / both | categorical (no high/low) | routing (anima_animus/routing.py) | derived: first routing step that answers | No (words only) |
| `anima_animus.figure.basis` | Which routing step decided | categorical | 1 – 7 | categorical (no high/low) | routing (anima_animus/routing.py) | derived | No (words only) |
| `anima_animus.figure.divergent` | Some step gave the other figure | boolean | flag | categorical (no high/low) | routing (anima_animus/routing.py) | derived from figure.step.* | No (words only) |
| `anima_animus.figure.divergent_steps` | Steps that gave the other figure | list | routing step numbers | categorical (no high/low) | routing (anima_animus/routing.py) | derived from figure.step.* | No (words only) |
| `anima_animus.anima.stage.1` | Anima stage 1: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.anima.stage.2` | Anima stage 2: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.anima.stage.3` | Anima stage 3: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.anima.stage.4` | Anima stage 4: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.anima.face` | Anima face (positive / negative) | categorical | positive / negative | categorical (no high/low) | stage bank face items | measured (sign of positive − negative) | No (words only) |
| `anima_animus.animus.stage.1` | Animus stage 1: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.animus.stage.2` | Animus stage 2: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.animus.stage.3` | Animus stage 3: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.animus.stage.4` | Animus stage 4: share of the stage spread | continuous | 0 – 1 | higher = more weight on this stage | Jungian stage bank, 4 items per stage (16 per figure) | measured (the four shares sum to 1) | No (words only) |
| `anima_animus.animus.face` | Animus face (positive / negative) | categorical | positive / negative | categorical (no high/low) | stage bank face items | measured (sign of positive − negative) | No (words only) |
| `anima_animus.polarity.self` | Masculine–feminine polarity, self-rated (TMF) | continuous | observation.polarity_range (draft 0-1, feminine high) | 0 masculine … 1 feminine | TMF tmf_1–6, 1–7 each | measured | No (words only) |
| `anima_animus.polarity.observer` | Polarity as rated by an observer | continuous | observation.polarity_range | 0 masculine … 1 feminine | observer form aa_pol_obs_1–6 | measured (another rater) | No (words only) |
| `anima_animus.polarity.gap` | Self minus observer polarity | continuous | ± polarity span | + = sees self as more feminine than the observer does | TMF self and observer | derived: self − observer | No (words only) |
| `anima_animus.type.IS` | Type mode IS (introverted sensation) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.ES` | Type mode ES (extraverted sensation) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.IN` | Type mode IN (introverted intuition) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.EN` | Type mode EN (extraverted intuition) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.IT` | Type mode IT (introverted thinking) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.ET` | Type mode ET (extraverted thinking) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.IF` | Type mode IF (introverted feeling) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.EF` | Type mode EF (extraverted feeling) | continuous | observation.type_range (draft 0-1) | higher = more used | type modes 3 items (1–5) | measured | No (words only) |
| `anima_animus.type.dominant` | Type mode ranked dominant | categorical | IS / ES / IN / EN / IT / ET / IF / EF | categorical (no high/low) | type modes 24 items | derived: rank of the eight mode scores | No (words only) |
| `anima_animus.type.auxiliary` | Type mode ranked auxiliary | categorical | IS / ES / IN / EN / IT / ET / IF / EF | categorical (no high/low) | type modes 24 items | derived: rank of the eight mode scores | No (words only) |
| `anima_animus.type.inferior` | Type mode ranked inferior | categorical | IS / ES / IN / EN / IT / ET / IF / EF | categorical (no high/low) | type modes 24 items | derived: rank of the eight mode scores | No (words only) |

### aacs.* — AACS (Yesod)

1 keys (`axes.json`). Station: Yesod.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `aacs.continuum` | Masculine–feminine placement (direct) | continuous | 0 – 1 | 0 extremely masculine … 1 extremely feminine | AACS 6 items, 0–10 each | measured | No (words only) |

### symbol.* — the letters

1 keys (`axes.json`). Station: letters.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `symbol.active` | Active symbols (bindings matched) | list | {id, via {dimension, condition, key}, status} | — | symbol binder over the profile | derived from the keys each binding reads | Yes (as symbols) |

### insights.* — Malkhut's own record

3 keys (`axes.json`). Station: Malkhut.

| Key | What it measures | Type | Range or values | Direction | Source | Measured / derived | Shown to subject |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `insights.active` | Insights that fired, by rank | list | insight records | — | insights engine (Malkhut's own record) | derived (output) | Yes (as insight text) |
| `insights.unlock` | Exams that would unlock rules | list | {exam, count} | — | insights engine (Malkhut's own record) | derived (output) | Yes (as insight text) |
| `insights.blocked` | Rules blocked until a value is defined | list | rule ids | — | insights engine (Malkhut's own record) | derived (output) | Yes (as insight text) |

## Demographic, time and quality fields

### Demographic and filter fields

These are what the explorer can filter or sort people by today.

| Field | Where it lives | Values |
| --- | --- | --- |
| `subject.birth.date` | profile (Keter) | date; gives the age at any take |
| `subject.birth.time`, `.utc`, `.tz` | profile (Keter) | clock time, UTC instant, zone |
| `subject.birth.place`, `.lat`, `.lon`, `.geonameid` | profile (Keter) | place name and point |
| `subject.sex_at_birth` | profile (Keter) | male / female / intersex / unknown |
| `subject.gender_identity` | profile (Keter) | man / woman / non-binary / unknown |
| `anima_animus.input.sex_now` | profile (Yesod) | male / female / intersex / unknown |
| `anima_animus.input.orientation` | profile (Yesod) | heterosexual / homosexual / bisexual / asexual / other / unknown |
| `anima_animus.input.presentation`, `.partner_presentation` | profile (Yesod) | 1–7 |
| RAADS-R cover fields: marital status, children, driver's licence, education, prior diagnoses, speech onset (also name, address, phone, date) | `raadsr` take, `extra.cover` only: not profile keys (`modules/exams/defs/raadsr.json`, 12 cover items) | text or choice |

Only the first five rows are registry keys at Keter. Age is not stored. It is computed from
`subject.birth.date` and the take's `observed_at` by one helper (`consistency/check.py` `age_on`).

### Time fields

| Field | Where | Meaning |
| --- | --- | --- |
| `observed_at` | every observation (take or key observation), profile store `observation` table | when the take was made; the date a point is plotted at |
| `history` | every module block in a snapshot; `v_history` view | earlier takes, oldest first |
| `as_of` | gather, snapshot | the date the whole view is computed for |
| `measure.jyotish.as_of` | gather | the date the engine computed the running periods for |
| `retake_count` | observation | earlier takes of the module |
| `answered_at`, `client_at` | runner `answer` table | when each answer was given (server and device time) |
| `created_at`, `finished_at` | runner `exam_session` table | session start and finish |
| `consistency.divergences[].detected_at`, `.explained_at`, `.interval_days` | consistency take | when a divergence was found and explained, and how far apart its answers were |
| `journal.first`, `.last`, `intake.first_day`, `.last_day` | profile (Hod) | the span of the writing |
| `jyotish.extra.mahadashas`, `antardashas_in_current_md`, `pratyantardashas_in_current_ad`, `saturn_transits` | gather (flattened engine block) | dated period lists |

### Quality fields

| Field | Where | Meaning |
| --- | --- | --- |
| `confidence`, `items_answered`, `items_total`, `rater`, `source` | every observation | the take's own quality |
| `clarity.<module>` (10) | gather (Da'at) | fidelity F = C·(0.30R + 0.30K + 0.40Q), 0–1 |
| `clarity.components.<module>.{coverage, retakes, consistency, confidence}` (40) | gather | the four ingredients |
| `clarity.gate.<module>` (10) | gather | coverage > 0 |
| `clarity.total`, `clarity.daat`, `clarity.emergence_stage` | gather | weighted totals (weights in `clarity.json` `tables.importance_weights`); emergence stage 0–5 |
| `consistency.*` (14) | profile (Da'at) | agreement between overlapping questions |
| `subject.birth.time_uncertainty_min`, `.time_check`, `.offset_source`; `measure.jyotish.birth_time_sources` | profile, gather | how firm the birth time is |
| `babylonian.input_level` | profile | which birth inputs the reading rests on |
| `borderline.feeds.*.state` (13) | profile | which feeds a Borderline take used |

### Values outside the registry

Some values are computed and stored only in a take's `extra`, so they are not profile keys. The
explorer could read them, but the gather passes only the SOI-R norm and the two engine blocks.

| Value | Where |
| --- | --- |
| SOI-R norm position: row (sex, age group, table) and z for behaviour, attitude, desire and global (4 values) | `soir` `extra.norm`; carried in the gather's `measure.soir.norm` |
| Borderline: 24 named components, 3 core deficits (emotion dysregulation, interpersonal problems, self-identity), the feed signals | `borderline` `extra` |
| Anima/Animus integration value and its components; raw stage means; face scores | `anima_animus` `extra` |
| QCAE perspective-taking stability and spread | `qcae` `extra.proposed` |
| RAADS-R per-item points, thresholds, cover fields | `raadsr` `extra` |
| AACS answers per item | `aacs` `extra.responses` |
| Jyotish frame (MC, RAMC, ecliptic tilt), ecliptic latitudes, period lists, Saturn transits | `jyotish` `extra`, flattened in the gather as `jyotish.extra.*` (15 in the sample) |
| Babylonian positions detail, calendar, eclipses, rise and set times, watches | `babylonian` `extra`, flattened as `babylonian.extra.*` (141 in the sample) |

## Summary

Counts by module, from the tables above (`axes.json`, 288 rows). "Not produced today" = the
instrument is not administered by the app, the value goes to `extra` only, or no code writes it.

| Module | Keys | Continuous | Circular (longitudes) | Ordinal | Categorical | Boolean | Date / time / text / list / other | Measured | Derived | Bookkeeping | Not produced today |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `subject` | 14 | 3 | 0 | 0 | 4 | 0 | 7 | 6 | 6 | 2 | 0 |
| `jyotish` | 19 | 0 | 11 | 0 | 8 | 0 | 0 | 10 | 9 | 0 | 0 |
| `babylonian` | 22 | 0 | 7 | 1 | 11 | 2 | 1 | 16 | 5 | 1 | 0 |
| `pas` | 16 | 2 | 0 | 10 | 3 | 0 | 1 | 15 | 1 | 0 | 0 |
| `consistency` | 14 | 12 | 0 | 0 | 0 | 0 | 2 | 0 | 13 | 1 | 0 |
| `qcae` | 10 | 10 | 0 | 0 | 0 | 0 | 0 | 6 | 4 | 0 | 1 |
| `raadsr` | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 4 | 1 | 0 | 0 |
| `borderline` | 109 | 80 | 0 | 2 | 13 | 1 | 13 | 62 | 34 | 13 | 17 |
| `soir` | 5 | 5 | 0 | 0 | 0 | 0 | 0 | 3 | 2 | 0 | 0 |
| `journal` | 19 | 13 | 0 | 0 | 0 | 0 | 6 | 15 | 4 | 0 | 0 |
| `intake` | 10 | 5 | 0 | 0 | 1 | 0 | 4 | 6 | 1 | 0 | 3 |
| `anima_animus` | 40 | 19 | 0 | 2 | 17 | 1 | 1 | 24 | 16 | 0 | 0 |
| `aacs` | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 |
| `symbol` | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 |
| `insights` | 3 | 0 | 0 | 0 | 0 | 0 | 3 | 0 | 3 | 0 | 0 |
| **Total** | **288** | **155** | **18** | **15** | **57** | **4** | **39** | **168** | **100** | **17** | **21** |

What the counts mean for a plot:

- **Plot axes (x, y, z).** 155 continuous keys, of which 104 are psychological keys produced today
  (77 measured, 27 derived). The 18 longitudes are circular. They belong on an angle (cylindrical
  or spherical coordinates), not on a straight axis, because 359° sits next to 0°.
- **Ordinal (15).** 10 PAS readings, the 2 presentation answers, 2 counts (DSM criteria, ICD-11
  descriptors) and the Babylonian day. They can be placed on an axis at their level index, with a
  little jitter so points at the same level do not hide each other, or shown as marker size.
- **Categorical (57).** 45 have at most 6 levels and can go on marker shape. Leaving out the 13
  Borderline feed states, which describe the run, 32 remain: for example `subject.gender_identity`,
  `anima_animus.figure.operative`, `jyotish.sade_sati_phase` and the PAS compensation states.
  11 have 7–12 levels (signs, months, period lords, type modes), which suits hue or a filter.
  1 has 27 levels (nakshatra), which suits a filter only.
- **Booleans (4).** Two Babylonian flags, `anima_animus.figure.divergent` and the self-harm flag.
  They suit an outline or a filter.
- **Independent versus derived.** 168 measured, 100 derived, 17 bookkeeping, 3 with no producer.
  Of the measured, the psychological core is 97 (95 free). The chart's 26 engine-measured keys
  (10 Jyotish, 16 Babylonian) all follow from the birth instant and place.

## Constructs

The keys grouped by what they test. Where two instruments read the same construct from different
surfaces, the table says so. The owner's words on AACS and TMF apply to every such case: "they
expose different surfaces".

| Construct | Keys | Instruments (items) | Same construct, another surface |
| --- | --- | --- | --- |
| Cognitive empathy | `qcae.perspective_taking`, `qcae.online_simulation`, `qcae.cognitive` | QCAE (19) | AMPD empathy and intimacy (Borderline) are filled from the QCAE signature feed; 17 QCAE–RAADS-R overlap groups; Da'at cross-check of QCAE cognitive against RAADS-R social relatedness |
| Affective empathy | `qcae.emotion_contagion`, `qcae.peripheral_responsivity`, `qcae.proximal_responsivity`, `qcae.affective` | QCAE (12) | the QCAE signature feed (emotion contagion against perspective taking) in the Borderline feeds mean |
| Balance of the two, and stability | `qcae.split`, `qcae.total`, (`qcae.perspective_taking_stability`, extra only) | QCAE, ptarousal (6) | — |
| Autistic traits, by subscale | `raadsr.social_relatedness`, `.circumscribed_interests`, `.language`, `.sensory_motor`, `.total` | RAADS-R (80) | 12 PASQ–RAADS-R overlap groups; `borderline.states.autistic_overlap` (derived from RAADS-R) |
| Sociosexuality: behaviour, attitude, desire | `soir.behavior`, `.attitude`, `.desire`, `.global`, `.desire_behavior_gap` | SOI-R (9) | Borderline: the SOI-R sex-area signal blends into `borderline.dsm.4` (impulsivity); `borderline.sexual_avoidance` |
| Masculine–feminine placement | `aacs.continuum`; `anima_animus.polarity.self`, `.observer`, `.gap`; `anima_animus.input.presentation`, `.partner_presentation` | AACS (6, direct, 0–10); TMF self (6) and observer (6), 1–7; presentation (1) | three surfaces of one line: AACS (direct, six facets of self), TMF (polarity), presentation (one answer). Overlap group `anima_presentation-aacs_self`; Da'at cross-check TMF against presentation |
| Anima / animus figure | `anima_animus.figure.*` (10) | routing (6 inputs + polarity) | — |
| Anima / animus development | `anima_animus.anima.stage.1–4`, `.animus.stage.1–4`, `.anima.face`, `.animus.face` | Jungian stage bank (32) | the `anima_animus.stage` and `.projection` Borderline feeds (recorded only) |
| Psychological type | `anima_animus.type.*` (8 modes + 3 ranks) | type modes (24) | — |
| Object relations (PAS): three dimensions × three levels | `pas.{ei,rf,au}.{primitive,compensation,modification}`, `pas.digit_symbol`, `pas.normal_level`, `pas.formula` | Wechsler (10 subtests), or PASQ (60 scored of 70) + PASQB (72) | the same nine readings by two routes: the Wechsler profile and the PASQ questionnaires |
| PAS supplements | `pas.{ei,rf,au}.compensation_state`, `pas.contact_stability` | pasqbs (12), pasqc (15) | Borderline feeds `pas.contact`, `pas.compensation`, `pas.digit_symbol` → `pas_stress` |
| Borderline features, DSM | `borderline.dsm.1–9`, `.dsm.count` | dcs (18) | — |
| Borderline features, PAI-BOR | `borderline.features.1–24`, `borderline.paibor.*` (5) | PAI-BOR (24) | the DSM, ICD-11 and Bollas readings of the same disorder; 3 PAI-BOR overlap groups and 1 PAI-BOR–PASQ group (the latter dropped) |
| Borderline features, ICD-11 pattern | `borderline.icd11.pattern.1–9`, `.count`, `.score`, (`.severity`, not administered) | icd11bp (4) + DSM copies | descriptors 1, 2, 3, 5, 6, 7 and 8 are the DSM criteria read again |
| Borderline, Bollas constructs | `borderline.bollas.*` (9 + total) | bollas (18) | — |
| Borderline, AMPD / CPTSD / related states | `borderline.ampd.*` (7), `.cptsd.*` (5), `.states.*` (7) | LPFS-BF, PID-5-BF, ITQ, GAD-7, PHQ-9, DES-B, B-PNI: not administered | — |
| Borderline, composite | `borderline.coordinate` | all of the above + 6 feed signals | — |
| Self-harm marker | `borderline.flags.self_harm_positive` | dcs.5a, dcs.5b | — |
| Chart placements, Jyotish | `jyotish.lagna`, `.moon_sign`, `.janma_nakshatra`, `.positions.*` (11) | engine, from birth date, time and place | the Babylonian reading reads the same sky in another zodiac (Lahiri against Britton); Da'at counts them together as 1 − (1 − F_j)(1 − F_b) |
| Chart placements, Babylonian | `babylonian.*` (22) | engine, from birth date (+ place, + time) | as above |
| Periods (change with the date, not the person) | `jyotish.mahadasha`, `.antardasha`, `.pratyantardasha`, `.sade_sati_phase`, `.dhaiya` | engine + as-of date | — |
| Writing activity | `journal.*` (19), `intake.*` (7 produced) | journal and chat exports | — |
| Demographics | `subject.*` (14) | About you | copies in `anima_animus.input.sex_at_birth`, `.gender_identity`; the RAADS-R cover gender and age are derived from them |
| Agreement and data quality | `consistency.*` (14), `clarity.*` | consistency check, Da'at | — |

## Representation (a brainstorm for an internal explorer)

Everything in this section is a proposal for the owner to decide on. The explorer is an
**internal tool** for the owner. It is not a screen the subject sees.

### The visual channels and what each can honestly carry

| Channel | Carries | Distinguishable values |
| --- | --- | --- |
| x, y, z position | continuous (or ordinal with jitter); a circular key as an angle | fine-grained, the most precise channels |
| Hue | either one categorical or one continuous gradient (sequential for 0–1, diverging for a signed gap such as `qcae.split` or `anima_animus.polarity.gap`) | about 8–10 categories, or one smooth scale |
| Marker size | continuous or ordinal | about 4–5 steps that can be told apart |
| Marker shape | categorical | about 5–6 shapes |
| Opacity | continuous, coarse | about 3 levels; suits a quality value such as `clarity.<module>` |
| Trails / lines over time | one person's takes, joined in date order | — |
| Small multiples | one categorical, split into panels | as many panels as fit |
| Parallel coordinates (a companion view) | any number of axes side by side, one line per person | for more than 6 axes at once |
| Scatter matrix | every pair of a chosen set of keys as 2-D panels | about 6–8 keys before the panels get too small |

**One 3-D view carries 7 dimensions at once**: x, y, z, hue, size, shape and opacity. Time is an
8th through animation or trails. The data has 97 measured psychological keys (104 continuous
psychological keys with the derived ones), plus the chart, demographics and quality fields. So
roughly nine tenths of the space is always off screen, and there are three ways to deal with that.

1. **Free assignment.** Any key on any channel, chosen from a list grouped by construct. The
   channel types should match the key types from the tables above: continuous to an axis,
   categorical with at most 6 levels to shape, and so on.
2. **Saved presets**, each answering a question the owner might ask:

| Preset | x | y | z | Hue | Size | Shape | Opacity | Question |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Empathy and autistic traits | `qcae.cognitive` | `qcae.affective` | `raadsr.social_relatedness` | `raadsr.total` (gradient) | `qcae.split` (absolute value) | `subject.gender_identity` | `clarity.raadsr` | Does low cognitive empathy go with social-relatedness traits, as OBJECTIVE §2.7 expects? |
| Masculine–feminine surfaces | `aacs.continuum` | `anima_animus.polarity.self` | `anima_animus.input.presentation` (scaled 0–1) | `anima_animus.polarity.gap` (diverging) | `clarity.anima_animus` | `subject.sex_at_birth` | `clarity.aacs` | Where do the direct AACS, the TMF polarity and the presentation answer disagree? |
| Sociosexuality against the norm | `soir.behavior` | `soir.attitude` | `soir.desire` | `soir.desire_behavior_gap` (diverging) | z of `soir.global` (`measure.soir.norm`) | `subject.gender_identity` | `clarity.soir` | How far is each person from their norm row, and is behaviour above or below desire? |
| Borderline features | `borderline.paibor.affective_instability` | `borderline.paibor.identity_problems` | `borderline.paibor.negative_relationships` | `borderline.paibor.self_harm` (gradient) | `borderline.coordinate` | `anima_animus.figure.operative` | `clarity.borderline` | Which PAI-BOR facets carry the coordinate, person by person? |
| Object relations | `pas.ei.primitive` (E+ … I+ as −2 … +2) | `pas.rf.primitive` | `pas.au.primitive` | `pas.digit_symbol` | `pas.contact_stability` | `pas.ei.compensation_state` | `clarity.pas` | How are the three primitive poles spread, and where does compensation sit? |
| Chart and character | angle = `jyotish.positions.Moon` longitude | radius = `borderline.coordinate` | height = `raadsr.total` | `jyotish.mahadasha` (9 lords) | `clarity.total` | `jyotish.sade_sati_phase` | `clarity.jyotish` | Do retakes during one period or Sade Sati phase move together? (cylindrical: the longitude is circular) |
| Data quality | `clarity.total` | `consistency.score.total` | `journal.words` (log) | `clarity.emergence_stage` | number of takes | `babylonian.input_level` | — | Who is measured well enough to read? |

3. **Computed projections.** PCA, or a similar method, can bring the whole psychological core
   down to 3 axes. PCA (principal component analysis) finds the directions along which people
   differ most.
   - It needs many people. With one person there is one point and no direction to find. With
     n people there are at most n − 1 directions, and with a few people those directions describe
     only how those few differ, so they shift when one more person joins.
   - Mixed types need an encoding first: ordinal readings as level indexes, categoricals as one
     column per level. So do missing values, since every person has not taken every instrument.
   - With one or a few people, the projection would mostly show the differences between their
     takes over time, not the shape of the population.

### What one point is

Two choices, both possible with the data as stored:

- **One point = one person at one take date.** For each date on which the person finished
  something, take the gather at that as-of date: each module's latest take on or before it
  (`descent gather --asof`; store `export --as-of`). Joined in date order, the points make that
  person's trail. This is the view for trends.
- **One point = one person now.** The gather at today's date. This is the view for the spread of
  many people.

Modules are taken on different days, so a point at a date mixes takes of different ages. The
explorer can show each key's own `observed_at` on click.

### Trends, filters, one or many, click to inspect: what the store already offers

The Universal Profile store CLI (`python3 -m uprofile`, `modules/profile/uprofile/cli.py`,
`query.py`) already offers:

- `query --current [--subject S] [--module M]`: the latest value of every axis (`v_current`)
- `query --history KEY [--subject S]`: every value an axis has had, with take number and date
  (`v_history`), which is a trend line
- `query --population KEY --min/--max/--equals`: subjects by their current value
- `query --pivot MODULE`: one row per observation, one column per axis (`pivot_<module>`)
- `query --answers --subject S --exam E` (`v_item_answer`)
- `series --subject S KEY`, `export --as-of`, `export-bundle --runner-db`, `subjects`

The server's `GET /api/me/export` carries the profile, the insights and every session's answers
for one account.

What is missing for the explorer:

- **A cross-module wide table** (one row per person per date, one column per key). The pivots are
  per module.
- **Age at take**, computed from `subject.birth.date` and `observed_at`. Today it would be computed
  at query time.
- **Demographic filters beyond the five `subject.*` keys and the Anima/Animus inputs.** The RAADS-R
  cover fields sit only in `extra.cover`.
- **Answers in the profile store.** The server does not ingest answers there, so `v_item_answer` is
  empty for app users. Answers live in the runner's `answer` table. They can be reached from a
  point because the pipeline names each take `<module>-<session id>` (`pipeline.py` `_finish`). A
  click can therefore go from a key's `observation_id` (carried on every gathered key) to the
  session and its answers. The gather's `provenance` gives the take's date, confidence, rater,
  source and item counts.
- **More than one real person.** The store's subjects today are test and synthetic profiles.

### The weekly print for the skybox

How a frozen 3-D point cloud could become the star map (proposals):

- **A stable projection.** Fit the projection once, on a reference set of people, and keep its
  loadings (the weights that turn a person's keys into the 3 projected coordinates) fixed. Each
  week, new people are projected onto the same basis. Alternatively, align each week's fit to the
  last one (a Procrustes rotation). Either way stars do not jump from week to week. Refitting from
  scratch every week would rotate the whole sky.
- **From 3-D to the dome.** Take each point's direction from the centre as its place on the
  sphere. The distance from the centre is then free for magnitude, or can be dropped.
- **Magnitude** = a quality value, for example `clarity.total`, so that well-measured people shine
  brighter. Alternatively, the number of takes.
- **Colour** = one categorical (for example `anima_animus.figure.operative`) or one gradient (for
  example `aacs.continuum` or `anima_animus.polarity.self`).
- **Density decides whether a star points to a person.** A star alone in its region of the sky can
  be traced back to the one person whose values put it there, by anyone who knows those values.
  Once each region holds several stars, no single star stands for one known person. As arithmetic:
  if the dome is read in cells (for example 12 sign-sized sectors × 3 brightness bands = 36
  cells), and each occupied cell is to hold at least k people, the cloud needs at least k × the
  number of occupied cells. With k = 5 and all 36 cells used, that is 180 people spread evenly.
  Real data is uneven, so more are needed. The owner's own words already set the timing: "once we
  get enough users".
- **Joining the existing skybox** (`modules/visualizer/maps/skybox.json`). Today the background
  stars are procedural: `sky.stars.count` = round(600 + 5400 × clarity) and `sky.stars.seed` =
  hash(birth_utc) (`skybox.json:1401-1402`), drawn by the renderer from that seed
  (`renderer/renderer.js:1146`, `:1163`).
  - A weekly print would be a new input: a dated file of directions, magnitudes and colours. It
    would need a new skybox parameter (for example `sky.population`, with the week's id) that the
    renderer draws in place of the procedural field, or over it.
  - The yogatara catalogue is already placed at sidereal longitudes and turns with each person's
    chart frame (`sky.yogatara`). A population catalogue placed on the same ecliptic sphere would
    turn the same way.
  - The wishes of the fifth statement (comets in other players' skies) would share this sky.

## How the columns were filled

- **Type** is the registry type, with these refinements: vectors are "circular" (their content is
  a longitude 0–360); `babylonian.day` is ordinal (cyclic); `anima_animus.input.presentation` and
  `.partner_presentation` are ordinal (a 1–7 answer); counts of criteria are ordinal;
  `subject.birth.*` dates, times, places and ids are typed as such.
- **Measured** means computed from the instrument's own items, or by an engine from the birth data.
  **Derived** means computed from other profile keys, which are named. **Bookkeeping** means it
  describes the run (feed states, which inputs were given, ask-once records).
- **Not administered** marks keys whose instrument the runner does not give (`TODO.md` §5).
- **Shown to subject** follows `TODO.md` §2 (scores never on screen; dates, periods and dashas
  exact) and the write-up templates (`modules/writeup/templates/`), which name the writing span and
  dates.
