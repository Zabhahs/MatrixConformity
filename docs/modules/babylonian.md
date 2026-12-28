# Babylonian: the nativity sky of the cuneiform horoscopes

**Tradition of record:**

- **The cuneiform nativity horoscopes, 410–69 BCE.** A. Sachs, "Babylonian Horoscopes", *JCS* 6
  (1952) 49–75; F. Rochberg, *Babylonian Horoscopes* (TAPS 88/1, 1998), Texts 1–32. They give the
  Moon, Sun, Jupiter, Venus, Mercury, Saturn and Mars by sign on the birth date, with first and last
  visibility, the Lunar Three, the nearest solstice or equinox, nearby eclipses, and the Moon's
  distance in cubits from a Normal Star (Rochberg 1998, ch. 3, pp. 28–50). They have no ascendant and
  no houses (Rochberg 1998, pp. 2, 50).
- **The nativity omens.** TCL 6 14 (AO 6483, Uruk; Sachs 1952, Appendix II, pp. 65–75): "If a child
  is born when planet X has come forth", and the zodiacal "place" lines of obv. 22–25. LBAT 1593
  (BM 35402; E. Reiner 2000): "born in the region of sign X". MLC 2190 (Rochberg Text 10,
  "Aristokrates", Uruk, S.E. 77) attaches a prediction to each body's place.
- **The Chaldean eclipse practice behind the warning to Alexander, 323 BCE**: Diodorus 17.112,
  Arrian 7.16–18 and 7.24, Plutarch *Alexander* 73–75; *Enūma Anu Enlil* 15–22 (lunar eclipses);
  the substitute-king rite. It supplies the eclipse reading: which land an eclipse concerns by its
  month, and whether Jupiter was present in it.

The research behind this page, with every quotation tagged verified or extract-only:
`docs/research/babylonian-sky/{horoscopes,alexander,armillary,integration}.md`.

**Engine:** `modules/babylonian/`. Positions, rise and set times, eclipses, heliacal events and the star
positions come from the Swiss Ephemeris sources and `.se1` files kept in `modules/astrofait`, compiled
into a second driver, `drv_bab` (the Jyotish driver is unchanged).

## Inputs

| Level | Given | Reading moment | Window the birth can fall in | Calendar day boundary |
|---|---|---|---|---|
| `date` | the birth date | 12:00 UT (local noon when `--tz` is given) | the civil date anywhere on Earth: 00:00 at UTC+14 to 24:00 at UTC−12 (with `--tz`: the civil day in that zone) | Babylon (`computed_at: Babylon`) |
| `date_place` | date, latitude, longitude (and `--tz`; without it, local mean time of the longitude) | local noon | the civil day at the place, local midnight to midnight | sunset at the birthplace (`birthplace`) |
| `full` | date, local clock time, zone, latitude, longitude | the birth instant | the instant | sunset at the birthplace (`birthplace`) |

A time with a zone but no place gives the `date` level with the exact instant as reading moment and
window. The window is the civil day, the subject's own sense of "born on date X"; the Babylonian day
number is computed separately from sunset.

## Method

### Zodiac and positions

- Babylonian sidereal zodiac, Swiss Ephemeris mode 38 **BABYL_BRITTON** (Britton 2010; Swiss
  Ephemeris manual §2.8.2: ayanamsha −3.2° ± 0.09° at 1 Jan 0, Spica at 29 vi 14′58″). Output label
  "Babylonian sidereal (Britton 2010)". Signs of 30° from its 0°, keys and spellings in
  `data/signs.json` (Rochberg 1998, p. 29; MUL.APIN names).
- The seven bodies, in the horoscopes' order Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars, at the
  reading moment, with the Swiss Ephemeris files (the engine stops if the driver fell back to the
  Moshier ephemeris).
- Each body's longitude is also computed at both ends of the window. `lon_range` is `[lo, hi]` in the
  direction of motion (`hi` may be below `lo` when the range crosses 0°); `signs` lists every sign
  from `lo` through `hi`; `sign_uncertain` is true when that is more than one. The Moon changes sign
  within the date-only window (50 hours, no zone) on about 92% of dates, and within one civil day
  (with a zone or a place) on about 44% (horoscopes.md §6; `docs/audit/babylonian-council/measurement.md`
  §2.2).
- Checked against Astrolog 7.80 run headless with `-s 0.124546` (Britton's offset from Astrolog's
  default sidereal zodiac): all seven bodies of the Seattle chart agree to the arcminute.

### Calendar

- **Day** begins at sunset. A day is labelled by the civil date on which it ends; a birth after local
  sunset belongs to the next day (Rochberg 1998, pp. 33–39; horoscopes.md §8.2).
- **Month** begins on the evening the new crescent is first seen at Babylon (32.54° N, 44.42° E).
  The crescent is taken as seen when Yallop's q at the best time (sunset + 4/9 of the moonset lag)
  exceeds −0.014, his class B, "visible under perfect conditions" (B. D. Yallop, NAO Technical
  Note 69, 1997); the morning last crescent the same way before sunrise. A month has 29 or 30 days
  (Brack-Bernsen, "Predictions of Lunar Phenomena in Babylonian Astronomy": a month is "hollow" or
  "full"); an evening that would give a shorter or longer month is moved to the nearest that does not.
  Months are always counted at Babylon; with a place, only the day boundary moves to the birthplace.
- **Day range.** `calendar.day` and `calendar.month` are the values at the reading moment. Without a
  time the birth can fall on more than one Babylonian day, so the window's range is given beside them,
  as for the signs: `calendar.dates` lists every Babylonian day the window covers, in order (month,
  month index, intercalary flag, day, S.E. year), from the Sun's sets at the place (else at Babylon);
  `day_range` is the first and last day number, `day_uncertain` is true when there is more than one
  day, and `month_uncertain` when a month boundary falls inside the window. The 50-hour date-only window
  covers three days on every date, the civil day at a place two (Babylonian council,
  `docs/audit/babylonian-council/resolution.md` §2.3).
- **Year**: the Seleucid Era in Babylonian reckoning, S.E. 1 beginning Nisannu 1 = 3 April 311 BCE
  (Wikipedia, Seleucid era; Parker & Dubberstein 1971). From Nisannu, S.E. = CE year + 311.
- **Intercalation**: the Late Babylonian 19-year cycle. From about 380 BCE "the month Addaru 2 was
  intercalated, except in the year that was number 17 in the cycle, when the month Ulūlu 2 was
  inserted instead" (Wikipedia, Babylonian calendar, citing Britton 2007). In S.E. numbering, read
  off Parker & Dubberstein's tables as given in R. H. van Gent's converter
  (webspace.science.uu.nl/~gent0113/babylon/babycal_converter.htm): a year whose S.E. number leaves
  remainder 1, 4, 7, 9, 12 or 15 on division by 19 has Addaru II, remainder 18 has Ululu II. The
  months are counted in lunations from Nisannu 1, S.E. 1, through this cycle, without a break.
  - Checks: the rule gives the S.E. year and month of 6010 of the 6023 months tabulated from S.E. −100
    to 386 (411 BCE – 76 CE); the 13 others are S.E. −73/−72 (384–383 BCE), the last irregular
    intercalation. The crescent criterion, run with the Moshier ephemeris for S.E. −21 to 6, 69 to 96
    and 225 to 253, gives Parker & Dubberstein's first day for 178 of 189 months, the rest one day off.
  - **For modern dates the calendar is a reconstruction**: the cycle has no attested use after the
    first century CE. 235 mean lunations exceed 19 tropical years by about 0.09 day, so over the
    2,300 years since S.E. 1 the cycle has moved the year about ten days later against the seasons:
    computed for 1990–1994, Nisannu 1 falls 16 to 38 days after the vernal equinox.
  - Intercalary months carry the index and land of Ululu (6) and Addaru (12); `calendar.intercalary`
    marks them and `babylonian.month` holds the base key.
- **Lunar Three** of the birth month, at Babylon (Rochberg 1998, p. 39): the length of the previous
  month (29 or 30), the day of na (the first morning, around full moon, on which the Moon sets after
  sunrise) and the day of KUR (the last morning the waning crescent is seen before sunrise)
  (definitions: Brack-Bernsen; V. Reijs, "Lunar Three, Four and Six").
- **Nearest solstice or equinox** (the true event, from `swe_solcross_ut`), with its Babylonian
  date at Babylon. The horoscopes used the schematic Uruk Scheme dates (Rochberg 1998, p. 43).

### Eclipses

- All lunar and solar eclipses within **six lunations either side** of the reading. The horoscopes
  cite eclipses "within five months" of the birth, lunar and solar often half a month apart
  (Rochberg 1998, pp. 40–45); six lunations always include the eclipse seasons on both sides.
- Each has its type, magnitude (umbral for lunar, the fraction of the Sun's diameter covered for
  solar), its Babylonian month and day at Babylon, and the **land** of its month (EAE month scheme,
  alexander.md §4: I/V/IX Akkad, II/VI/X Elam, III/VII/XI Amurru, IV/VIII/XII Subartu; attested
  in SAA 8 / SAA 10 on ORACC for months II, III, IV, V, VI, X and XI, the other five from search
  extracts).
- `visible_babylon`: the eclipsed body above Babylon's horizon during the eclipse. The horoscopes also
  record eclipses that "passed by" or were "watched for, not observed".
- `visible_at_place`: with a place, whether the eclipse can be seen there (`swe_lun_eclipse_when_loc`,
  `swe_sol_eclipse_when_loc`); `null` for a date only.
- **`jupiter_present`**: the omen Akkullanu quotes from "the Series", SAA 10 90 r 10'–11', "If
  during the eclipse, Jupiter stands there: well-being for the king, a famous noble will die in his
  stead" (Parpola's translation on ORACC; also SAA 8 300 r 12, SAA 8 535 r 5–6, SAA 8 316 r 3–4;
  alexander.md §4). It replaces a secondhand quotation given as EAE 20; ORACC gives no tablet
  number. Taken as: Jupiter above the horizon at Babylon at some moment of the eclipse
  (umbral phase, or penumbral for a penumbral eclipse; sampled 49 times) while the eclipsed body is
  above it too. An eclipse not visible at Babylon has no Jupiter present. Solar eclipses are tested
  the same way with the Sun.
- **The birth-month eclipse** (`babylonian.eclipse.*`): the eclipse in the birth's Babylonian month,
  lunar first if both; `none` when the month has none.

### Visibility

- First and last visibility of each planet come from the Swiss Ephemeris heliacal module
  (`swe_heliacal_ut`; `modules/astrofait/swehel.cpp`, Swiss Ephemeris 2.10.03; decision D2): Victor
  Reijs's visibility-limit model after Schaefer, translated to C by Dieter Koch. On each morning and
  evening it compares the planet's magnitude, dimmed by extinction along its line of sight, with the
  faintest magnitude the eye can see against the twilight and moonlit sky; the event is the first or
  last morning or evening on which the planet clears that limit.
- Place: the birthplace, Babylon for a date only. `swe_heliacal_ut` works between 60° S and 60° N
  (Swiss Ephemeris manual §7.17), so a birthplace beyond that is read at Babylon as well.
  `visibility_computed_at` says which: `birthplace` or `Babylon`.
- Conditions: the upstream defaults. Eye height 0 m (the input has no elevation; the other commands
  use 0 m too), pressure 1013.25 hPa, 15 °C, relative humidity 40 %, the extinction coefficient
  computed from these; an observer of 36 years with Snellen ratio 1 (upstream: "experienced sky
  observer in ancient times"), naked eye; the Moon's light counts.
- Events: Mercury and Venus have a morning apparition (`morning_first` to `morning_last`) and an
  evening one (`evening_first` to `evening_last`); Jupiter, Saturn and Mars one apparition,
  `morning_first` to `evening_last` (swehel has no evening first or morning last for them). The
  driver lists the events within 40 days either side of the reading's date, each at the moment the
  planet's visibility begins on that morning or evening (`dret[0]`), and searches each event type
  one event past that span, so the state at the reading is known.
- `status` is `visible` when the planet is visible at some moment of the night before or the night
  after the reading's date (local noon to local noon), that is, inside one of its apparitions, from a
  first visibility to the matching last one. Venus near inferior conjunction can be in both: her
  morning first can come before her evening last. An apparition the model never shows (often
  Mercury's at higher latitudes) has no events, and the planet stays invisible through it. `event`
  is the event nearest the reading within 15 days, else `null`.
- The Moon's first and last crescent stay on Yallop's criterion (Calendar, above), with which the
  calendar is checked against Parker & Dubberstein. swehel's lunar mode (`swe_heliacal_ut`, evening
  first) gives the same evening at Babylon for 59 of 62 lunations of 2000–2004; its evening is a
  day earlier once and a day later twice.
- Until D2 was carried out the engine used an arcus-visionis rule (the Sun's depression when the
  planet is on the horizon: Venus 5.2°–6.0°, Jupiter 10°, Mercury 10°, Saturn 11°, Mars 11.5°).
  The model is stricter for Mercury (dates UTC): on 1990-01-01 at Seattle (47.6° N) it shows no Mercury
  apparition from November 1989 to February 1990 where the old rule had an evening one until
  1 January, and at Babylon on 2001-03-21 it ends Mercury's morning apparition on 14 March, not 27
  March. Venus's evening last of January 1990 at Seattle falls on the 14th (old rule: the 17th),
  and Saturn's at Babylon in December 1989 on the 17th (old rule: the 21st).

### Normal Stars and the Moon

- The 32 Normal Stars of Sachs–Hunger, *Diaries* I 17–19, with names and glosses from the All Skies
  Encyclopaedia table (horoscopes.md §5.1, `data/normal_stars.json`). 31 come from `sefstars.txt`;
  θ Cancri (no. 14) is the record in `data/stars_bab.txt` (Gaia DR3 position, proper motion and
  parallax as given by Wikipedia, Theta Cancri). `build.sh` appends it to a copy of `sefstars.txt`
  beside the driver, which searches its own directory before the ephemeris directory.
- `moon_star` (full only): the Normal Star nearest the Moon in longitude; the distance in cubits,
  **1 cubit = 2°** (Rochberg 1998, glossary, "KÙŠ (*ammatu*) 'cubit: 2°'"), along the larger of the
  two offsets: `in front of` (west: the Moon at lower longitude) or `behind` (east), `above` (north) or
  `below`.
- `watch` (full only): `day` or `night` from the local sunrise and sunset, and the first, middle or
  last third of the daylight or of the night.

### Frame

`frame`: `full` → `ramc_deg` at the birth, `lat`, `conventional: false`; `date_place` → the RAMC at
local noon, `conventional: true`; `date` → `ramc_deg: null`, `lat: null`, `conventional: true`.
No ascendant is computed.

### Omens

`data/omens.json` holds only the apodoses quoted and checked in horoscopes.md rev. 2, verbatim, with
"…", "(?)" and "[…]" as in the source, each with tablet, line, translator and page. `reading.py`
selects:

| Omens | Applied when |
|---|---|
| TCL 6 14 obv. 27, the Moon "has come forth" | day 1 of the month (the evening of the first crescent) over the whole window (`calendar.dates`) |
| TCL 6 14 obv. 28, the Sun | a daytime birth (full only) |
| TCL 6 14 obv. 29–33, planet X "has come forth" | X had a first visibility (morning or evening) in the 15 days up to the reading and is visible |
| TCL 6 14 rev. 7–9, Jupiter come forth and Venus / Mercury / Saturn set | Jupiter as above and the other planet invisible |
| MLC 2190, "the place of" Jupiter, Venus, Mercury | every chart (the Uruk practice; no Saturn or Mars line is attested) |
| MLC 2190 obv. 5–6, the Moon "sets its face from the middle toward positive latitude" | the Moon's latitude zero or north and increasing, at the reading and at both ends of the window |
| TCL 6 14 obv. 22–25 "the place of" sign; LBAT 1593 "born in the region of" sign (`status: proposed`) | the Moon's sign, when certain |

"Has come forth" as first visibility, and which body's sign the sign lines mean, are interpretations
(horoscopes.md §9); the sign lines are marked `proposed` with that note in their records.
The day-1, Moon-latitude and sign conditions are read over the whole window the birth can fall in, so a
line that holds for only part of it is not selected (Babylonian council, resolution.md §2.3).
LBAT 1593's Aries, Taurus and Virgo lines are lost and have no entries.

### Calanus

Calanus's words to Alexander, that he would meet him at Babylon (Arrian 7.18.6; Plutarch 69; Cicero,
*De divinatione* 1.47), are a recorded prophecy. They are kept here and in alexander.md §5 as part of
the story; nothing is computed from them (decision D5).

## Output

`python -m babylonian chart … --out f.json` writes the engine JSON (implementation_plan.md §4.2):
`tradition`, `name`, `input_level`, `birth`, `zodiac`, `reading_utc`, `window`, `positions` (with
`lat`, `speed`, `signs`, `lon_range`), `moon`, `calendar` (with `dates`, `day_range`,
`day_uncertain`, `month_uncertain`), `lunar_three`, `solstice_equinox`,
`eclipses` (also `day`, `intercalary`, `visible_babylon`), `visibility`, `visibility_computed_at`
(`birthplace` or `Babylon`), `normal_stars`, `moon_star`,
`watch`, `rise_set` (Sun and Moon on the civil day at the place, or `null`), `frame`, `omens`,
`observation` and `profile`.

`observation`: `confidence` 0.40 (date), 0.45 (date and place), 0.55 (full; implementation_plan.md
D3, ruled by the Babylonian council, `docs/audit/babylonian-council/resolution.md` §2.4);
`items_answered` 1–3 of `items_total` 3 (date, place, time); `input_level`; `source: engine`;
`instrument: babylonian`.

## Beside Jyotish

The reading complements Jyotish: neither replaces the other (implementation_plan.md D7, the
owner's ruling). The server runs the Babylonian engine on every birth submission, at whatever level
is given (date, date and place, or full data: `input_level` `full`, confidence 0.55), and runs
Jyotish as well when the time and the place are known. Both namespaces are gathered
(`modules/descent/gather.py`) and both reach the outputs:

- **Insights and write-up.** The `BAB-*` rules fire beside the `JY-*` rules; ranking by key fidelity
  puts the Jyotish cards first on a full profile. `NEXT-BABYLONIAN-TO-JYOTISH` and the write-up's
  closing paragraph appear only while there is no Jyotish reading, and say that Jyotish will stand
  beside this reading. The write-up's Babylonian section follows the timing section.
- **Da'at.** Both readings have their own fidelity and gate. Together they carry the birth-chart weight of
  `clarity.total` times `1 − (1 − F_jyotish)(1 − F_babylonian)` (`maps/clarity.json`,
  `tables.shared_weight`), so a profile with both readings is clearer than with either alone.
  In the figure the reading stands in for Jyotish (Chokhmah's part) and for the journal (Hod's part);
  each part takes the higher fidelity (`tables.body.row_stand_in`).
- **Where only one can be shown** (the skybox, the familiar), the reading with the higher fidelity
  leads, Jyotish on a tie: with full data that is Jyotish. The scene records the choice as
  `sky.tradition` and `familiar.tradition`. The armillary page shows both spheres of one birth
  (`?src=` with both files, `t` to switch; docs/visualizer/astrofait-render.md 5.1).

A later submission with less data (a date only after a full one) adds a Babylonian take at that level;
it becomes the latest Babylonian observation, the earlier ones stay as history, and the Jyotish
reading is unchanged.

## The sky of one day

`sky_of_day` in `modules/babylonian/daily.py` runs the engine for a civil date, for the daily card
(`docs/modules/server.md` §13). With a place it reads the sky one hour after local sunset. With no place it
is the date level, computed at Babylon. The omens and everything about a birth are left out. Given the
person's Babylonian values, it adds what recurs beside the birth: the Moon in its birth sign, planets in
their birth signs, the birth day of the Babylonian month.

## Driver

`drv_bab EPHEPATH COMMAND ARGS… [moshier]`, JSON out (`drv_bab.cpp`):

| Command | Output |
|---|---|
| `pos JDUT SIDMODE [LAT LON]` | the 7 bodies (lon, lat, speed, lat_speed), obliquity, ayanamsa, Moon phase; RAMC with a place |
| `window JD0 JD1 SIDMODE` | the 7 longitudes at both ends |
| `stars JDUT SIDMODE` | the 32 Normal Stars |
| `rise JD0 JD1 LAT LON` | Sun and Moon rise and set |
| `months JD0 JD1 LAT LON` | lunations: conjunction, full moon, first crescent evening, na morning, last crescent morning |
| `seas JD0 JD1 LAT LON` | solstices and equinoxes, with the sunset of that day at LAT LON |
| `ecl JD0 JD1 [LAT LON]` | eclipses with Babylon visibility, Jupiter's presence and visibility at LAT LON |
| `hel JD LAT LON` | the planets' first and last visibility (`swe_heliacal_ut`) within 40 days of the day of JD, and whether each is visible in the night before and the night after that day |

A trailing `moshier` uses the Moshier ephemeris (ancient dates; the historical tests).

## Running it

```
cd modules/babylonian && ./build.sh            # uses modules/astrofait
cd .. && python -m babylonian chart --date 1990-01-01 --time 12:00 --tz America/Los_Angeles \
    --lat 47.6 --lon -122.3 --name A --out a.json
python -m unittest discover -s babylonian/tests -t . -v
```

Without a build, `--drv babylonian/stub/drv_stub.py` replays driver output recorded from a real build
for Seattle 1990-01-01, Sydney 1985-07-13 and Mumbai 2001-03-21 at all three levels, and for the
historical checks (AB 251, −409 Apr 29; MLC 2190, −234 Jun 3, Moshier). The tests check the
positions against Astrolog, the date-only Moon range, the day range, the omens read over the window, the eclipses of 1989-08-17 and 1990-02-09
(Abu → Akkad, Šabāṭu → Amurru), the calendar, the visibility (and, with a build, the reading at
Babylon for a place beyond 60°), the profile against `profile.schema.json`, and, with
a build, every recorded call against it.

## Profile dimensions

The engine writes these under the `profile` key of its JSON output; station Hod (tree-council-4, TC4-3); route Qof, Tav.

| Dimension | JSON source |
|---|---|
| `babylonian.input_level` | `input_level`: `date`, `date_place`, `full` |
| `babylonian.sun_sign` | the Sun's sign key |
| `babylonian.moon_sign` | the Moon's sign key at the reading moment |
| `babylonian.moon_sign_uncertain` | the Moon's `sign_uncertain` |
| `babylonian.positions.*` | each body's {lon, sign, akkadian, deg, retro, sign_uncertain} (Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars) |
| `babylonian.month` | `calendar.month` (the 12 month keys) |
| `babylonian.day` | `calendar.day`, 1–30 |
| `babylonian.eclipse.kind` | the birth-month eclipse: `lunar`, `solar` or `none` |
| `babylonian.eclipse.land` | its land: `Akkad`, `Elam`, `Amurru`, `Subartu` or `none` |
| `babylonian.eclipse.jupiter_present` | its `jupiter_present` (false with no eclipse) |
| `babylonian.visibility.*` | each planet's `visible` or `invisible` (Jupiter, Venus, Mercury, Saturn, Mars) |
| `babylonian.omens` | the ids of the selected omens |
| `babylonian.ayanamsa_deg` | `zodiac.ayanamsa_deg` |
| `babylonian.reading_utc`, `babylonian.window` | `reading_utc`, `window` |
| `babylonian.calendar.se_year`, `.intercalary`, `.day_uncertain`, `.dates` | `calendar.*` |
| `babylonian.lunar_three.na_day`, `.kur_day`, `.prev_month_days` | `lunar_three.*` |
| `babylonian.moon.illuminated`, `.waxing`, `.age_days` | `moon.*` |
| `babylonian.solstice_equinox`, `babylonian.eclipses`, `babylonian.normal_stars`, `babylonian.rise_set` | the blocks of the same names |
| `babylonian.visibility_event.*` | each planet's `{event, event_utc}` (Jupiter, Venus, Mercury, Saturn, Mars) |
| `babylonian.frame.known`, `.ramc`, `.obliquity`, `.lat` | `frame.frame_known`, `.ramc_deg`, `.obliquity_deg`, `.lat` |

Since 2026-12-12 every reading of the sky is a key (docs/VISION.md, fifteenth statement): the rows above from
`babylonian.ayanamsa_deg` down, and each position's `lat`, `speed`, `signs` and `lon_range` as fields of
`babylonian.positions.<Body>`. The function `profile_keys` in modules/babylonian/engine.py maps the engine
document to keys; `extra`
keeps only provenance (`tradition`, the `birth` input, the zodiac's mode and name, where the calendar and the
visibility were computed). The gather reads an older take forward (`modules/descent/legacy.py`). Not stored
(nineteenth statement: made from other values of the reading, read by nothing): the Moon's elongation, the
watch, the Normal Star nearest the Moon, the calendar's day range and month flag, and the omens' texts (the
ids are the reading; the texts are in `data/omens.json`).

**What a new take stores (2026-12-13, docs/design/essence.md, Build plan group 2).** The sky's first readings
(positions, calendar, visibility, rise and set, eclipses, the lunar three, the Moon's illumination and age, the
frame's angles, the window) and `babylonian.omens`: the omen rules read the heliacal events, the Moon's latitude
speed and the watch, which need the ephemeris and are not kept, so the omens are essence and stored (decided by
delegation, X13 of docs/OPEN-ITEMS.md). Its observation records `readings_version` (the version of
modules/babylonian/readings.py) and `birth_observation`, a pointer to the `subject.birth` observation the engine
ran on. Not stored, worked out by `work_out` in modules/babylonian/readings.py when the vessel is opened: `babylonian.sun_sign`,
`moon_sign`, `moon_sign_uncertain`, `eclipse.kind`, `eclipse.land`, `eclipse.jupiter_present`,
`calendar.day_uncertain`, `moon.waxing`, `frame.known` and `frame.lat` (the birth latitude, read through the
pointer; none for a date-only reading). A take that points to the birth observation keeps no copy of the
`birth` input in `extra` (`engine.BIRTH_INPUT`; X18 of docs/OPEN-ITEMS.md, decided by delegation; undo "chart takes
keep the birth copy"). A take without a pointer keeps the copy, and `frame.lat` falls back to it. In the export an
earlier take's readings are not listed among its values (X17, undo "chart readings stay in the export"); they are
worked out again, equal, when the export is read back.
The familiar's Babylonian unit reads its sign from the gathered `moon_sign` or `sun_sign`. A take stored before
this keeps every value it stored, and opens as before.
