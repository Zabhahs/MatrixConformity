# Implementation plan: Babylonian sky backup for Jyotish (TODO.md §6)

Status: **approved ("continue"), building.** Decisions D1–D6 are taken as recommended (§3) and can
be revised; D7 is the owner's ruling. Progress is tracked in `task.md`. Research reports are in
`docs/research/babylonian-sky/` (committed with this plan).

## 0. What it is

A new engine, `modules/babylonian/`, computes a Babylonian nativity reading from what the subject
gave (date; date and place; date, time and place), with the in-repo Swiss Ephemeris
(`modules/astrofait`). It fills its own namespace, `babylonian.*`, at station Chokhmah, with lower
confidence. It feeds the skybox, familiar, insights and write-up, and draws its own armillary. When
the Jyotish inputs are incomplete (no birth time, or no place) it is the only birth chart; when
they are complete Jyotish runs as well, and the two readings complement each other (D7): both are
gathered, and where only one can be shown the one with the higher fidelity leads.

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
| date | 7 bodies at local noon if a zone is known, else 12:00 UT | sign range over the civil day anywhere on Earth (UTC+14 … UTC−12, a 50-hour window); two signs on ~92% of dates (~44% with a zone, whose window is the 24-hour civil day), so it gets a `sign_uncertain` flag | ecliptic-up, Sun at the east point, no horizon | phase, Babylonian month and day (computed at Babylon; with the window's range of days, three on every date), Lunar Three of the month, nearest solstice or equinox, eclipses ±1 month with land and Jupiter presence, visibility status |
| date + place | at local noon; day window from sunset to sunset at the place | sign range over the local Babylonian day | horizon at conventional local noon, turning (the hour is unknown) | as above (two Babylonian days in the range: a sunset falls in the civil day), plus rise and set times and eclipse visibility at the place |
| date + time + place | exact | exact, plus cubits to the nearest Normal Star | true horizon from RAMC and latitude | as above, plus watch of the night or day. Jyotish also runs; the two readings complement each other (D7). |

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
- [MODIFY] `modules/descent/gather.py`: relay `babylonian.extra`. Both `babylonian.*` and
  `jyotish.*` relay when both are stored (D7; the first build dropped `babylonian.*` once
  `jyotish.lagna` was gathered, which D7 reverses).
- [MODIFY] `modules/visualizer/resolver/fidelity.py` and `maps/clarity.json`: the module in
  `MODULES`, weights, rows and coverage (date, place, time = items 1–3 of 3). Jyotish and Babylonian
  complement each other: the birth-chart weight times `1 − (1 − F_j)(1 − F_b)` (`tables.shared_weight`, D7).
- [NEW] `modules/visualizer/samples/sample_babylonian_only.json` (date-only) and
  `sample_babylonian_place.json`.

### Phase 3: server and UI
- [MODIFY] `server/examrunner/pipeline.py`: `birth()` runs the Babylonian engine on every birth
  (date only, date and place, or full data at input level `full`), and Jyotish as well when the time
  and place are known (D7).
- [MODIFY] `server/examrunner/app.py`: `put_birth` accepts a birth with date only, place optional
  (D6). The response carries `chart` (the leading reading, `"jyotish" | "babylonian"`) and
  `charts` (every reading computed, e.g. `["jyotish", "babylonian"]`).
- [MODIFY] `server/examrunner/config.py`: `MC_BABYLONIAN_DRV`, defaulting next to the Jyotish
  driver.
- [MODIFY] `server/tests/*`:
  - date-only and no-time births give a Babylonian reading;
  - a full submission gives both readings, both gathered; a later date-only one adds a Babylonian
    take and leaves Jyotish as it was.
- [MODIFY] `ui/prototype/js/live.js`: a date-only option on the birth form; the chart status.

### Phase 4: visualizer (skybox, familiar, renderer)
- [MODIFY] `resolver/jy.py`: parametrise the hardcoded `jyotish.` prefix, sign table and body list
  by tradition.
- [MODIFY] `resolver/sky.py` and `maps/skybox.json`:
  - `sky.mode = "babylonian"`, with 7 bodies, no nodes, no lagna and no nakshatra band;
  - the band coloured by the 12 Babylonian signs;
  - the frame from `babylonian.extra.frame`;
  - `sky.frame.conventional` set for date-only and place-only charts;
  - with both readings, the one with the higher fidelity draws the sky (`sky.tradition`, D7).
- [MODIFY] `resolver/familiar.py` and `maps/familiar.json`:
  - a `babylonian` tier: the creature of the Moon's sign, else the Sun's, from the Babylonian
    sign figures (Hired Man, Bull of Heaven, Great Twins, Crab, Lion, Furrow, Scales, Scorpion,
    Pabilsag, Goat-fish, Great One, Tails);
  - placed per D4 relative to the `western` tier; with both readings, the one with the higher
    fidelity gives the creature (`familiar.tradition`, D7);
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

### Phase 6: insights and write-up (as built)
- [NEW] `modules/insights/rules/babylonian.json`: BAB-SKY, BAB-MONTH, BAB-VISIBILITY, BAB-ECLIPSE,
  BAB-OMEN-PLACE (MLC 2190), BAB-OMEN-COME-FORTH (TCL 6 14), BAB-OMEN-SIGN-PLACE and
  BAB-OMEN-SIGN-REGION (proposed; Moon sign certain only), NEXT-BABYLONIAN-TO-JYOTISH. They fire
  beside the Jyotish rules when both readings exist (D7); NEXT-BABYLONIAN-TO-JYOTISH only while
  Jyotish is absent.
- [MODIFY] `modules/insights/{keys.py,engine.py,profile.py,rules/tables.json}`; [NEW]
  `modules/writeup/templates/babylonian.json`. See `docs/modules/insights.md` §11.5.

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
  alternative is a simple arcus-visionis rule of our own. Done: `swehel.c` at tag `v2.10.03` of
  github.com/aloistr/swisseph is vendored as `swehel.cpp` and compiled into `drv_bab`; the `hel`
  command uses `swe_heliacal_ut` (the arcus-visionis rule, used until then, is gone). The Moon's
  crescent stays on Yallop's criterion. Details: docs/modules/babylonian.md, Visibility.
- **D3 Confidence** (ruled by the Babylonian council, `docs/audit/babylonian-council/resolution.md`
  §2.4): date only 0.40, date + place 0.45, full 0.55 (the medians of the councilors' votes; first
  proposed as 0.35, 0.45, 0.55). The fallback `reliability.babylonian` is the date value, 0.40.
  Jyotish stays 0.925.
- **D4 Familiar.** The Babylonian tier replaces the tropical `western` fallback when there is no
  Jyotish. The alternative keeps western first and uses Babylonian only below it.
- **D5 Calanus.** Keep him in the research doc and the module doc as a recorded prophecy, and
  leave him out of the subject's reading. The alternative is one write-up line quoting Arrian 7.18.6.
- **D6 Date-only births through the server.** Accept a birth with no place. The TODO names this
  case; today `put_birth` refuses it with a 400.
- **D7 Complement, not replacement** (owner's ruling, 2026-12-10: "It should not override but
  complement; higher fidelity."). The Babylonian reading runs on every birth and stays beside
  Jyotish: both namespaces are gathered, both count in Da'at (the birth chart's fidelity is
  `1 − (1 − F_j)(1 − F_b)`, so a profile with both is clearer than with either alone), and both appear in
  the insights, the write-up and the armillary page. Where only one reading can be shown (the
  skybox, the familiar), the one with the higher fidelity leads, Jyotish on a tie; with full data
  that is Jyotish.

## 4. Contract (fixed before parallel work)

### 4.1 Names
- **Bodies**, in canonical order (the horoscopes' order): `Moon Sun Jupiter Venus Mercury Saturn Mars`.
- **Gods** (in `data/gods.json`): Sîn, Šamaš, Marduk, Ištar, Nabû, Ninurta, Nergal.
- **Sign keys** (0–11 from 0° of the Babylonian sidereal zodiac), with the Akkadian spelling in
  `data/signs.json`:
  `HiredMan Stars Twins Crab Lion Furrow Scales Scorpion Pabilsag GoatFish GreatOne Tails`.
- **Month keys**:
  `Nisannu Ayyaru Simanu Duzu Abu Ululu Tashritu Arahsamnu Kislimu Tebetu Shabatu Addaru`.
  The display spellings (Duʾūzu, Ulūlu, Tašrītu, Araḫsamna, Kislīmu, Ṭebētu, Šabāṭu) are in the
  data file.
- **Lands**: `Akkad Elam Amurru Subartu`.

### 4.2 Engine output (`python -m babylonian chart … --out f.json`)
```
tradition "babylonian"; name; input_level "date"|"date_place"|"full"
birth {date, time|null, tz|null, lat|null, lon|null, utc|null}
zodiac {sid_mode 38, name "Babylonian sidereal (Britton 2010)", ayanamsa_deg}
reading_utc; window {start_utc, end_utc}       # the span the birth can fall in
positions {Body: {lon, lat, speed, retro, sign, akkadian, deg,
                  sign_uncertain, signs[], lon_range[lo,hi]}}
moon {elongation_deg, illuminated, waxing, age_days}
calendar {month, month_index, intercalary, day, se_year, day_starts "sunset", computed_at "Babylon"|"birthplace",
          day_uncertain, day_range[first,last], month_uncertain,
          dates [{month, month_index, intercalary, day, se_year}]}   # every Babylonian day the window covers
lunar_three {prev_month_days, na_day, kur_day}
solstice_equinox {kind, utc, month, day}
eclipses [{kind "lunar"|"solar", type, utc, month, land, jupiter_present, visible_at_place|null, magnitude}]
visibility {Jupiter|Venus|Mercury|Saturn|Mars: {status "visible"|"invisible", event|null, event_utc|null}}
visibility_computed_at "birthplace"|"Babylon"   # Babylon for a date only or a place beyond 60° N/S
normal_stars [{id, name, gloss, lon, lat, mag}]   # the reference stars in this zodiac
moon_star {star, name, cubits, direction} | null  # full only
watch {part "day"|"night", watch "first"|"middle"|"last"} | null   # full only
frame {frame_known "full"|"place"|"date", ramc_deg|null, obliquity_deg, lat|null, conventional bool}
omens [{id, source, protasis, apodosis, status}]
profile {babylonian.* keys below}
```

### 4.3 Profile keys (`babylonian.*`, station Chokhmah)
| Key | Type |
|---|---|
| `babylonian.input_level` | enum `date`, `date_place`, `full` |
| `babylonian.sun_sign`, `babylonian.moon_sign` | enum: the 12 sign keys |
| `babylonian.moon_sign_uncertain` | bool |
| `babylonian.positions.<Body>` | `$defs/babylonian_position` {lon, sign, akkadian, deg, retro, sign_uncertain} |
| `babylonian.month` | enum: the 12 month keys |
| `babylonian.day` | int 1–30 |
| `babylonian.eclipse.kind` | `lunar`, `solar`, `none` |
| `babylonian.eclipse.land` | the 4 lands or `none` |
| `babylonian.eclipse.jupiter_present` | bool |
| `babylonian.visibility.<Planet>` | `visible`, `invisible` |
| `babylonian.omens` | array of omen ids |

Everything else goes in `babylonian.extra` (the engine JSON). The observation has:
- `confidence`: 0.40 / 0.45 / 0.55 by input level (D3);
- `items_answered`: 1–3 of `items_total` 3 (date, place, time);
- `source: engine`, `instrument: babylonian`.

## 5. Known limits
- ORACC sends only its leaf certificate; it was reached with the missing intermediate supplied
  from crt.sh and verified against the USERTrust root. The SAA 8 and SAA 10 omen wording is now
  checked there (docs/research/babylonian-sky/alexander.md §4, §8). Months I, VII, VIII, IX and XII
  of the eclipse month scheme were not found stated in SAA 8 / SAA 10 and stay from search
  extracts, and so does the tablet number EAE 20 for the Jupiter-in-eclipse omen.
- The Babylonian calendar for modern years is a reconstruction (first crescent and intercalation
  rule); the method is recorded in the module doc.
- The three Paths as ±17° declination bands are the scholarly approximation. MUL.APIN defines them
  by rising points on the horizon.
