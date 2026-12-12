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

# Daily practice: test navigation and saving, phone layout, daily loop, verified birth time

The third plan in this file (branch `claude/inspiring-babbage-4cqxng`). Status: **awaiting the
owner's approval; no code changed.** Research and design, by three Opus agents, is in
`docs/research/daily-practice/`:

- `exam-flow.md`: Back / Next, save-as-you-go, resume, the phone test screen (checked against a
  running server in headless Chromium).
- `progression.md`: lessons, the daily set, the daily sky, verified birth time, data model and API.
- `ux-audit.md` and `shots/`: the audit (WCAG 2.2 AA, touch, performance, platforms), 360 px
  wireframes of every screen, tokens and components.

## 0. What the owner asked for

1. Back and Forward buttons in the test.
2. A UI that works better on phones (a fuller mobile refactor comes later).
3. Each answer saved as the user goes, so a disconnect loses nothing.
4. Daily login: Duolingo-like progression, a few questions a day, with the Babylonian horoscope
   and the Jyotish breakdown to consult each day.
5. Entry of a birth-certificate-verified time, and Jyotish recalculated from it.

## 1. Findings that shape the plan

- Answers are already committed one by one (`runner.py:251-260`), but an answer given offline is
  lost without a message, and a 401 or failed state request deletes the only copy of the session
  id (`live.js:31`, `:63`, `:215`). No route lists a user's open sessions.
- The server refuses a second answer to an item (`runner.py:233-236`); the storage allows it.
- Going back is unsafe on the branching items (`pasqb.primd1-3`, `anima_animus.orientation`):
  answers to items that become hidden would still be scored (`pipeline.py:149-156`).
- Nothing is timed. The Wechsler form is entry of printed scores and must stay whole
  (`modules/pas/wechsler.py:77-79`).
- On phones the live app has no navigation at all below 980 px and scrolls sideways at 360 and
  320 px; 7-point scales wrap into two columns; focus is lost after every question.
- The instruments (about 382 items) cut into about 50 lessons at subscale ends. QCAE, SOI-R and
  RAADS-R already score complete subscales only. PASQ must be complete before `pasqb` / `pasqbs`.
- Consistency compares answers inside one session, so the course is one long-lived session.
- The profile's dasha keys are frozen at the day of birth entry and go stale within weeks
  (`descent/asof.py:40`).
- The birth row is overwritten on each submission: no history, no source of the time.
- Sign-in tokens last 30 days and are never renewed; no user time zone is stored.
- Daily content with a source today: the Babylonian sky of any date; the Jyotish running periods
  and Saturn status. No sourced text exists for transits or panchanga, and the 35 Babylonian
  omens are birth omens.

## 2. Phases and files

Each phase is one commit with its tests green. Phases 1 and 2 are items 1–3 of §0 and ship first.
Phases 3–6 are the daily model. Opus agents build in parallel on disjoint files once the contract
of each phase (the routes in the research reports) is fixed.

### Phase 1: answer changes, saving, resume (server)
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

### Phase 2: Back / Next and phone conformance (client)
- [MODIFY] `ui/prototype/js/live.js`: the runner rewritten: Back / Next, the local outbox with
  retry, resume on load, the save state ("Saved", "Saving…", "Offline · will sync"), focus to the
  question, re-sign-in that keeps the outbox.
- [MODIFY] `ui/prototype/live.html`: bottom tab bar under 600 px, compact rail to 959 px and on
  landscape phones, the top bar compacted, viewport meta, the `runner` class.
- [MODIFY] `ui/prototype/css/aero.css`: sticky practice bar with safe-area insets, `100dvh`,
  44 px targets, scales in one row or stacked in order, hover only where the device hovers, the
  contrast tokens (`--ink-3`, `--accent`, `--field-border`, HUD chip), nothing under 12 px.
- [MODIFY] `ui/prototype/index.html`, `js/app.js`: the same tab bar, focus and scale fixes in the
  static prototype.
- [MODIFY] `ui/prototype/js/soul.js`, `modules/visualizer/renderer/renderer.js`: pause when
  off-screen or hidden, a still under reduced motion, recovery from a lost WebGL context.
- [MODIFY] `modules/visualizer/astrofait/armillary.html`: viewport meta, pinch zoom, on-screen
  buttons for the letter toggles.
- [NEW] `server/tests/browser/exam_flow.js`, `server/tests/test_exam_flow_browser.py`: the
  headless checks (`exam-flow.md` §5.2; `ux-audit.md` §7.2 row 24), skipped without Playwright.
- [MODIFY] `docs/ui/frutiger-aero.md`.

### Phase 3: Today and the daily sky
- [NEW] `server/examrunner/migrations/0004_daily.sql`: account time zone, daily plan, sky cache,
  birth history and time source, push subscriptions (`progression.md` §6; numbered after 0003).
- [MODIFY] `server/examrunner/db.py`: the new tables in the export / import bundle.
- [NEW] `modules/babylonian/daily.py`: `sky_of_day` (the engine run for today's date).
- [NEW] `modules/jyotish/daily.py`; [MODIFY] `modules/descent/asof.py`: running periods for any
  date, which also fixes the stale period.
- [NEW] `server/examrunner/sky.py`, `server/examrunner/daily.py`: the two cards, cached per user
  per local day; "today" from the account's time zone.
- [MODIFY] `server/examrunner/app.py`, `oidc.py`: the Today and sky routes; token renewal on use.
- [NEW] `ui/prototype/js/live/{shell,today,sky}.js`; [MODIFY] `live.html`, `css/aero.css`: Today
  as the landing screen, the Sky tab, the five-tab navigation (Today · Path · Sky · Soul · You).
- [NEW] `server/tests/test_sky.py`, `test_daily.py`.

### Phase 4: verified birth time
- [MODIFY] `server/examrunner/app.py` (`put_birth`), `pipeline.py` (`birth()`), `birthtime.py`:
  the time's source on the birth record, each submission kept in the history, the sources count
  passed to ingest, the before / after of chart facts returned.
- [NEW] `ui/prototype/js/live/birth.js` (split from `live.js`): "How do you know the time?", the
  recalculation, the What changed table.
- [NEW] `server/tests/test_birth_time.py`.

### Phase 5: course, lessons, path, continuity
- [NEW] `modules/exams/lessons.json`; [MODIFY] `modules/exams/{loader,validate}.py` and tests:
  every subject item in exactly one lesson.
- [NEW] `server/examrunner/course.py`; [MODIFY] `runner.py`, `pipeline.py`, `daily.py`: one
  session per course, lessons as views onto it, the daily set (two lessons, one long-instrument
  track and one short), an instrument scored when it completes.
- [MODIFY] `modules/profile/uprofile/{store,export}.py`,
  `modules/visualizer/schema/profile.schema.json`: the `provisional` observation role (decision
  P1).
- [NEW] `ui/prototype/js/live/{practice,controls,path,soul-sheet}.js`; [MODIFY] `css/aero.css`.
- [NEW] `server/tests/test_course.py`.

### Phase 6: install and reminders
- [NEW] `ui/prototype/manifest.webmanifest`, `sw.js`, `icons/`; [MODIFY] `app.py` to serve them.
- [NEW] `server/examrunner/push.py`; [MODIFY] `__main__.py`, `config.py`: an opt-in daily
  reminder by Web Push (PyJWT and `cryptography` are already pinned), and a calendar `.ics`.

### Phase 7: docs and housekeeping
- [NEW] `docs/modules/daily.md`; [MODIFY] `docs/modules/{server,exams,jyotish,babylonian,profile}.md`,
  `docs/ARCHITECTURE.md`, `TODO.md`; rerun `python3 -m consistency build` if doc lines move.

## 3. Decisions for the owner (recommendation first)

The full lists are in the reports (`exam-flow.md` §6, `progression.md` §8, `ux-audit.md` §8).
Those that change what is built:

- **P1 Partial instruments.** Complete subscales give provisional profile values, replaced when
  the instrument is final; PASQ gives none until complete. The alternative: nothing reaches the
  profile until an instrument is finished.
- **P2 Answers after Finish.** Locked. The alternative, reopening, changes how the pipeline
  stores takes.
- **P3 Answers hidden by a branch change.** Kept, not scored, left out of the export.
- **P4 Daily Jyotish content.** Running periods with dates and Saturn status, with the existing
  timing insight texts; transits and panchanga as facts only, with no interpretation until a
  sourced text is ruled in.
- **P5 Babylonian omens on the daily card.** Not shown: they are birth omens. The card shows the
  day's sky.
- **P6 Continuity marker.** Week dots, not a streak counter that drops to zero. The alternative:
  a streak with grace days.
- **P7 Size of the daily set.** Two lessons, with "Another 5" offered after it; the person may
  also pick any unlocked instrument.
- **P8 Certificate time.** Ask only how the time is known; store no scan. Default precision
  5 minutes.
- **P9 Phone back gesture.** One history entry per question in daily sessions, so the system
  Back goes to the previous question.
- **P10 Guests.** Offer linking a guest account to Google or Apple, since a guest's only key is
  a token.
- **P11 Reminders.** Opt-in, by Web Push (on an iPhone, the installed app only) and `.ics`.
