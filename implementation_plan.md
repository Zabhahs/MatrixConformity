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

---

# Soul renderer: firmament dome, real-time sky, Eye-moon

The second plan in this file (branch `claude/gifted-fermat-uluzjd`). Its per-subject chart sphere is
`modules/visualizer/astrofait/chart_sphere.py` (named `sphere.py` while that branch was separate;
`sphere.py` is the route (c) generator of Phase 5 above).

## Plan: real-time sky with the armillary as a grand distant landmark

Approved by the owner on 2026-12-10:

1. **Time of day matches real life.** The renderer computes the real Sun's altitude for the
   viewer's place and the current clock, and blends day, golden hour and night continuously.
   The armillary is **red against the blue day sky** and **gold in the night sky**. It is a
   distant 3D object, enormous, towering over the horizon behind the soul and glowing through
   the fog, the way the world tree stands over the land in Valheim.
2. **The armillary is built from AstroFAIT's chart sphere** (Astrolog `-XX -X3` wireframe,
   converted by `dw2json.py`), generated per subject from their own birth data on the server.
3. **The app's Soul view runs the WebGL renderer** on real data; the 2D canvas is only a fallback
   when WebGL2 is missing. Production quality, nothing demo-only.

### Why it did not look right (findings)

1. The app's Soul view and welcome hero used the 2D placeholder in `ui/prototype/js/soul.js`;
   only `live.html` mounted the WebGL renderer.
2. The resolver set the hour from the dasha key light's elevation (`resolver/style.py:246-290`),
   so the sample chart rendered as daytime with a near-white horizon.
3. The sky shader had no landmark; the armillary lived only in `astrofait/armillary.html`.
4. Fog, terrain and post were tuned for a daylight sun.

### Contract (all three work streams build to this)

#### `scene.armillary` (server and resolver produce, renderer consumes)

The `dw2json.py` sphere object for the subject's own chart, the same shape as
`modules/visualizer/astrofait/sphere.sample.json`: `frame` (+y up, east −z, south +x, west +z;
unit sphere; horizon y = 0), `vertices`, `groups` (horizon, prime_vertical, meridian_houses,
zodiac, spokes, aspects), `objects` (grahas with `pos`), `ecliptic` (`pole`, `lon0`, `lon90`),
`celestial_pole`, `labels`. Coordinates rounded to 4 decimals. `null` only when the chart cannot
be computed; the renderer then builds horizon, meridian, equator and ecliptic rings from
`sky.frame` and `sky.band` so the landmark is never missing.

#### `scene.sky.observer` (resolver produces)

`{ "lat": deg, "lon": deg (east +), "tz": "IANA" }` from `subject.birth.*`. The UI may pass a
better place in `opts.observer` (device location, only when permission is already granted; the
app never prompts for it).

#### Renderer options (`mountSoul(canvas, scene, opts)`)

- `opts.observer` `{lat, lon}` overrides `scene.sky.observer`.
- `opts.clock` a function returning a `Date` (default `() => new Date()`); used by tests and
  screenshots to pin an hour. Sun position (NOAA algorithm) is recomputed every 30 s; palettes
  blend continuously.
- Controller adds `setObserver({lat, lon})`, `timeOfDay()` → `{sunAltitude, day, golden, night}`,
  and `regionAt(clientX, clientY)` → one of `form`, `metal`, `familiar`, `sky`, `armillary`,
  `base`, or `null`, so the app's "tap any part" keeps working.

#### `style.time_of_day` (maps/style.json → resolver → scene; renderer has the same defaults)

| key | day | golden | night |
|---|---|---|---|
| sky_zenith | #2f6fb0 | #2a3f6a | #03060c |
| sky_horizon | #9cc3dc | #e0a070 | #0b1a22 |
| fog_near | #6f93a6 | #4d6b6b | #08151a |
| fog_mid | #86a9bd | #738f99 | #0f2229 |
| fog_far | #b7d0de | #e6b37a | #142c35 |
| ambient_sky | #8fb4d0 | #59808c | #1a2a36 |
| ambient_ground | #2a2c22 | #1f211a | #07090a |
| key_colour | #fff4e0 | #ffb070 | #8fa8c8 |
| key_intensity | 2.2 | 2.0 | 0.35 |
| bloom_strength | 0.35 | 0.45 | 0.65 |
| rays_strength | 0.5 | 0.9 | 0.8 |
| exposure | -0.35 | -0.25 | 0.0 |
| figure_exposure | 0.6 | 0.75 | 1.0 |
| star_visibility | 0 | 0.25 | 1 |

Weights from the real Sun's altitude `a` (degrees): `night = 1 − smoothstep(−8, −2, a)`;
`day = smoothstep(8, 18, a)`; `golden = 1 − night − day` (clamped ≥ 0). By day the key light is
the Sun at its real direction; at night it is the Moon (`sky.light.accent.dir`), scaled by
`sky.moon.illumination`. The dasha layers keep their meaning: halos, `sky.saturn.veil` (overcast,
mist), `sky.light.key.flicker` and the mid-fog lean toward the mahadasha colour still apply on
top of the blended palette. `style.atmo_time` is no longer chosen by the resolver.

#### `style.armillary`

| key | value | meaning |
|---|---|---|
| colour_day | #b3261e | red against the blue sky |
| colour_night | #e8b44a | gold in the night sky |
| emissive_day | 1.2 | HDR multiplier |
| emissive_night | 3.0 | blooms hard at night |
| distance | 320 | units from the soul, behind it (world −z) |
| radius | 140 | so it rises far above the hills |
| centre_elevation_deg | 8 | centre just above the horizon; the lower part sinks into fog and hills |
| spin | "sidereal" | rotates about `celestial_pole` at the real sidereal rate from the real clock |
| breath_hz | 0.08 | gentle glow breathing |
| breath_depth | 0.12 | |
| tube_sides | 5 | low-poly tubes |
| tube_major | 0.012 | tube radius as a fraction of `radius` (horizon, meridian, prime vertical, zodiac, equator) |
| tube_minor | 0.005 | houses, spokes, degree ticks |
| graha_orb | 0.03 | low-poly orbs at `objects[].pos` |
| fog_cap_day | 0.7 | fog may hide at most this share of it by day |
| fog_cap_night | 0.55 | and at night: it always shows through the gloam |

### Work streams

| Stream | Owns (only these files) |
|---|---|
| A. Renderer | `modules/visualizer/renderer/{renderer.js,geometry.js,gl.js,embed.js,index.html,headless_check.cjs,screens/}`, `modules/visualizer/shaders/*` |
| B. Resolver, server, AstroFAIT | `modules/visualizer/resolver/*`, `modules/visualizer/maps/*`, `modules/visualizer/schema/*`, `modules/visualizer/renderer/scenes/*`, `modules/visualizer/astrofait/*`, `server/*`, `.devcontainer/*`, CI workflows, `docs/visualizer/*`, `docs/ARCHITECTURE.md`, `docs/modules/*` |
| C. App | `ui/prototype/*`, `docs/ui/*` |

Integration, screenshots of day, golden and night, commit and push: lead session.

---

## Phase 2: the armillary as the dome of the firmament (owner, 2026-12-10)

The owner wants the soul scene to look like Astrolog's chart sphere seen from inside (`renders/sphere.png`): its
zodiac with sign glyphs and degree ticks, planet glyphs, horizon, meridian and house circles, as a glowing,
half-faded hemisphere vaulting over the whole sky. It should give the skybox titanic scale, the way the tree
does in Valheim. A toggle zooms out to a full view of the whole sphere.

### How it reads as titanic

- **Inside, overhead.** The sphere is centred on the soul and is far larger than the land: radius 3000 against
  ridges at 800. Its upper hemisphere is the sky; the ridgelines overlap its foot.
- **Perspective does the work.** Thousands of evenly spaced degree ticks and house lines converge toward the
  horizon, so the eye reads a structure that spans the world.
- **Haze grades it.** Clear and glowing near the zenith, fading into the gloam toward the horizon; overall about
  half opacity, so stars and sky show through. Glow scatters into the fog at night.
- **Glyphs at monumental size.** The 12 sign glyphs ride the ecliptic, about 4° tall. Planet glyphs sit at their
  chart places. All are Astrolog's own turtle strokes, extruded as thin lit tubes.

### Changes

| Stream | Change |
|---|---|
| Glyphs (new) | `modules/visualizer/astrofait/glyphs.py` parses `szDrawSign*` / `szDrawObject*` from `modules/astrofait/xdata.cpp` with `DrawTurtle`'s rules into `glyphs.json` (polylines per sign and graha). `sphere.py` (now `chart_sphere.py`) attaches the glyph ids to the sphere's labels and objects. |
| Resolver/map/schema | `style.armillary` gains `view` ("dome" default, "full"), `dome_radius` 3000, `opacity_day`, `opacity_night`, `horizon_fade_deg`, `glyph_size_deg` 4, `tick_*`. The off-axis keys (`distance`, `centre_elevation_deg`, `azimuth_offset_deg`) go. |
| Renderer | The armillary is centred on the soul at `dome_radius`, oriented by the chart frame, turning at the sidereal rate. Horizon-graded fade, additive glow, glyph meshes. `setView("dome" \| "full")` eases the camera out beyond the sphere to show the whole globe, as in `armillary.png`, and back. `regionAt` → `armillary` on lines and glyphs. |
| App | An "Armillary" toggle in the Soul view's HUD (index and live) calling `setView`. |
| Docs/tests | style.md, skybox.md, astrofait-render.md; glyph parser tests against Astrolog's strings; headless shots for dome day, dome night and full view. |

### Decisions (owner, 2026-12-10)

- **Colour (c):** rings, ticks and house circles red by day, gold by night; zodiac sign glyphs and graha glyphs and
  orbs in Astrolog's colours (`objects[].astrolog_colour`, sign colours from the render's palette).
- **It belongs to both skies.** By day it looks the way the Moon looks in daylight: pale, washed into the blue by
  the air, low contrast, impossibly distant and giant. At night it glows over the stars.
- **The Mystic Moon.** The Earth hangs in the sky beside the Moon, as Gaea's sky shows it: an original low-poly,
  pixel-textured Earth, lit by the real Sun, with its phase and its daylight fade matching the Moon's.
- **Later, not now:** a 3D scaffold for the world-tree look.

### Contract, phase 2

#### `scene.armillary.glyphs` (stream B attaches it; stream A draws it)

```
"glyphs": {
  "units": "turtle strokes normalised: glyph height 1, centred on (0,0), +x right, +y up",
  "signs":   { "1": [[[x,y],[x,y],...], ...], ..., "12": [...] },   // Aries..Pisces, Astrolog's
                                                                    // szDrawSign2 where present, else szDrawSign
  "objects": { "<objects[].name>": [[[x,y],...], ...], ... },      // szDrawObject*, keyed by sphere object name
  "sign_colours": { "1": "#rrggbb", ... }                            // Astrolog's sign colours (element)
}
```

Sign labels in `labels` (kind "sign", index 0-11) map to `signs[index + 1]`.

#### `style.armillary` (replaces the phase 1 keys)

| key | value | meaning |
|---|---|---|
| view | "dome" | default view in the soul scene; "full" zooms out to the whole globe |
| dome_radius | 3000 | centred on the soul; far beyond the ridges (800) |
| colour_day | #b3261e | rings and ticks by day |
| colour_night | #e8b44a | rings and ticks at night |
| emissive_day | 1.0 | |
| emissive_night | 3.0 | |
| opacity_day | 0.32 | daylight-Moon fade |
| opacity_night | 0.6 | half-faded firmament |
| sky_scatter_day | 0.65 | by day the dome's colour is mixed this far toward the sky behind it |
| horizon_fade_deg | 25 | fades from full at this altitude to 0 at the horizon |
| glyph_size_deg | 4 | sign glyph height, in degrees of sky |
| graha_glyph_size_deg | 2.5 | |
| spin | "sidereal" | |
| breath_hz | 0.08 | |
| breath_depth | 0.12 | |
| tube_sides | 4 | |
| line_width_deg | 0.12 | major rings |
| minor_width_deg | 0.05 | houses, ticks, glyph strokes |
| halo_day | 0.04 | |
| halo_night | 0.6 | |
| full_view_distance | 2.6 | camera distance in radii for the full view |
| full_view_seconds | 2.5 | eased transition |

#### `style.sky_bodies`

| key | value | meaning |
|---|---|---|
| moon_diameter_deg | 3.0 | the real Moon at its real place, enlarged |
| earth_diameter_deg | 6.0 | the Mystic Moon |
| earth_offset_deg | [-9, 4] | from the Moon, along the sky (left, up) |
| day_fade | 0.55 | both bodies washed into the daylight sky |

The real Moon's place comes from the observer and clock (a low-precision lunar ephemeris in the renderer);
its phase from the real Sun. The Earth is lit by the same Sun.

#### Renderer API

`setView("dome" | "full")`, `view()`; `regionAt` returns `armillary` on rings and glyphs, `sky` elsewhere
above the land, `moon` / `earth` on those discs (the app maps both to the Sky channel).

### Work streams, phase 2

| Stream | Owns |
|---|---|
| A. Renderer | `modules/visualizer/renderer/{renderer.js,geometry.js,gl.js,embed.js,index.html,headless_check.cjs,screens/}`, `modules/visualizer/shaders/*` |
| B. Glyphs, data, docs | `modules/visualizer/astrofait/*`, `modules/visualizer/{resolver,maps,schema}/*`, `modules/visualizer/renderer/scenes/*`, `server/*`, `docs/visualizer/*`, `docs/ARCHITECTURE.md` |
| C. App | `ui/prototype/*`, `docs/ui/*` |

### Phase 2 amendment: the Eye-moon and the palette (owner, 2026-12-10)

The owner supplied four film frames as colour and aesthetic direction (kept out of the repository; described
here in words). Everything is drawn originally; no frame is traced or copied.

- **The Eye-moon replaces the Earth (the Mystic Moon).** A vast pale moon, about 16° across, hanging low in the
  sky. It is washed into the daylight blue like the daytime Moon: powder blue-white, very low contrast, and it
  dissolves into the haze at its lower edge. Its face is engraved, as if cut into stone: great sweeping bands
  like armillary rings crossing it, fine filigree, and one large almond-shaped eye. The engraving is a shade
  lighter and a shade darker than the face, readable only up close. At night it glows faintly silver-blue
  against the stars. Lit by the real Sun; the real Moon stays small at its true place.
- **Day palette: cobalt.** Saturated ultramarine at the zenith fading to a pale cyan-white haze at the
  horizon, with soft white cloud banks low down.
- **Golden hour: a red sun in an amber sky.** The Sun becomes a huge red disc. The sky is orange and amber, with
  dark clouds rimmed in gold, a green-yellow glow near the horizon and the land in dark silhouette.
- **Night: slate teal.** The gloam is slate blue-teal rather than black, the stone is slate with dusky
  rose-brown accents, and the dome glows gold over it.

| key | day | golden | night |
|---|---|---|---|
| sky_zenith | #1d4fb4 | #6a2a1e | #050a14 |
| sky_horizon | #a8c8e4 | #f0a040 | #2a4452 |
| fog_near | #6d8fb0 | #5a3a2a | #1a2c34 |
| fog_mid | #8fb0d0 | #a8603a | #2e4a56 |
| fog_far | #c4d8ea | #f2b060 | #3d5b6e |
| ambient_sky | #7fa6d6 | #c87848 | #2a4250 |
| ambient_ground | #2a2c26 | #2a1610 | #0c1012 |
| key_colour | #fff4e6 | #ff6a2a | #a8c0d8 |
| key_intensity | 2.2 | 2.0 | 0.35 |
| bloom_strength | 0.35 | 0.55 | 0.65 |
| rays_strength | 0.4 | 1.0 | 0.8 |
| exposure | -0.3 | -0.2 | 0.0 |
| figure_exposure | 0.6 | 0.75 | 1.0 |
| star_visibility | 0 | 0.15 | 1 |
| sun_disc_colour | #fff8e8 | #d8301e | (below the horizon) |
| sun_diameter_deg | 1.5 | 8 | |

`style.sky_bodies` becomes: `moon_diameter_deg` 3.0, `eye_moon_diameter_deg` 16, `eye_moon_offset_deg`
[-14, 6] (from the real Moon, +x right, +y up), `eye_moon_colour` #a8c4e6, `eye_moon_engraving` 0.12 (contrast
of the engraving), `day_fade` 0.6. The `earth_*` keys go. `regionAt` returns `eye_moon` in place of `earth`.

---

# Daily practice: the soul loop, toward a proof-of-concept web app on Vercel

The third plan in this file. Status: **approved by the owner on 2026-12-12 with the recommended
decisions P1–P11. Phase 1 is built (tests reported passing); phases 2a and 2b are being built;
phase 2c follows. Phases 3–19 are revised to the owner's second to fifth statements
(`docs/VISION.md`) and await the owner's approval. The near-term target is a proof-of-concept web
app hosted on Vercel, as the owner likes it, before iOS and Android. Tiers and payments are later
work (after phase 19).**

Sources (this plan points to them rather than repeating them):

- `docs/VISION.md`: the owner's words, the source of truth.
- `docs/research/daily-practice/`: `exam-flow.md` (Back / Next, saving, resume), `progression.md`
  (lessons, the daily sky, verified birth time, data model and API), `ux-audit.md` (the UI/UX
  audit, 360 px screens, tokens and components).
- `docs/research/product/architecture.md`: the Homunculus, tiers, journaling, backend and ports.
- `docs/audit/loop-council/resolution.md`: the user loop the council proposes, its reconciled
  numbers, what the owner's third statement settled (§1a), and the decisions left to the owner.

**Terms.** A *card* is one questionnaire item shown as a tarot card. A *hand* is 7 cards; the owner
allows one hand and up to 2 extra hands a day. A *thematic group* is a set of items inside one
subscale that share an idea and can together yield an insight; the owner ruled that hands are made
of these. A *scoring unit* is the smallest part of an instrument the scorers turn into a normed
value today (a subscale, facet, criterion pair or block). A *station* is the sefirah a module sits
at (`modules/structure/tree.json`). A *path* is the relation between two stations: the cross-module
readings. The *garden* is the plants and small animals that grow in the soul scene's landscape, one
plant per day of login; the *cultivation meters* are the owner's two counts of days (streak and
total). The *Homunculus* is the "dwarf in the flask" character. The *proof of concept* (POC) is the
web app hosted on Vercel that the owner reviews before any phone port.

## 0. What the owner asked for

First statement: (1) Back and Forward in the test; (2) a UI that works better on phones; (3) each
answer saved as the user goes; (4) daily login with a Duolingo-like progression, a few questions a
day, and the Babylonian and Jyotish readings to consult; (5) a birth-certificate-verified time, with
Jyotish recalculated.

Second statement: (6) daily engagement builds the soul render; paid tiers open deeper analysis and
conversation with the Homunculus; (7) the loop: login → a daily horoscope from the sky and the
personality data to date, cross-referenced for synchronicities → 7 questions as tarot cards swiped
left or right → up to 2 extra hands a day → the soul render with clickable anima / animus → guidance
to insights or to the Homunculus → tapping the soul raises it, arms out, an alchemical circle glows,
the Tree of Life spheres come forward, each showing what has been revealed → a journal written in the
app or imported from the notes app; (8) the valheim-PS1 styling is kept, the chakra mirror is a to-do;
(9) backend, web view and ports decided later.

Third statement: (10) hands of 7 are built by subdividing subscales into groups of ideas that can
reasonably be grouped together to extract insight; (11) the user is never asked to fill out a whole
instrument at once; (12) conflicting answers may be followed by a prompt to explain the difference
and why; (13) build first, billing is far away; a POC web app on Vercel before iOS and Android;
(14) self-harm in the Homunculus's conversation, ruled in the owner's words (see phase 16).

Fourth and fifth statements: (15) each day of login adds a plant to the landscape, with specialties
on multiples of 3, 5 and 7 days, never overwhelming; (16) a cultivation score on two meters, login
streak and total login count, unlocking levels over a year; (17) a quote of the day from the owner's
1001 maxims; (18) streak bonuses: a wish shown to one person whose profile suggests they would
benefit, arriving in their sky as a burning comet that, tapped, falls into their wishing-well to be
read again; and prayers or dreams left at a shrine, read through incense smoke and gone for that
reader after exit.

## 1. Findings that shape the plan

From the first research wave:

- Answers were committed one by one but an offline answer was lost; the server refused a second
  answer to an item; going back on branching items could score hidden answers. Phase 1 fixed these.
- On phones the live app had no navigation below 980 px, scrolled sideways at 360 and 320 px, and
  lost focus after every question (`ux-audit.md` §1). Phase 2 fixes these.
- Consistency compares answers only inside one session, so the course is one long-lived session
  (`progression.md` §3.1). Divergence follow-ups and an explanations route already exist
  (`runner.py` `follow_ups`, `POST /api/exam-sessions/{sid}/explanations`).
- The profile's dasha keys go stale within weeks (`descent/asof.py:40`); the birth row keeps no
  history or time source; sign-in tokens are never renewed; no user time zone is stored.
- Daily content with a source exists for the Babylonian sky of any date and the Jyotish running
  periods and Saturn status; none for transits, panchanga or daily omens (P4, P5).

From the second wave and the third statement:

- **361 cards, about 52 hands, make one full cycle**; 106 are forced-choice and 255 are 4- to 9-point
  scales (resolution §4). The first cycle takes about 18, 26 or 52 days at three, two or one hands.
- **Scoring credits only complete scoring units**: `fidelity.py` gives coverage 0 to a module with no
  values and no scorer prorates. Thematic groups smaller than a subscale therefore need their own
  reading (in words) if a hand is to yield insight; the normed value still needs the whole subscale.
- Grouping by idea changes the published item order of instruments whose subscales are interleaved
  (RAADS-R above all); the card comparison (decision L3) covers it.
- The renderer can already pick the familiar, form, armillary, moon and sky (`renderer.js`
  `regionAt`); the figure is built from limb endpoints, so the soul's rise is a pose layer. A `/tree`
  endpoint and sphere meshes do not exist.
- The server has no journal upload (`TODO.md` §5); the intake adapters exist. The Homunculus does not
  exist. Entitlements and payments do not exist and are later work.
- **For the POC:** the UI already reads its API origin from `window.MC_API_BASE` (`live.js`) and the
  server honours `MC_CORS_ORIGINS`; `server/Dockerfile` builds Astrolog but neither ephemeris driver
  (`TODO.md` §6), so a hosted server today cannot compute Jyotish or the Babylonian sky.

## 2. Phases and files

Each phase is one commit with its tests green. Migrations are numbered in landing order; the names
assume the order listed. Where a phase depends on an owner decision (§4), it names it and is built
with the recommended answer, switchable by data or settings.

**The POC milestone** is phases 2c to 18, each deployed to the POC as it lands, so the owner sees the
loop take shape. Build order: 3 → 4 → 6 → 7 → 8 → 9 → 11a → 11b is the spine. Phase 5 can run beside
any of them after 4; phases 13 and 17 after 4; phase 10 after 9; phase 12 after 9; phase 14 after 7 and 13; phase 15
after 8; phase 16 after 13 and 15; phase 18 closes the POC. Phase 19 (the wish and the shrine) follows
the core loop and joins the POC only if the owner wants it there. Later work follows.

### Phase 1: answer changes, saving, resume (server) — **built**, tests reported passing
- [NEW] `server/examrunner/migrations/0003_answer_edits.sql`: revision, client time, operation id
  and cursor columns (SQLite and PostgreSQL).
- [MODIFY] `server/examrunner/runner.py`: `save_answer` as an idempotent upsert by session and
  item (later `client_at` wins); answers hidden by a branch change kept but left out of scoring
  and progress; cursor; whole-session read; open-session list; Finish refused while items remain.
- [MODIFY] `server/examrunner/app.py`: `GET /api/exam-sessions?status=open`, whole-session `GET`,
  `PUT …/answers/{exam}/{item}`, `POST …/answers:batch`, `PUT …/cursor`; the existing answer,
  state and finish routes changed as in `exam-flow.md` §4.1.
- [MODIFY] `server/examrunner/pipeline.py`: score visible answers only.
- [NEW] `server/tests/test_exam_flow.py` (25 cases, `exam-flow.md` §5.1).
- [MODIFY] `docs/modules/server.md` §5.

### Phase 2: Back / Next and phone conformance (client) — **2a and 2b being built; 2c next**
2a (Opus, being built):
- [MODIFY] `ui/prototype/js/live.js`: the runner rewritten: Back / Next, the local outbox with
  retry, resume on load, the save state ("Saved", "Saving…", "Offline · will sync"), focus to the
  question, re-sign-in that keeps the outbox.
- [MODIFY] `ui/prototype/live.html`: bottom tab bar under 600 px, compact rail to 959 px and on
  landscape phones, the top bar compacted, viewport meta, the `runner` class.
- [MODIFY] `ui/prototype/css/aero.css`: sticky practice bar with safe-area insets, `100dvh`,
  44 px targets, scales in one row or stacked in order, hover only where the device hovers, the
  contrast tokens (`--ink-3`, `--accent`, `--field-border`, HUD chip), nothing under 12 px.
- [NEW] `server/tests/browser/exam_flow.js`, `server/tests/test_exam_flow_browser.py`: the
  headless checks (`exam-flow.md` §5.2; `ux-audit.md` §7.2 row 24), skipped without Playwright.

2b (Sonnet, being built):
- [MODIFY] `ui/prototype/js/soul.js`, `modules/visualizer/renderer/renderer.js`: pause when
  off-screen or hidden, a still under reduced motion, recovery from a lost WebGL context.
- [MODIFY] `modules/visualizer/astrofait/armillary.html`: viewport meta, pinch zoom, on-screen
  buttons for the letter toggles.

2c (Sonnet, after 2a and 2b land): the static prototype brought to match, and every remaining
"now (mobile conformance)" finding of `ux-audit.md` §2 and §7.1. The agent checks each item against
what 2a and 2b delivered and completes what is missing.
- [MODIFY] `ui/prototype/index.html`, `js/app.js`: the same tab bar and top-bar compaction; focus
  always to the h1 after a route change; the "Keys:" hint hidden on coarse pointers; ArrowLeft /
  Right only outside radio groups; SOI-R count bands as a vertical list (§2.4, §7.1 rows 4-5).
- [MODIFY] `ui/prototype/js/live.js`: on every route, focus the h1, reset the scroll and set
  `document.title`; the radio group named by the question and described by its position; roving
  tab index with arrow keys; unlabelled scale points named "2 of 7" with the endpoint labels
  attached; no auto-focus of text fields on coarse pointers; `api()` catches network errors and
  shows an offline or error state with Retry, and engine reasons are mapped to plain words (no
  `MC_JYOTISH_DRV` text on screen); the display name or "Guest" in place of the subject id; the
  place picker as an accessible combobox with candidates directly under the field and the count
  announced; "I don't know the time" disables the time and uncertainty fields; errors tied to their
  fields; single-key shortcuts behind a setting (off on touch) or scoped to the option group; an
  inline "Saved" state in place of the 2.8 s toast; skeletons with `aria-busy`; internal status words
  and the "Exam runner" nav item removed; `short_title` in the runner caption; on the soul screen,
  the explanation as a bottom sheet over the lower third (no page scroll), an "In words" region with
  the HUD facts as a description list, the stage track as an ordered list, and toggles that keep a
  constant name (§2.1, §2.4, §2.6, §7.1 row 3).
- [MODIFY] `ui/prototype/live.html`: candidate list under the place field, 48 px toggle rows, the
  "In words" region and stage list markup, `interactive-widget=resizes-content`.
- [MODIFY] `ui/prototype/css/aero.css`: `.app{grid-template-columns:minmax(0,1fr)}` below 980 px;
  `scroll-padding` for the bar and tab bar; the landscape-phone query (side rail, no sticky bar, the
  soul tank sized by `dvh`); safe-area padding on `.main` and the toast; module headings that wrap;
  tab labels that hold at 200 % text; the sky on a fixed layer instead of
  `background-attachment:fixed`; blur on fixed chrome only (`.glass--card` for scrolling cards);
  the two-ring focus on inputs; rings on toggle tracks and pips and a border on the tube track; a
  solid Sade Sati band; 44 px hit areas for HUD chips, `.btn.small`, timeline bubbles and the brand
  link on coarse pointers; `:active` states and no tap highlight; `overscroll-behavior` on the
  runner; the type, space and breakpoint tokens of `ux-audit.md` §5.2-5.4 in place of the 980 /
  1180 / 600 px queries; the dark-theme field border; ambient animations paused when hidden and run
  once on coarse pointers; question stems in weight 400 and the 400 / 600 fonts preloaded (§2.1-2.5,
  §7.1 row 2).
- [MODIFY] `modules/visualizer/renderer/renderer.js`: an optional `maxFps`, 30 on coarse pointers
  (§2.5, §7.1 row 7); [MODIFY] `ui/prototype/js/soul.js`: `modulepreload` of the renderer when the
  Soul tab is pressed.
- [MODIFY] `server/tests/browser/exam_flow.js`: the overflow, single-nav, focus and target checks
  run on every screen, not only the runner.
- [MODIFY] `docs/ui/frutiger-aero.md`: §2.1 ratios on glass and sky, §2.8 breakpoints and the tab
  bar, §5 corrected claims (§7.1 row 9).

### Phase 3: the POC hosting: web UI on Vercel, API in a container — **built, not deployed** (2026-12-13)
Architecture §6.1-6.2. Vercel serves the static UI and the renderer; the Python server, scorers and
ephemeris drivers run in the existing container on a host of the owner's choosing (decision B1); the stores
on Supabase's PostgreSQL. The owner deploys from `docs/DEPLOY.md`.
One origin: `vercel.json` forwards `/api/*` to the container (`MC_API_ORIGIN`, a Vercel setting), so the
page's relative `/api/` calls need no `config.js`, `live.html` is unchanged and no CORS is set;
`MC_PUBLIC_URL` (already there) is the Vercel address, so the OAuth redirects need no `oidc.py` change.
- [NEW] `vercel.json`: framework none, `buildCommand` `bash tools/build_site.sh _site`, routes: `/` to
  `live.html` (307), `/api/(.*)` to `${MC_API_ORIGIN}/api/$1`, then the files.
- [NEW] `tools/build_site.sh`: the one script that assembles the site (page, renderer, shaders) for Vercel
  and GitHub Pages; [MODIFY] `.github/workflows/pages.yml` calls it.
- [MODIFY] `server/Dockerfile`: one engines stage builds the Jyotish driver, the Babylonian driver (with
  `sefstars.txt`) and the headless Astrolog and smoke-runs each; `MC_JYOTISH_*`, `MC_BABYLONIAN_*` set;
  `requirements-pg.txt` installed; no fixed `MC_PORT`; health check on `MC_PORT`, else `PORT`, else 8750.
  [MODIFY] `server/Dockerfile.dockerignore`, [NEW] `.dockerignore` (the same list). Closes the `TODO.md`
  §6 Docker item.
- [NEW] `server/requirements-pg.txt`; [MODIFY] `server/examrunner/config.py` (`PORT`), `app.py`
  (`no-store` on the two redirects), `server/run.sh` (pins `MC_PORT=8750`).
- [MODIFY] `modules/profile/uprofile/adapter.py`: PostgreSQL connections reopen when lost outside a
  transaction; no server-side prepared statements. `registry.py`: the registry sync is skipped when
  unchanged (each profile-store open re-wrote it: 418 statements on PostgreSQL).
- [NEW] `tools/local_pg.sh` (a throwaway PostgreSQL, optionally with TLS), `tools/vercel_standin.py`
  (Vercel's routes locally); [NEW] `server/tests/test_hosting.py`, `test_pg_hosting.py`,
  `test_vercel_layout.py`, `tests/browser/vercel_layout.js`; `UPROFILE_TEST_PG_ALL=1` runs every
  server and profile test on PostgreSQL ([MODIFY] both test helpers).
- [MODIFY] `.github/workflows/ci.yml`: `requirements-pg.txt`, `test_pg_hosting`, every test on
  PostgreSQL, the site build, the image served on `PORT`.
- [NEW] `docs/DEPLOY.md`; [MODIFY] `docs/modules/server.md` (§2, §8, §11, §12), `docs/LIVE.md` §7.
- Left for the owner: the container host, region, guest sign-in in public, the Supabase plan
  (`docs/DEPLOY.md`, Choices). A host file (`cloudbuild.yaml`, `fly.toml` or `render.yaml`) is written
  once the host is chosen.

### Phase 4: Today, the local date and the daily sky (facts) — Sonnet
The smallest daily reason to return, with no exam changes (`progression.md` §4, §7 phase 1).
- Migration 0004 is taken by `0004_demographics.sql` (built; the account holds sex at birth and
  identity, asked once: **ruled**, docs/VISION.md eleventh statement; `docs/modules/server.md` §4), so
  this phase's migration takes the next free number.
- [NEW] `server/examrunner/migrations/0004_daily.sql` (next free number): account `tz` and home place; `activity`;
  `sky_cache`; `daily_card` (`progression.md` §6). [MODIFY] `server/examrunner/db.py`.
- [NEW] `modules/jyotish/daily.py`: `periods_at`, `grahas_at`, `counts_from` (facts only, P4);
  [MODIFY] `modules/descent/asof.py`: `periods_at` for dates outside the stored lists, which ends
  the stale period; [NEW] `modules/jyotish/tests/test_daily.py`.
- [NEW] `modules/babylonian/daily.py`: `sky_of_day` with the omens dropped (P5) and the comparison
  with the nativity added; [NEW] `modules/babylonian/tests/test_daily.py`.
- [NEW] `server/examrunner/sky.py` (the two day cards and their caches), `server/examrunner/daily.py`
  (local date from `account.tz`, the `today` payload).
- [MODIFY] `server/examrunner/app.py`: `GET /api/me/today`, `GET /api/me/sky/babylonian`,
  `GET /api/me/sky/jyotish`, `PUT /api/me/settings`; `as_of` from the local date for insights,
  write-up and scene; sliding token renewal in `authenticate`.
- [NEW] `ui/prototype/js/live/shell.js`, `today.js`, `sky.js`; [MODIFY] `ui/prototype/live.html`,
  `css/aero.css`: Today as the landing screen with the two sky cards and the soul's daily still
  (`ux-audit.md` O8).
- [NEW] `server/tests/test_sky.py`, `server/tests/test_daily.py`.

### Phase 5: verified birth time — Sonnet
Small and isolated (`progression.md` §5).
- [NEW] `server/examrunner/migrations/0005_birth_history.sql`: time source, attestation time,
  sources count and version on `birth`; `birth_history`. [MODIFY] `server/examrunner/db.py`.
- [MODIFY] `server/examrunner/app.py` (`put_birth`, `POST /api/me/birth/time`,
  `GET /api/me/birth/history`), `pipeline.py` (`birth(..., sources=)`), `birthtime.py`: the source
  kept, each submission in the history, the before / after of chart facts returned.
- [NEW] `ui/prototype/js/live/birth.js` (split from `live.js`): "How do you know the time?", the
  recalculation, the What changed table (P8).
- [NEW] `server/tests/test_birth_time.py`.

### Phase 6: the thematic groups and what each can yield — Opus
The owner's ruling on hands (resolution §1a, 1); decision L1. Design-heavy: it decides what a hand
means. The groups are drafted from the item wordings and each instrument's own literature (the
module docs in `docs/modules/` and `docs/instruments/`), each marked sourced or proposed, and brought
to the owner as a set.
- [NEW] `modules/exams/groups.json`: per instrument and subscale, the thematic groups (item ids, the
  idea they share, the insight they can yield, the minimum answered to read it, sourced or proposed);
  routing, the RAADS-R cover, the primitive poles and the Wechsler form marked as givens, not cards.
- [MODIFY] `modules/exams/loader.py`, `validate.py`, `modules/exams/tests/`: every card in exactly one
  group, groups inside one subscale and one block, the card counts (361 dealt, 106 forced-choice)
  computed from the definitions and asserted.
- [NEW] `modules/exams/groups.py`: a group's reading from its answers, as a band in words (no normed
  score), with the item order it was answered in.
- [MODIFY] `modules/visualizer/schema/profile.schema.json`, `modules/profile/uprofile/registry/`:
  group readings as `<module>.groups.<group_id>` keys, provisional only, never a take.
- [NEW] `modules/insights/rules/groups.json`: one insight rule per group reading, in words, sourced or
  marked proposed; [MODIFY] `modules/insights/tests/test_rules.py`, `test_disclosure.py`.
- [MODIFY] `docs/modules/exams.md`: the groups and how they relate to scoring (a group reading is
  not the instrument's normed value; that still needs the whole subscale).

### Phase 7: the course and the dealer of hands (server) — Opus
Hands over the Phase 1 saving API (resolution §3, row 2).
- [NEW] `server/examrunner/migrations/0006_course.sql`: `exam_session` kind and course number;
  `answer.meta` (group, hand, local date, shown pole, time on card, changes, card or list mode);
  `group_state`; `exam_progress`; `daily_plan` holding hands (number 1–3, the cards, dealt and done
  times); an owner query view for the card-against-list comparison. [MODIFY] `db.py`.
- [NEW] `server/examrunner/course.py`: one course session holding every instrument; group and
  instrument completion; scoring when an instrument completes; retake availability from
  `modules/visualizer/maps/clarity.json` `tables.retake`; the consistency check run on the course's
  answers after each hand, so divergences surface as they arise.
- [NEW] `server/examrunner/hands.py`: the dealer: whole thematic groups packed into 7 cards, at most
  two runs, carry-over first, a hook for the station of the day (phase 10), and the daily cap of 3
  hands read from one setting. No route deals a whole instrument.
- [MODIFY] `server/examrunner/runner.py`: `next_question(..., group=)`, `_pending(..., exam=)`; the
  shown pole and card metadata recorded. Answers use Phase 1's `PUT` and batch routes unchanged.
- [MODIFY] `server/examrunner/pipeline.py`: completion runs with run ids `<sid>.<n>`.
- [MODIFY] `server/examrunner/app.py`: `POST /api/me/course`, `GET /api/me/hand` (today's hand with
  its instruction cards, in the question shape of `runner.present`), `POST /api/me/hand` (deal the
  next; refused past the cap), `GET /api/me/path`. [MODIFY] `daily.py`: hands in the `today` payload.
- [NEW] `server/tests/test_course.py`, `server/tests/test_hands.py`.

### Phase 8: the card hand (client) — Opus
Depends on decision L2 (the card format): every face is built and a per-format table chooses which
is shown, so the owner's ruling is a data change.
- [NEW] `ui/prototype/js/live/controls.js`: item controls per response format, which also make up the
  plain list.
- [NEW] `ui/prototype/js/live/cards.js`: the faces of the retention paper §2.2 (two-halved, pole,
  pole with crown, turning, dial, ladder, seal, and the block's instruction card); the gesture (the
  label past which the card is released is what is saved; flick speed ignored; release before the
  first mark springs back; swipes start 24 px from screen edges); the per-format face table.
- [NEW] `ui/prototype/js/live/hand.js`: dealing, the discard pile as Back and the deck's edge as
  Forward, one history entry per card (P9), set aside, the end-of-hand spread, time on card, the
  phase 2 outbox for every answer, random assignment to cards or the plain list (decision L3).
- [MODIFY] `ui/prototype/live.html`, `js/live.js`, `css/aero.css`: the deck; settings for plain cards
  and keyboard shortcuts; the whole-instrument runner and its multi-select list taken off the
  person's paths (resolution §1a, 2; it stays reachable to the owner for testing).
- [NEW] `server/tests/browser/hand.js`, `server/tests/test_hand_browser.py`: a hand at 360 px with
  touch, keyboard and plain-list runs; saved values equal across modes.

### Phase 9: rescoring after a hand, and what the soul shows — Opus
Depends on decision L4. Valheim-PS1 constraint applies.
- [MODIFY] `modules/profile/uprofile/store.py`, `export.py`, `modules/profile/uprofile/tests/`: the
  `provisional` role (P1): newest provisional values shown when newer than the latest take, never a
  take. [MODIFY] `modules/visualizer/schema/profile.schema.json`.
- [MODIFY] `server/examrunner/pipeline.py` (a `role` argument), `course.py` (after every hand, the
  group readings it closed; a provisional normed run when a hand completes a subscale), `hands.py`
  (the end-of-hand result: stations fed, groups closed, stage before and after, in words).
- [MODIFY] `server/examrunner/app.py`: `GET /api/me/scene?previous=<snapshot>` using the resolver's
  existing `previous_scene` for `clarity.delta`.
- [MODIFY] `modules/visualizer/renderer/renderer.js`, `embed.js`: cards drawn into the soul as motes
  at their stations' body zones, `clarity.delta` played as condensation there, the stage name carved
  when a threshold is crossed; the daily still regenerated.
- [MODIFY] `ui/prototype/js/live/hand.js`: the end-of-hand sequence; [MODIFY]
  `modules/visualizer/renderer/headless_check.cjs`: a delta screenshot on the sample scenes.
- [NEW] `server/tests/test_rescoring.py`.

### Phase 10: the daily horoscope with cross-references — Opus
Synchronicities as rules (resolution §3, row 4; decision L6). Facts and authored rule text only.
- [NEW] `modules/insights/rules/synchronicity.json`: rules that fire on a fact of today's sky together
  with a profile fact (the Moon today in the natal Moon's sign; a period boundary within the week of
  a recorded divergence; the running lord named by a pattern rule), sourced or marked proposed,
  checked by `insights check`.
- [MODIFY] `modules/insights/profile.py`, `keys.py`: a `today.*` context built from the two day cards
  and passed with `as_of`; profile values are still read only through the gather.
- [MODIFY] `server/examrunner/sky.py`, `daily.py`: the horoscope tablet (the day cards' facts, the
  top synchronicity, the station of the day, "while you were away" after a lapse); [MODIFY]
  `hands.py`: the station of the day breaks ties in the deal.
- [MODIFY] `ui/prototype/js/live/today.js`: the tablet.
- [MODIFY] `modules/insights/tests/test_rules.py`; [NEW] `server/tests/test_horoscope.py`;
  [MODIFY] `docs/modules/insights.md`.

### Phase 11a: the Tree of Life endpoint and scene data — Sonnet
- [NEW] `server/examrunner/tree.py`: per station of `modules/structure/tree.json`, its modules, its
  state (dark, kindled, revealed, whole, deepened), its stage in words, the insights routed through it
  including group insights (screen-safe, as `outputs.insights_screen`), its write-up section, the
  cards laid and what would reveal more; Da'at hidden until the first cross-instrument comparison,
  then holding the divergence prompts (phase 14); the paths between stations.
- [MODIFY] `server/examrunner/app.py`: `GET /api/me/tree`, `GET /api/me/tree/{station}`.
- [MODIFY] `modules/visualizer/resolver/resolve.py`, `style.py`: `scene.tree` (sphere positions from
  the tree's layout, and states) and `style.circle` (palette and glyph set from `modules/symbols/`);
  the operative anima or animus figure named in the scene. [MODIFY]
  `modules/visualizer/maps/style.json`, `modules/visualizer/schema/scene.schema.json`,
  `modules/visualizer/resolver/tests/test_resolver.py`; the sample scenes re-resolved.
- [NEW] `server/tests/test_tree.py`.

### Phase 11b: the soul's rise, the alchemical circle, the spheres, clickable anima / animus — Opus
Valheim-PS1 constraint applies. Reduced motion turns the rise into a cross-fade.
- [MODIFY] `modules/visualizer/renderer/renderer.js`: an interaction state machine (idle, rising,
  open, returning); `setMode("tree")`; a pose layer (rest, raised, arms out) interpolating limb
  endpoints; sphere meshes; `regionAt` returning `sefirah:<id>`, `path:<a>-<b>`, and `anima` or
  `animus` for the familiar and for the figure when its form is the anima or animus figure.
- [MODIFY] `modules/visualizer/renderer/geometry.js`: posable limb endpoints; the circle mesh on the
  ground plane with its glyphs (the armillary glyph path), the day glyphs and this week's planetary
  days (P6).
- [MODIFY] `modules/visualizer/renderer/embed.js`, `ui/prototype/js/soul.js`: taps and sheets.
- [NEW] `ui/prototype/js/live/tree-sheet.js`: the station sheet (the reading in words, insight cards
  verbatim, the write-up section, what would reveal more); "In words" extended to the spheres and the
  familiar.
- [MODIFY] `modules/visualizer/renderer/headless_check.cjs`: rest, raised and open on the sample
  scenes, with frame time measured.

### Phase 12: the garden of the mind, the cultivation meters, the maxim of the day — Opus
The owner's fourth statement (resolution §1b). Valheim-PS1 constraint applies; the plants and the
small ambient animals are designed originally for this project, copying no existing game's
creatures; the garden stays visible but never overwhelming. Depends on decisions G1-G3.
- [NEW] `server/examrunner/migrations/0007_garden.sql`: `login_day` (account, local date, first
  sign-in time; one row per local day). [MODIFY] `db.py`.
- [NEW] `modules/garden/__init__.py`, `cultivation.py` (pure functions: the total login count, which
  never falls; the streak of consecutive local days, which carries the bonuses; the cultivation score
  and its level on a one-year ladder read from data), `maxims.json` (the owner's maxims, which the
  owner fills; it ships with a schema and no text), `tests/test_cultivation.py`.
- [NEW] `modules/visualizer/maps/garden.json`: plant kinds, the specialties on multiples of 3, 5 and 7
  days (a rosebush, small animals), placement rings round the plinth, the density cap, the level
  ladder (placeholder until the owner sets it).
- [NEW] `modules/visualizer/resolver/garden.py`: `scene.garden` from the login counts: one plant per
  day, the specialties, positions seeded by account and day number so a plant never moves once
  placed, and above the density cap older plants grow and merge rather than more being added.
  [MODIFY] `modules/visualizer/resolver/resolve.py` (a `garden` input beside `armillary`),
  `modules/visualizer/schema/scene.schema.json` (`scene.garden`),
  `modules/visualizer/resolver/tests/test_resolver.py`.
- [NEW] `server/examrunner/garden.py`: the login day recorded on the first signed-in request of a local
  day; the two meters, the level and the day's maxim. [MODIFY] `server/examrunner/app.py`: the garden
  input passed to the scene; meters and maxim in the `today` payload; `GET /api/me/garden`.
- [NEW] `modules/visualizer/renderer/garden.js`: low-poly plant and creature geometry with idle
  motion; [MODIFY] `modules/visualizer/renderer/renderer.js`: the garden drawn in the landscape from
  `scene.garden`, the newest plant marked on the day it appears.
- [MODIFY] `ui/prototype/js/live/today.js`: the maxim of the day and the two meters (words and a
  quiet gauge; the cultivation score is the owner's meter of days, not an instrument score).
- [NEW] `server/tests/test_garden.py`; [MODIFY] `modules/visualizer/renderer/headless_check.cjs`:
  gardens at day 1, 30 and 365 on a sample scene, to check the cap.

### Phase 13: the in-app journal and import — Sonnet
Architecture §5. The Hod analyser, which reads the content, stays its own item (`TODO.md` §6).
- [NEW] `server/examrunner/migrations/0008_journal.sql`: the intake records in the main database
  (entries with a source kind, a full-text index on SQLite FTS5 and PostgreSQL), and revocable import
  tokens scoped to journal import. [MODIFY] `db.py`.
- [MODIFY] `modules/intake/store.py`: a store backed by the server's storage adapter.
- [NEW] `modules/intake/adapters/keep.py` (Google Keep Takeout JSON), `enex.py` (Evernote); [MODIFY]
  `modules/intake/adapters/__init__.py`, `modules/intake/tests/test_adapters.py`.
- [NEW] `server/examrunner/journal.py`: entries written with the writer fixed to the account and the
  zone from `account.tz`; `journal.*` statistics appended to the profile; a search function.
- [MODIFY] `server/examrunner/app.py`: `POST`, `GET` and `DELETE /api/me/journal`,
  `POST /api/me/journal/import` (files, including a Takeout ZIP, or a JSON body from an Apple
  Shortcut with an import token), import-token routes; entries in the export and account deletion.
- [NEW] `ui/prototype/js/live/journal.js`: the book beside the flask, the one-line prompt, entries
  through the outbox; [MODIFY] `live.html`, `css/aero.css`.
- [NEW] `server/tests/test_journal.py`.

### Phase 13b: reflection (a vision module of its own) — Opus
The owner's sixth statement (`docs/VISION.md`; ruling R10). Awaiting approval with the other later
phases. The journaling and reflection screens are structured as guided exercises in the manner of
DBT, CBT, ABA or ACT, chosen from the person's profile. The screens are named journaling and
reflection and name no method, as the owner wrote.
- [NEW] `docs/research/reflection/`: research first (Opus): which exercises of each method can be
  done alone in writing, their published sources, and a proposed table from profile keys and insight
  ids to exercises. Exercise wording comes from the sources or from the owner; none is invented. The
  table is the owner's to approve (decision J-R1).
- [NEW] `modules/reflection/` (`exercises.json`, `select.py`, tests): the exercises as data (steps,
  prompts, the fields a person fills), and the selection from the profile, the day's hand and the
  open conflicting-answer prompts (phase 14).
- [MODIFY] `server/examrunner/journal.py`, `app.py`: `GET /api/me/reflection/today`; a completed
  exercise is stored as a journal entry with its exercise id, so the analysis and the Homunculus
  (phases 15–16) read it with the rest of the journal.
- [MODIFY] `ui/prototype/js/live/journal.js`, `css/aero.css`: the exercise as pages of the book.
- [NEW] `server/tests/test_reflection.py`.

### Phase 14: conflicting answers: prompts to explain — Sonnet
The owner's ruling (resolution §1a, 3); answers the open item in `TODO.md` §3. The consistency module
is the source; the explanation feeds the journal and intake side.
- [MODIFY] `server/examrunner/course.py`, `hands.py`: after a hand, divergences new since the last
  hand become prompts ("two answers point different ways: explain the difference and why"), from the
  consistency check's divergence texts and the existing `follow_ups`.
- [MODIFY] `server/examrunner/app.py`, `pipeline.py`: the existing explanations route served for the
  course session; each explanation also written as a journal entry with source kind `explanation`
  through `journal.py`, so the Hod side and the Homunculus read it.
- [NEW] `ui/prototype/js/live/reflect.js`: the prompt after the hand and in the Da'at sheet, optional,
  through the outbox.
- [NEW] `server/tests/test_divergence_prompts.py`.

### Phase 15: the Homunculus as the guide (no model calls) — Opus
Depends on decision H8 (his look and name). Valheim-PS1 constraint applies to his figure.
- [NEW] `modules/homunculus/__init__.py`, `character/homunculus.md` (the character sheet, the owner's
  to change), `lines/guide.json` (interface lines and loop lines as authored frames around engine
  text, placeholders naming the insight id or key), `lines.py` (today's lines, idle state, and an
  invitation with its reason), `tests/test_lines.py` (every placeholder resolves; no score reaches a
  line).
- [MODIFY] `server/examrunner/app.py`: `GET /api/me/homunculus/today`.
- [NEW] `modules/visualizer/renderer/homunculus.js`: the corner figure in its flask, a separate
  low-poly asset (not the soul's `homunculus` form); [NEW] `ui/prototype/js/live/homunculus.js`: the
  corner, idle states, lines, "what is this?", the reaction to the hand from time on card.

### Phase 16: the Homunculus conversation — Opus
Depends on decisions H2 and X1. Architecture §1-2.
- [NEW] `modules/homunculus/context.py` (the context builder, words layer only), `stance.json` and
  `schema/stance.schema.json` (moves and triggers), `examples.jsonl`, `provider.py` (a
  provider-neutral adapter with one implementation; refusals handled; replies as structured output
  with sources), `grounding.py` (cited ids exist; no score numbers; dates and lords match),
  `memory.py` (session summaries, commitments, folios), `eval/` (scenarios and recorded responses),
  `cli.py` (`python -m homunculus eval`).
- [NEW] `modules/homunculus/scripted/self_harm.json` and its trigger in `stance.json`: **self-harm in
  conversation follows the owner's ruling in `docs/VISION.md`, third statement**, which ends the
  conversation with a referral card to support services. Engineering point: the owner's fixed wording
  is a scripted response in the character service, chosen by the person's gender (`subject.gender_identity`,
  asked once) as the owner wrote
  it, not generated by the model; the referral card is a UI element shown when the scripted response
  ends the conversation.
- [NEW] `server/examrunner/migrations/0009_homunculus.sql`: `conversation`, `conversation_message`,
  `conversation_memory`, `usage_ledger`. [MODIFY] `db.py`.
- [NEW] `server/examrunner/homunculus.py`: the daily draught with its top-ups, the quota checked
  before a call, refused turns not counted, cost written to the ledger.
- [MODIFY] `server/examrunner/app.py`: `POST /api/me/homunculus/messages` (streamed),
  `GET /api/me/homunculus/conversations`, `DELETE` of a conversation and of memory items;
  conversations in the export and deletion. [MODIFY] `config.py`: provider and model per route.
- [MODIFY] `ui/prototype/js/live/homunculus.js`: the conversation sheet, streamed text, source chips,
  the flask level, the folio shelf, the referral card.
- [MODIFY] `.github/workflows/ci.yml`: the evaluation on recorded responses and the stance schema.
- [NEW] `server/tests/test_homunculus.py` (with a fake provider; the scripted response is returned
  verbatim and ends the conversation).

### Phase 17: install and reminders — Sonnet
Can be built any time after phase 4. P11 and decision L13.
- [NEW] `ui/prototype/manifest.webmanifest` (with an Android share target for journal text),
  `ui/prototype/sw.js` (shell precache, network-first API, outbox replay, per-day caches),
  `ui/prototype/icons/`; [MODIFY] `vercel.json` to serve them with their types and scope.
- [NEW] `server/examrunner/migrations/0010_push.sql`: `push_subscription` with a `channel` column
  (`webpush`, `apns`, `fcm`) and the account's reminder time. [MODIFY] `db.py`.
- [NEW] `server/examrunner/push.py`; [MODIFY] `__main__.py` (`remind`, with the cadence thinning
  after a lapse), `config.py` (VAPID keys); `GET /api/me/reminder.ics` in `app.py`.
- [MODIFY] `modules/homunculus/lines/guide.json`, `ui/prototype/js/live/homunculus.js`: he asks for
  the reminder after the first reveal.
- [NEW] `server/tests/test_push.py`.

### Phase 18: docs and housekeeping — Sonnet
- [NEW] `docs/modules/daily.md`, `docs/modules/homunculus.md`; [MODIFY]
  `docs/modules/{server,exams,jyotish,babylonian,profile,insights,intake,consistency}.md`,
  `docs/ARCHITECTURE.md`, `docs/LIVE.md`, `docs/visualizer/{clarity-and-scene,style}.md`, `TODO.md`,
  `task.md`; rerun `python3 -m consistency build` if doc lines move.

### Phase 19: the wish, the comet, the wishing-well and the shrine — Opus
The streak bonuses of the owner's fourth and fifth statements (resolution §1b). After the core loop;
it joins the POC only if the owner wants it there. Valheim-PS1 constraint applies. Depends on G4 and
outside fact X4.
- [NEW] `server/examrunner/migrations/0011_shrine.sql`: `offering` (author, kind wish / prayer /
  dream, text, created time); `wish_delivery` (offering, the one recipient, the themes it was matched
  on, delivered, tapped and fallen times; **kept**: the recipient's wishing-well is a permanent
  collection); `shrine_read` (offering, reader, opened and closed times; **one reading**: once closed
  the offering is not served to that reader again). [MODIFY] `db.py`.
- [NEW] `server/examrunner/shrine.py`: who may send (the streak levels of G4); wish matching: one
  recipient chosen at random among accounts whose screen-safe insight themes match the wish (no raw
  scores; the author is never shown); the shrine serving one unread prayer or dream per incense
  stick; closing after confirmation marks it gone for that reader; offerings in the export and deleted
  with the author's account.
- [MODIFY] `server/examrunner/app.py`: `POST /api/me/offerings`, `GET /api/me/wishes` (the comets
  waiting and the wishing-well), `POST /api/me/wishes/{id}/fall`, `GET /api/me/shrine/next`,
  `POST /api/me/shrine/{id}/close`; [MODIFY] `garden.py`: the streak level gates the bonuses.
- [MODIFY] `modules/visualizer/resolver/sky.py`, `garden.py`, `scene.schema.json`: `scene.sky.comets`
  (one per waiting wish) and `scene.garden.well` and `scene.garden.shrine` placed in the landscape.
- [MODIFY] `modules/visualizer/renderer/renderer.js`, `garden.js`: a burning comet in the sky layer;
  `regionAt` returning `comet:<id>`, `well` and `shrine`; the fall from the sky into the wishing-well;
  the well and the shrine with its incense sticks; smoke that swirls and reveals the message (reduced
  motion: a fade).
- [NEW] `ui/prototype/js/live/shrine.js`: sending a wish or an offering; the well's sheet listing the
  kept wishes to read again; the shrine message with the "are you sure" prompt on exit.
- [NEW] `server/tests/test_shrine.py` (matching, one recipient, kept wishes, one-time shrine reads).

### Later work, after the POC: entitlements, tiers and payments — Sonnet (server), Opus (the exchange)
Billing is far away (resolution §1a, 4). Recorded so the POC keeps the door open; built only when the
owner calls for it, with decisions T1-T7 and the licence item X2.
- [NEW] `server/examrunner/migrations/00NN_entitlements.sql` (`product`, `entitlement`,
  `store_event`); `server/examrunner/entitlements.py` (`entitlements(account)`, `require(feature)`,
  depth features only); `server/examrunner/billing.py` (web checkout and signed webhooks).
- [MODIFY] `server/examrunner/app.py` (`GET /api/me/entitlements`, checkout and webhook routes),
  `outputs.py`, `tree.py`, `sky.py`, `homunculus.py` (depth gating), `__main__.py` (reconciliation).
- [NEW] `ui/prototype/js/live/exchange.js`; [MODIFY] `renderer.js` (the athanor lit, sealed paths).
- [NEW] `server/tests/test_entitlements.py`, `server/tests/test_billing.py`.
- Then the store wrapper (decision B3) with in-app purchase through the same `store_event` table.

## 3. Constraints on every phase

- **Valheim-PS1 styling** on every renderer phase (2b, 2c, 9, 11b, 12, 15, 19, and the later exchange): the
  two registers of `docs/visualizer/style.md` (a grounded low-poly world under a modern lighting
  stack; the soul as a PS1 hologram), with the existing shaders' vertex snapping and affine textures.
- **No scores on screen** (`TODO.md` §2): every new surface, group readings and the Homunculus read
  the words layer.
- **No whole instrument at once** (resolution §1a, 2): the person reaches items only through hands.
- **The backend, web host and phone ports stay open** (architecture §6.5). Every phase keeps every
  screen to one JSON call with all state on the server; opens new tables through the existing SQLite /
  PostgreSQL storage adapter, with each migration written for both; puts file blobs behind a
  two-method `put` / `get` interface; reads the account only through `authenticate()`; keeps the
  scorers and ephemeris drivers on the Python side, never in the client; keeps the API origin a
  setting (`MC_API_BASE`, `MC_CORS_ORIGINS`), so the UI on Vercel and the API elsewhere is one
  configuration among several; keeps the model provider behind one adapter; and keeps the push
  `channel` column. Nothing is built that only one host, one auth provider or one phone shell can serve.

## 4. Decisions (recommendation first)

The full reasoning is in the sources: `exam-flow.md` §6, `progression.md` §8, `ux-audit.md` §8,
`architecture.md` §8, and the loop council's resolution §1a, §3 and §7.

### Approved on 2026-12-12 (P1–P11)

- **P1 Partial instruments.** Approved: complete subscales give provisional values, replaced when the
  instrument is final; PASQ gives none until complete. Decision L4 asks how often they are written.
- **P2 Answers after Finish.** Approved: locked.
- **P3 Answers hidden by a branch change.** Approved: kept, not scored, left out of the export.
- **P4 Daily Jyotish content.** Approved: running periods with dates and Saturn status with the
  existing timing texts; transits and panchanga as facts only.
- **P5 Babylonian omens on the daily card.** Approved: not shown; the card shows the day's sky.
- **P6 Continuity marker.** Approved: week dots, drawn in the scene in the alchemical circle as this
  week's planetary days. Its "no streak counter" part is **superseded** by the fourth statement ("a
  cultivation score ... over a 1-year period of login streaks / total login counts (two meters...)"):
  the streak meter exists and carries the bonuses; the total count never falls.
- **P7 Size of the daily set.** **Superseded** by the second statement ("answer 7 questions presented
  as "tarot cards" … up 2 extra hands a day") and the third ("I dont condone asking the user to fill
  out the entire thing all at once"). The day is one hand of 7, with two more on offer.
- **P8 Certificate time.** Approved: ask only how the time is known; store no scan; 5 minutes default.
- **P9 Phone back gesture.** Approved: one history entry per question; in a hand, per card.
- **P10 Guests.** Approved: offer linking a guest account to Google or Apple.
- **P11 Reminders.** Approved: opt-in, Web Push and `.ics`. Decision L13 proposes when and how.

### Ruled by the owner on 2026-12-12 (third, fourth and fifth statements)

- **R1 Hands of 7** are made by subdividing subscales into groups of ideas that can be grouped to
  extract insight (phase 6). This replaces lesson-aligned hands.
- **R2 No whole instrument at once**: no path in the product asks for it (phase 8).
- **R3 Conflicting answers** may be followed by a prompt to explain the difference and why (phase 14);
  this closes the `TODO.md` §3 architecture item on showing divergences as prompts.
- **R4 Build first; billing is far away**: tiers and payments are later work; the licence question
  blocks nothing now.
- **R5 A POC web app on Vercel**, as the owner likes it, before iOS and Android (phase 3 onward).
- **R6 Self-harm in the Homunculus's conversation**: as the owner wrote in `docs/VISION.md`, third
  statement, ending with a referral card to support services (phase 16; `TODO.md` §2 amended).
- **R7 The garden of the mind** (fourth statement): a plant per day of login, specialties on
  multiples of 3, 5 and 7 days, never overwhelming; a cultivation score on two meters, streak and
  total, unlocking levels over a year; a maxim of the day from the owner's collection (phase 12). The
  cultivation score is the owner's meter of days, not a psychometric score, so `TODO.md` §2 on scores
  is untouched.
- **R8 Streak bonuses** (fourth and fifth statements): a wish to one person whose profile suggests
  they would benefit, arriving as a burning comet that falls into their wishing-well and is kept to be
  read again; prayers and dreams at the shrine, read once through the incense smoke (phase 19).

### Stated by the owner on 2026-12-12 (sixth statement), phases awaiting approval

- **R9 After the soul reaches better clarity**, tapping the soul also reveals an insight about the
  day and the week from the Babylonian and Jyotish charts. This extends phase 10 (a week view beside
  the day: the running Jyotish periods and the Babylonian sky across the next seven days, and the
  synchronicity rules run over that span) and phase 11b (the reading shown in the soul's rise). It
  is the loop's content once the instruments are complete, beside retakes, the garden and the
  journal.
- **R10 Reflection** is a vision module of its own (phase 13b): the journaling and reflection
  screens are structured as self-administered DBT, CBT, ABA or ACT exercises chosen from the
  person's profile, under the name of journaling and reflection.
- **J-R1 (open, the owner's)**: the table from profile to exercises, and the exercise texts, after
  the research of phase 13b.

### Loop and cards

- **L1 The thematic groups.** *Recommend drafting the groups per instrument and subscale from the item
  wordings and each instrument's literature, each with the insight it can yield, marked sourced or
  proposed, and approving them as a set.* A group reading is not a normed score, and grouping
  RAADS-R by idea changes its published order; the card comparison (L3) covers that.
- **L2 The card format.** *Recommend direction for the pole, drag marks for strength, swipe up for a
  midpoint, the two-step RAADS-R card, and tap faces for 7- and 9-point scales.* Alternative: swipe
  only the 106 forced-choice cards and a chip scale on the card for the rest.
- **L3 Cards against a plain list before launch.** *Recommend the comparison* (means, variances,
  internal consistency per subscale, skips, time), *the plain list kept as a setting, and a tap scale
  for any format where the comparison shows a difference.*
- **L4 Rescoring after every hand.** *Recommend writing, after every hand, a provisional reading for
  each group it closed, and a provisional normed run whenever a hand completes a subscale*, so the
  soul and the spheres change after every hand. Alternative: only when an instrument completes.
- **L5 How hands are packed.** *Recommend whole groups packed into 7 cards, at most two runs, carry-over
  first, the station of the day breaking ties* (the retention paper's rules, kept where they fit R1).
- **L6 The horoscope.** *Recommend computed facts plus synchronicity rules written as insight-rule
  data and an authored line from the Homunculus.* Alternative: a model composes the prose nightly from
  the same facts (about $0.02-0.66 per user a month by model class).
- **L7 The Wechsler entry.** *Recommend treating it as entry of scores from a printed report (one short
  form of ten numbers), not as filling out an instrument*, since its scorer needs all ten together.
  Alternative: leave it out of the product.
- **L8 Navigation.** *Recommend the scene as the primary navigation once its objects exist (deck, sky,
  soul, flask, book, a rune for settings), a labelled plain menu always reachable, and the phase 2 tab
  bar shown by default until then and afterwards behind a "plain navigation" setting.*
- **L9 Back and Forward in a hand.** *Recommend the discard pile and the deck's edge as taps; the swipe
  is an answer, never navigation*, which reconciles the owner's swipe with `exam-flow.md` D3.
- **L10 The journal moment.** *Recommend it at the end of the loop, prompted by the card the person
  hesitated on or by today's sky*; the book is open from the flask at any time.
- **L11 Hand data.** *Recommend recording time on card, changes and skips per card*, for the
  Homunculus's reaction and the card comparison.
- **L12 Retakes and the observer.** *Recommend retake hands at the fidelity table's intervals, a
  retake interval set for the `borderline_pas` blocks, and the observer invite built* (`TODO.md` §3).
- **L13 Notifications.** *Recommend one opt-in reminder a day, asked for by the Homunculus after the
  first reveal, carrying a sky fact or an open unit, thinning after a lapse.* The retention paper also
  proposes no result content on a lock screen, citing Apple guideline 4.5.4.

### Garden and shrine

- **G1 Meters.** *Recommend plants and specialties keyed to the total login count, so the garden never
  shrinks, and the streak meter counting consecutive local days with a login and carrying the
  bonuses.* The owner sets the levels and their thresholds across the year; a placeholder ladder at
  7, 30, 90, 180 and 365 days stands until then.
- **G2 Density.** *Recommend a cap on visible plants, above which older plants grow and merge rather
  than more being added*, with creatures few and quiet, so the garden is never overwhelming.
- **G3 The maxims.** *Recommend one maxim a day from the owner's file, in the file's order per account
  from the person's first day.* Alternative: the same maxim for everyone on a given date.
- **G4 The wish and the shrine.** *Recommend anonymous wishes and offerings, a wish matched to its one
  recipient by screen-safe insight themes chosen at random among the matches, and the owner setting
  which streak levels unlock each bonus.*

### Soul and tree

- **S1 Sphere states.** *Recommend five states tied to data at each station (dark, kindled, revealed,
  whole, deepened), with Da'at hidden until the first cross-instrument comparison.*
- **S2 What a sphere opens.** *Recommend every single-module reading in full, including its group
  insights and write-up section, free for good.* The paths and the synthesis are the depth a later
  tier would sell.
- **S3 The clickable anima / animus.** *Recommend the familiar beside the soul, and the figure itself
  when its form is the anima or animus figure*, both opening the Yesod reading in words.
- **S4 The chakra mirror.** Stays a to-do (`TODO.md` §7).

### Homunculus

- **H1 Architecture.** *Recommend a server-side character service calling a hosted model through a
  provider-neutral adapter, with the stance as versioned data and context from the gather, insights,
  the sky, journal retrieval and memory.* No on-device model in the first version (architecture §1.3).
- **H2 Model per route.** *Recommend choosing it on an evaluation set: the small class for free turns
  and the guide, a stronger class for depth, batch runs for nightly work.*
- **H3 His allowance.** *Recommend him free as the guide with a daily draught of about 6 replies,
  topped up by journal entries and extra hands, shown as the liquid in his flask; when it runs out the
  corked flask turns into the journal box.* Larger draughts and longer memory wait for tiers.
- **H4 Grounding.** *Recommend every challenge citing an insight, a journal entry or an earlier
  conversation as a chip that opens it, from the words layer only, checked before the reply is stored.*
- **H5 Stance.** *Recommend ground, press, credit, step (companion paper §2.4), an intensity the person
  can change, a gentle first week, silence during the hand and one reaction at its end.*
- **H6 Per-user weights.** *Recommend none; a "soul voice" mode later as a second character over the
  same cached context* (architecture §1.10).
- **H7 Visible memory.** *Recommend the shelf of folios, each openable and removable by the person.*
- **H8 Look and name.** *Recommend the original design of the companion paper §2.2, distinct from the
  series' figure and from the soul's `homunculus` form, with concept art for approval; he asks to be
  named at the end of the first week.*
  **Direction from the owner, 2026-12-12 (eighth statement):** two reference images as the concept
  (kept out of the repository; described here in words, as with the Eye-moon frames). A round glass
  flask on a small black iron stand, among an alchemist's bench things (an hourglass, jars, a
  mortar, papers). Inside it a being of black soot or smoke with no fixed body: at rest a small dark
  ball low in the flask; roused, it swells to fill the glass and shows a face. The drawn reference
  has stubby arms and hands pressed to the inside of the glass, and corked necks on the flask. The
  mood is the point: a contained, watchful, mocking presence. This replaces the companion paper's
  pale mandrake-root figure as the direction. His figure is drawn originally for this project in the
  valheim-PS1 style: the face, eye, mouth and flask shape are our own design and are not copied from
  the references. Concept art comes to the owner for approval before phase 15 builds him.

### Journal

- **J1 Import paths.** *Recommend the in-app journal and file import first (Markdown, text, HTML, Day
  One, and new Keep Takeout and Evernote adapters), an Apple Shortcut for Apple Notes, and a native
  share extension with the store wrapper.*
- **J2 Storage.** *Recommend the intake records in the main database behind the storage adapter*, in
  the export and deleted with the account; the import token separate and revocable; explanations of
  conflicting answers stored there as entries of their own kind.

### Outside facts (the owner's)

Reported by the papers and the architecture analysis; not verified by the council (resolution §7).

- **X1 The store consent rule and AI disclosure.** Apple guideline 5.1.2(i) requires disclosure and
  explicit permission before personal data is shared with third-party AI; the GDPR, Article 9,
  requires explicit consent for health and sexual-orientation data; companion-chatbot laws (California
  SB 243, New York GBL Article 47) and the EU AI Act, Article 50, require telling users they are
  talking to an AI. *Recommend deciding with counsel how permission and disclosure are given before
  the conversation goes beyond the POC.*
- **X2 Licences (a noted later item, blocking nothing now).** The Swiss Ephemeris is AGPL or a paid
  professional licence; Astrolog is GPL v2. *Recommend settling it when billing comes: buy the
  professional licence, or accept AGPL terms and publish the service's source.*
- **X3 Facts to re-check before a store launch.** Apple 4.3(b) (fortune telling as a saturated
  category), changing store commissions and link-out terms, payment processors' high-risk
  categories, automatic-renewal laws.
- **X4 User-written content shown to other users.** App stores have requirements for apps that show
  user-written content to other users (for example ways to report content and block users). The wish
  and the shrine are the product's first such content. *Recommend checking these when the store ports
  are planned.*

### Backend and ports

- **B1 Where the POC's server runs (the owner's choice).** Vercel hosts the static UI and renderer.
  *Recommend the existing server container on a container host of the owner's choosing, the API on a
  subdomain, and the stores on a volume (SQLite) or a managed PostgreSQL (Supabase's is one).* Python
  on Vercel functions is not recommended: the ephemeris drivers are native binaries, and size and
  duration limits apply (architecture §6.1).
- **B2 Backend after the POC.** *Recommend the Python server with both stores on managed PostgreSQL
  before the first paying user; Supabase's auth or storage only if wanted, with the engines in a
  container beside it*, since its edge functions cannot run Python or the ephemeris binaries.
- **B3 Phones, after the POC.** *Recommend the installed web app first, then a Capacitor-style
  wrapper for the stores*; native shells would mean porting the WebGL renderer.
- **B4 Streaming.** *Recommend chunked responses on the current server for the conversation in the
  POC, and the Starlette / uvicorn step (`docs/modules/server.md` §1) when load needs it*; handlers
  keep their `(request) -> (status, body)` shape so either works.

### Tiers and payments (later work)

Proposed by the loop council for when billing comes (resolution §7, O11); not built in the POC.

- **T1 The daily loop is free for good**, with nothing in it sold and the same cap of 3 hands for
  every tier.
- **T2 Paid begins at the paths:** cross-module readings, the Da'at reading (its prompts stay free),
  the full write-up, the soul's history, the Homunculus's depth, memory and initiative, and the
  journal's content reading.
- **T3 Free plus one paid tier ($9.99 a month, $69.99 a year)**, a deep tier designed ($19.99,
  $129.99) and opened on evidence; names are the owner's.
- **T4 At most one unprompted offer a week**, none in a hand, onboarding, notifications, the journal,
  the soul's rise, the first session after a lapse, or the first reveal of Tiferet or Gevurah; the
  Homunculus raises it only when asked or on a tap.
- **T5 The exchange** drawn as a transmutation circle round the flask; the subscription as the lit
  athanor; the annual plan the default.
- **T6 A 14-day trial** with notice two days before renewal; the first path given free once.
- **T7 Web checkout first** into a store-independent entitlement table; in-app purchase with the
  store wrapper; model cost kept under a share of net revenue the owner sets.


# Internal explorer: the measured space as a 3-D scatterplot

Plan for the internal tool of the fourteenth statement (`docs/VISION.md`). Status, 2026-12-13:
**built under statement 14 (commit 3e158b4)**, recorded as built without claiming the owner's
approval (resolution E, under statement 21), and finished on 2026-12-13. What was built differs from
the phases below: the polar lines (`docs/design/polar-axes.md`) replaced the registry keys, and the
code is `modules/polar` (scorer, export, generated population, weekly print) and `tools/explorer`
(the page); `docs/modules/polar.md` describes both. The plan's `modules/explorer` layout (E1, E4, E5)
is retired. The print into real skies (E5) waits on P-20, put to the owner. Grounded at the time in
`docs/design/axes.md` (the inventory and the "Representation" brainstorm) and
`docs/design/dimensionality.md`.

## 0. What the owner asked for

"an internal model (such as a 3-axis scatterplot with additional keys for color (hue/gradient),
marker size, and marker shape … an internal tool we can interact with and click any given data,
plot trends, sort by birthdate/any given demographic filter and see how the total spread looks for
one or many people … we can later do a weekly print of that 3D scatterplot to use as the star
mapping for the skybox of the app, once we get enough users."

## 1. Findings that shape the plan

- 288 registered keys; 155 continuous, 18 circular, 15 ordinal, 57 categorical, 4 boolean. The
  psychological core is 97 measured keys.
- One 3-D view carries 7 dimensions at once (x, y, z, hue, size, shape, opacity); time is an 8th as
  trails. So the tool is built around choosing which 7 are on screen.
- The profile store already answers per-key and per-module questions (`uprofile query`, `series`,
  `export --as-of`). Missing: one wide table across modules, age at take, and a path from a point
  to its answers (possible through the take id `<module>-<session id>`).
- The store today holds test and synthetic subjects only.

## 2. Phases and files

*The phases as first planned. E2 and E3 were built in `tools/explorer` on the polar lines; E1 became
`modules/polar/table.py`; E4's fitted projection became the page's "fit to these people" view (a view
only, never the sky frame); E5's writer became `modules/polar/starmap.py` and the page's print button.
The files named under `modules/explorer` were never made.*

**E1. Wide table** (Sonnet)
- [NEW] `modules/explorer/table.py`, `cli.py`, `__main__.py`, `tests/`: `python3 -m explorer table
  --db … [--runner-db …] -o explorer.json`. One row per person per take date (the gather as of that
  date) and one row per person now; one column per registry key; plus age at take, each key's own
  `observed_at`, take ids, and (with `--runner-db`) the answers behind each take.
- [NEW] `modules/explorer/columns.py`: column metadata read from `axes.json` (type, range,
  direction, construct group, levels), so the page never repeats the registry.
- [MODIFY] `.github/workflows/ci.yml`: the explorer tests.

**E2. The explorer page** (Opus for the design, Sonnet for the build)
- [NEW] `tools/explorer/index.html`, `explorer.js`, `explorer.css`: a static page, opened from disk
  or served locally, that loads `explorer.json`. Plain WebGL, no libraries, like the renderer.
  - Any key on any channel, picked from lists grouped by construct; the lists offer only keys whose
    type fits the channel.
  - The seven presets of `axes.md` as one-click starts; presets saved to a file.
  - Filters and sorting on every `subject.*` field, birth date, age at take, and any key's range.
  - One person or many; point = person now, or point = person at a take date with trails in date
    order.
  - Click a point: every key's value, date, take, confidence and clarity, and the answers behind
    it.
  - Rotate, zoom, pan; axis labels and legends for hue, size and shape; export the view as PNG and
    the selection as CSV.
- [NEW] `tools/explorer/tests/` headless check (loads a fixture, clicks, filters).

**E3. Companion views** (Sonnet)
- [MODIFY] `tools/explorer/*`: parallel coordinates for more than 7 keys at once; scatter matrix of
  a chosen set; brushing shared with the 3-D view.

**E4. Projection of the whole space** (Opus)
- [NEW] `modules/explorer/project.py`: PCA of the psychological core to 3 axes with stored, fixed
  loadings; encoding of ordinal and categorical keys; missing values. The page shows the loadings
  of each axis. Meaningful only with many people; with few it is labelled as such by its own
  numbers (n, variance explained).

**E5. Weekly print to the skybox** (later; "once we get enough users")
- [NEW] `modules/explorer/print.py`: freeze the projected cloud into a dated star file (direction,
  magnitude, colour) on the fixed basis so stars keep their place week to week.
- [MODIFY] `modules/visualizer/maps/skybox.json`, `renderer/renderer.js`: a `sky.population`
  input drawn with or in place of the procedural star field.

## 3. Decisions, as built (resolution E, 2026-12-13)

Recorded as built under statement 14 (commit 3e158b4), without claiming the owner's approval. The
first recommendation of each is kept in brackets.

- **E-D1 Where it runs.** A static page on the owner's machine, reading a file the command line
  writes (`python3 -m polar table` or `synth`). (First: the same; the alternative was an operator
  page on the server, which needs sign-in and a host first.)
- **E-D2 What a point is by default.** One person now: each point is a person at the export's date,
  with the as-of slider and trails on request (trails are drawn for the people selected, and for
  everyone shown when that box is ticked). (First: one person now, with a switch to
  takes-with-trails.)
- **E-D3 Presets.** The seven polar groups, group 1 "Meeting people" first, plus the PAS's own axes
  as one extra view outside the frame. (First: the seven presets of `axes.md`, which the polar groups
  replaced.)
- **E-D4 Data until there are people.** A generated population (313 people, seed 786; every file and
  person marked "generated") kept apart from the real store; the page bundles a compact sample of 12
  generated people, made with seed 313. (First: a few hundred synthetic profiles.)
- **E-D5 Star magnitude and colour for the print.** Brightness is the overall lean (magnitude =
  lean) and colour comes from the MF line. (First: magnitude = `clarity.total`, colour =
  `aacs.continuum`, which the print does not read; other readers still read them.)
- **E-D6 Build order.** What is built (`modules/polar`, `tools/explorer`) is the explorer; the plan's
  `modules/explorer` layout is retired; the print into real skies (E5) waits on P-20. (First: E1 and
  E2 now; E3 and E4 after the owner has used E2; E5 with users.)
