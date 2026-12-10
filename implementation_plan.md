# Implementation plan: Babylonian sky backup for Jyotish (TODO.md §6)

Status: **awaiting owner approval.** Nothing below is built yet. Research reports are in
`docs/research/babylonian-sky/` (committed with this plan).

## 0. What it is

When the Jyotish inputs are incomplete (no birth time, or no place), a new engine,
`modules/babylonian/`, computes a Babylonian nativity reading from what the subject gave, with the
in-repo Swiss Ephemeris (`modules/astrofait`). It fills its own namespace, `babylonian.*`, at
station Chokhmah, with lower confidence. It feeds the skybox, familiar, insights and write-up, and
draws its own armillary. Once a full Jyotish reading exists it takes over and the Babylonian
reading drops out of the gather.

Tradition of record:
- **The cuneiform nativity horoscopes, 410–69 BCE** (Sachs 1952; Rochberg 1998). These give planets
  by sign on the birth date, in the order Moon, Sun, Jupiter, Venus, Mercury, Saturn, Mars, with:
  - first and last visibility;
  - the Lunar Three;
  - the nearest solstice or equinox;
  - nearby eclipses;
  - the Moon's distance from a Normal Star.
  They have **no ascendant and no houses.**
- **Nativity omens**: TCL 6 14 "when planet X has come forth" and LBAT 1593 "born in the region of
  sign X". MLC 2190 shows the two combined into a reading.
- **The Chaldean eclipse practice behind the warning to Alexander, 323 BCE**: Diodorus 17.112,
  Arrian 7.16–18 and 7.24, Plutarch 73–75; *Enūma Anu Enlil* 15–22; the substitute-king rite.
  This supplies the eclipse reading:
  - which land the birth-month eclipse concerns (the month scheme: I/V/IX Akkad, II/VI/X Elam,
    III/VII/XI Amurru, IV/VIII/XII Subartu);
  - whether Jupiter stood in the eclipse.
  The total lunar eclipse of 28 Apr 323 BCE fell in Nisannu, the month that concerns Akkad.
- **Calanus**: an ascetic's prophecy recorded by Greek and Roman authors. Nothing is computed from
  it (see decision D5).

## 1. What is computed per input level

| Input | Positions | Moon | Frame for sky and armillary | Extras |
|---|---|---|---|---|
| date | 7 bodies at local noon if a zone is known, else 12:00 UT | sign range over the civil day anywhere on Earth (UTC+14 … UTC−12); two signs on ~44% of days, so it gets a `sign_uncertain` flag | ecliptic-up, Sun at the east point, no horizon | phase, Babylonian month and day (computed at Babylon), Lunar Three of the month, nearest solstice or equinox, eclipses ±1 month with land and Jupiter presence, visibility status |
| date + place | at local noon; day window from sunset to sunset at the place | sign range over the local Babylonian day | horizon at conventional local noon, turning (the hour is unknown) | as above, plus rise and set times and eclipse visibility at the place |
| date + time + place | exact | exact, plus cubits to the nearest Normal Star | true horizon from RAMC and latitude | as above, plus watch of the night or day. Jyotish also runs; Babylonian is kept as history and superseded. |

Zodiac: Babylonian sidereal, Swiss Ephemeris mode **38 BABYL_BRITTON** (D1). Normal Stars come
from `sefstars.txt` (31 of 32); θ Cnc is added as one record in a project star file.

## 2. Phases and files

Each phase is one commit with its tests green. Phases 4–6 run in parallel (Opus agents, disjoint
files) once phase 2 has fixed the key contract.

### Phase 0: research (with this plan)
- [NEW] `docs/research/babylonian-sky/{alexander,horoscopes,armillary,integration}.md`: the four
  agent reports, with quotations tagged verified or extract-only.

### Phase 1: engine and driver
- [NEW] `modules/babylonian/drv_bab.cpp` and `build.sh`. A second driver built from the same
  `swe*.cpp` sources (plus `swehel.cpp`, D2). Commands, JSON out:
  - `pos JD SIDMODE [LAT LON]`
  - `window JD0 JD1 SIDMODE`: body longitudes at both ends of the window
  - `stars JD SIDMODE`
  - `rise JD LAT LON`: Sun and Moon rise and set, for Lunar Three and day bounds
  - `ecl JD0 JD1 [LAT LON]`: lunar and solar eclipses
  - `hel JD LAT LON`: heliacal events
  `drv.cpp` (Jyotish) stays untouched.
- [NEW] `modules/babylonian/data/stars_bab.txt`: the θ Cnc record.
- [NEW] `modules/babylonian/{__init__,__main__,cli,engine,calendar,reading}.py`
  - `calendar.py`: Babylonian month from first crescent at Babylon, day from sunset, S.E. year,
    and a documented intercalation rule for modern years.
  - `reading.py`: picks omen entries by condition.
  - CLI: `python -m babylonian chart --date … [--tz] [--lat --lon] [--time] --out`.
- [NEW] `modules/babylonian/data/{signs,gods,normal_stars,omens,lands}.json`. Every entry has a
  source and status `sourced` or `proposed`. Omen apodoses are verbatim from the published
  translation; broken lines are kept broken, and nothing is invented.
- [NEW] `modules/babylonian/stub/{drv_stub.py,fixtures.json}`: driver output recorded from a real
  build for the three test charts × three input levels.
- [NEW] `modules/babylonian/tests/`:
  - positions against Astrolog (`-s 0.124546` = Britton offset) to the arcminute;
  - the date-only Moon range;
  - eclipse dates against the catalogue;
  - recomputation of AB 251 and MLC 2190 as historical checks (Moshier mode);
  - stub against the real driver when it is built.
- [MODIFY] `.github/workflows/ci.yml`: a test step, the logging loop, and a real-driver rerun in
  the Codespaces step. [MODIFY] `.devcontainer/post-create.sh`: build and smoke-run.

### Phase 2: profile, structure, descent (the key contract)
- [MODIFY] `modules/visualizer/schema/profile.schema.json`: a `babylonian` block. It holds:
  - `input_level`, `sun_sign`, `moon_sign`, `moon_sign_uncertain`;
  - `positions.<Body>` (`$defs/babylonian_position`: lon, sign, akkadian, deg, uncertain);
  - `month`, `day`, `eclipse` (kind, land, jupiter_present);
  - `visibility.<Planet>`, `omens` (ids);
  - `extra`.
- [MODIFY] `modules/profile/uprofile/registry/axes.json`: the module row (chokhmah, route
  "14 9 10") and its axes.
  - [MODIFY] `ingest.py`: a `babylonian` kind, detected by `tradition: "babylonian"`, so it is
    never taken for Jyotish.
  - [MODIFY] `export.py`: default confidence by input level (D3).
  - [MODIFY] `tests/test_registry.py`: the new sample.
- [MODIFY] `modules/structure/tree.json`:
  - `namespace_stations.babylonian = chokhmah`;
  - a graph node;
  - a design edge on path 14 to `tiferet.relay`;
  - the chokhmah `assigned` list.
- [MODIFY] `modules/descent/gather.py`: relay `babylonian.extra`. **Supersession:** drop
  `babylonian.*` from the gather when `jyotish.lagna` is gathered.
- [MODIFY] `modules/visualizer/resolver/fidelity.py` and `maps/clarity.json`: the module in
  `MODULES`, weights, rows and coverage (date, place, time = items 1–3 of 3).
- [NEW] `modules/visualizer/samples/sample_babylonian_only.json` (date-only) and
  `sample_babylonian_place.json`.

### Phase 3: server and UI
- [MODIFY] `server/examrunner/pipeline.py`: `birth()` runs the Babylonian engine where it now
  returns "not run: birth time unknown". It also runs when there is no place, and returns
  `"babylonian"`.
- [MODIFY] `server/examrunner/app.py`: `put_birth` accepts a birth with date only, place optional
  (D6). The response carries `chart: "jyotish" | "babylonian"`.
- [MODIFY] `server/examrunner/config.py`: `MC_BABYLONIAN_DRV`, defaulting next to the Jyotish
  driver.
- [MODIFY] `server/tests/*`:
  - date-only and no-time births give a Babylonian reading;
  - a later full submission gives Jyotish and the Babylonian reading drops out of the export.
- [MODIFY] `ui/prototype/js/live.js`: a date-only option on the birth form; the chart status.

### Phase 4: visualizer (skybox, familiar, renderer)
- [MODIFY] `resolver/jy.py`: parametrise the hardcoded `jyotish.` prefix, sign table and body list
  by tradition.
- [MODIFY] `resolver/sky.py` and `maps/skybox.json`:
  - `sky.mode = "babylonian"`, with 7 bodies, no nodes, no lagna and no nakshatra band;
  - the band coloured by the 12 Babylonian signs;
  - the frame from `babylonian.extra.frame`;
  - `sky.frame.conventional` set for date-only and place-only charts.
- [MODIFY] `resolver/familiar.py` and `maps/familiar.json`:
  - a `babylonian` tier: the creature of the Moon's sign, else the Sun's, from the Babylonian
    sign figures (Hired Man, Bull of Heaven, Great Twins, Crab, Lion, Furrow, Scales, Scorpion,
    Pabilsag, Goat-fish, Great One, Tails);
  - placed per D4 relative to the `western` tier;
  - `fantastic_form.babylonian`.
- [MODIFY] `renderer/renderer.js`: a body count of 7, and a 12-segment band texture when
  `sky.mode == "babylonian"`. [NEW] `renderer/scenes/sample_babylonian_only.scene.json`.
- [MODIFY] `docs/visualizer/{skybox,familiar,resolver,clarity-and-scene}.md`.

### Phase 5: armillary display
- [NEW] `modules/visualizer/astrofait/sphere.py` (route (c)): builds the sphere JSON straight from
  engine output for any tradition and any frame. It writes:
  - `tradition`, `frame_known` (`full|place|date`), `sid_mode`, `ayanamsa_deg`;
  - objects with gods' names and `sign_uncertain`;
  - `moon_range`, `normal_stars`;
  - `paths` (Anu ±17° declination band, Enlil north, Ea south; approximate);
  - the equator; the horizon only when the place is known.
  It is checked against Astrolog's wireframe to ≤0.03°.
- [MODIFY] `modules/visualizer/astrofait/armillary.html`, tradition mode:
  - Akkadian sign names with glosses; bodies named Šamaš, Sîn, Nabû, Ištar, Nergal, Marduk,
    Ninurta;
  - no nakshatra ticks, house wedges, lagna glow or MC in Babylonian mode;
  - Normal Stars as points, labelled on hover;
  - the Moon's range arc with "?";
  - Paths and equator toggles;
  - dimming and background by frame; diurnal turn on automatically for `place`.
  Also fixes for the Jyotish mode: the hardcoded Asc 354.4883 and "Lagna (Meena)" are read from the
  data, and unknown groups no longer throw. Keys: `n` star labels, `p` Paths.
- [MODIFY] `dw2json.py`:
  - radius from the median point length (fixes the `IndexError` without a horizon);
  - optional horizon, houses and directions;
  - star dots kept;
  - ecliptic fit from the zodiac circle, not from the bodies.
- [MODIFY] `render.sh`: a Babylonian variant (`-s 0.124546`, no nodes, no hardcoded longitudes).
- [NEW] `armillary.babylonian.{date,place,full}.json` samples and screenshots, plus a headless
  check (Playwright) that every sample loads with no page errors.
- [MODIFY] `docs/visualizer/astrofait-render.md` §5: the Babylonian mode.

### Phase 6: insights and write-up
- [NEW] `modules/insights/rules/babylonian.json`, words only:
  - BAB-PLACE-<body>: the TCL 6 14 / MLC 2190 apodosis for each body whose line is preserved;
  - BAB-REGION-<sign>: LBAT 1593, preserved signs only;
  - BAB-ECLIPSE: the eclipse as a fact, its month's land and Jupiter's presence, with the EAE 20
    line;
  - BAB-MOON-TWO-SIGNS;
  - NEXT-BABYLONIAN-TO-JYOTISH: giving time and place unlocks Jyotish.
  Every rule has `when: not present('jyotish.lagna')`.
- [MODIFY] `modules/insights/{keys.py,engine.py}`: `NAMESPACES`, `MODULE_DOCS` and an `EXAMS` row.
- [MODIFY] `modules/writeup/templates/timing.json` (or [NEW] `babylonian.json`) and
  `templates/tables.json`: the reading section.

### Phase 7: docs and housekeeping
- [NEW] `docs/modules/babylonian.md`: tradition, inputs, method, output, and the Profile
  dimensions table.
- [MODIFY] `docs/modules/jyotish.md`: a short cross-reference placed after line 11 (no consistency
  rebuild needed; rerun `python3 -m consistency build` if lines move).
- [MODIFY] `docs/modules/{profile,server,insights,logging}.md`, `docs/ARCHITECTURE.md`,
  `docs/system-map.html`, `docs/index/dimensions.md`.
- [MODIFY] `TODO.md` §6: tick the item, and list what remains.

## 3. Decisions for the owner (recommendation first)

- **D1 Zodiac.** Britton 2010 (SE mode 38) is the most recent dedicated study, at 3.20° ± 0.1°.
  The alternative is Huber 1958 (mode 12), 0.12° away. Kugler 1 and 3 and Lahiri are avoided.
- **D2 Heliacal events.** Copy upstream `swehel.c` (Swiss Ephemeris 2.10.03, the same licence as
  the SE sources already in `modules/astrofait`) into `modules/astrofait/swehel.cpp`. The
  alternative is a simple arcus-visionis rule of our own.
- **D3 Confidence** (proposed values): date only 0.35, date + place 0.45, full 0.55. Jyotish
  stays 0.925.
- **D4 Familiar.** The Babylonian tier replaces the tropical `western` fallback when there is no
  Jyotish. The alternative keeps western first and uses Babylonian only below it.
- **D5 Calanus.** Keep him in the research doc and the module doc as a recorded prophecy, and
  leave him out of the subject's reading. The alternative is one write-up line quoting Arrian 7.18.6.
- **D6 Date-only births through the server.** Accept a birth with no place. The TODO names this
  case; today `put_birth` refuses it with a 400.

## 4. Known limits
- ORACC refuses TLS: it sends only its leaf certificate. SAA 8 and SAA 10 omen wording is
  therefore from search extracts until it can be fetched.
- The Babylonian calendar for modern years is a reconstruction (first crescent and intercalation
  rule); the method is recorded in the module doc.
- The three Paths as ±17° declination bands are the scholarly approximation. MUL.APIN defines them
  by rising points on the horizon.
