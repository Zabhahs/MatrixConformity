# Babylonian sky backup: engine support and the armillary modification (study)

Repository: `/home/user/MatrixConformity`, branch `claude/sleepy-euler-ojozya`. No tracked file was
changed (`git status --short` is empty after the work). Everything was built and run under
`/tmp/claude-0/s/367308345312/scratchpad/astro/`.

## 0. Summary

- **Swiss Ephemeris 2.10.03 (in `modules/astrofait`) has seven Babylonian sidereal modes** (ids 9-14, 38).
  At 1990 they lie between 23.40° (Kugler 1) and 25.65° (Kugler 3); Huber, Mercier (eta Psc),
  Aldebaran 15 Tau and Britton lie within 0.22° of each other (24.39-24.62°). At 323 BCE they give
  -8.7° to -6.5°, so the vernal point then sat at about 8° of the Hired Man, as in System B.
- **Present and working:** `swe_rise_trans`, `swe_lun_eclipse_when/how`,
  `swe_sol_eclipse_when_glob/loc`, `swe_fixstar2_ut`, `swe_pheno_ut`. **Missing:** `swehel.cpp`.
  `swe_heliacal_ut`, `swe_heliacal_pheno_ut` and `swe_vis_limit_mag` are declared in `swephexp.h:681-686`
  but have no code, and linking a call fails with `undefined reference to 'swe_heliacal_ut'`.
- **`sefstars.txt` has no Babylonian names**: no "Babylon", "Normal" or "ziqpu". 31 of the 32 Normal
  Stars can be found by Bayer designation (`,etPsc`, `,alSco` and so on). **theta Cnc is missing**: it is
  magnitude 5.35, and the file stops at magnitude 5.
- **Ephemeris range:** `sepl_18`/`semo_18`/`seas_18` cover 1800-2400 CE, so every modern birth is
  covered. Before 1800 (for example 323 BCE) the library silently falls back to Moshier, with a warning
  that `seplm06.se1` is not found.
- **Astrolog 7.80 has no Babylonian features.** `-s` takes either a degree offset added to
  Fagan/Bradley or one of ten names (`data.cpp:411-415`, none Babylonian). `-s 0.006659` reproduces
  SE's Babylonian/Huber exactly; the offset holds to 1e-5° over 1900-2030. Useful switches:
  `-YXe` (ecliptic-up sphere), `-YRZ 1 1 1 1` with `-XC` (drop horizon, prime vertical, meridian and
  houses), and `-XU -YRU0 "<list>"` (draw a chosen star list; the Normal Stars come out as 31 star spots
  in the wireframe).
- **`dw2json.py` works on a Babylonian chart with a time and place**: errors ≤ 0.021°. It degrades
  or crashes in three cases:
  - Without an Asc marker the ecliptic fit falls back to bodies that have latitude (Sun reads β -0.94°).
  - Without the White horizon it raises `IndexError` at line 101.
  - Star spots are treated as glyph runs.
- **A direct generator (route (c)) is required for date-only charts and is cleaner for every case.**
  A 143-line prototype (`babsphere.py`) builds the sphere JSON straight from Swiss Ephemeris output. In
  the time-and-place case it agrees with Astrolog's wireframe to ≤ 0.025°.
- **A patched scratch copy of `armillary.html`** (42 changed lines) renders all three Babylonian
  frames (full, place-only, date-only) in headless Chrome. It still renders the Jyotish sample
  unchanged.

## 1. Swiss Ephemeris in `modules/astrofait`

### 1.1 Babylonian sidereal modes

Commands (the sources were copied the way `modules/jyotish/build.sh` does):

```
S=/tmp/claude-0/s/367308345312/scratchpad/astro
mkdir -p $S/swe && cp modules/astrofait/swe*.cpp modules/astrofait/swe*.h $S/swe/ \
  && cp modules/jyotish/stub/astrolog.h $S/swe/
cd $S/swe && g++ -O -w -fpermissive -I. -o ../aya ../src/aya.cpp swecl.cpp swedate.cpp swehouse.cpp \
  swejpl.cpp swemmoon.cpp swemplan.cpp sweph.cpp swephlib.cpp -lm -ldl     # 5.9 s
../aya /home/user/MatrixConformity/modules/astrofait
```

Output (`swe_get_ayanamsa_ex_ut`; the -322 date is 11 June 323 BCE Julian, the death of Alexander):

| id | `swephexp.h` name | SE name | J2000 | 1990-01-01 20:00 UT | -322-06-11 | minus Lahiri (1990) | t0 / value (`sweph.h`) |
|---|---|---|---|---|---|---|---|
| 9 | `SE_SIDM_BABYL_KUGLER1` | Babylonian/Kugler 1 | 23.529770 | 23.397273 | 351.265493 (= -8.73) | -0.3235 | 1684532.5, -5.66667 (:453) |
| 10 | `SE_SIDM_BABYL_KUGLER2` | Babylonian/Kugler 2 | 24.929770 | 24.797273 | 352.665493 (= -7.33) | +1.0765 | -4.26667 (:454) |
| 11 | `SE_SIDM_BABYL_KUGLER3` | Babylonian/Kugler 3 | 25.779770 | 25.647273 | 353.515493 (= -6.48) | +1.9265 | -3.41667 (:455) |
| 12 | `SE_SIDM_BABYL_HUBER` | Babylonian/Huber | 24.729770 | 24.597273 | 352.465493 (= -7.53) | +0.8765 | -4.46667 (:461) |
| 13 | `SE_SIDM_BABYL_ETPSC` | Babylonian/Eta Piscium (Mercier) | 24.518658 | 24.386161 | 352.254380 (= -7.75) | +0.6654 | 1673941, -5.079167 (:464) |
| 14 | `SE_SIDM_ALDEBARAN_15TAU` | Babylonian/Aldebaran = 15 Tau | 24.755054 | 24.622557 | 352.490777 (= -7.51) | +0.9018 | -4.44138598 (:467) |
| 38 | `SE_SIDM_BABYL_BRITTON` | Babylonian/Britton (2010) | 24.611883 | 24.479386 | 352.347609 (= -7.65) | +0.7587 | 1721057.5, -3.2 (:552) |
| 15 | `SE_SIDM_HIPPARCHOS` (Greek, for reference) | Hipparchos | 20.243918 | 20.111421 | 347.979640 | -3.6093 | |
| 0 | `SE_SIDM_FAGAN_BRADLEY` | Fagan/Bradley | 24.736430 | 24.603932 | 352.472498 | +0.8832 | |
| 1 | `SE_SIDM_LAHIRI` (engine today) | Lahiri | 23.853222 | 23.720724 | 351.589292 | 0 | |

`sweph.h:450` notes that modes 9-11 and 12 had wrong initial values before 14 Sept 2018. This copy
(2.10.03) has the corrected values.

### 1.2 Functions

| Function | Status | Where |
|---|---|---|
| `swe_heliacal_ut`, `swe_heliacal_pheno_ut`, `swe_vis_limit_mag`, `swe_heliacal_angle` | **declared only**; `swehel.cpp` is absent. Link test `src/hel.cpp`: `undefined reference to 'swe_heliacal_ut'` | `swephexp.h:681-686` |
| `swe_rise_trans` (and `_true_hor`) | present, works | `swecl.cpp:4359` |
| `swe_lun_eclipse_when`, `swe_lun_eclipse_how`, `swe_lun_eclipse_when_loc` | present, work | `swecl.cpp:3383`, `:3195` |
| `swe_sol_eclipse_when_glob`, `swe_sol_eclipse_when_loc` | present, work | `swecl.cpp:1188`, `:2022` |
| `swe_fixstar2`, `swe_fixstar2_ut`, `swe_fixstar2_mag` | present, work with `,<bayer>` lookups | `sweph.cpp:6821`, `:6881` |
| `swe_pheno_ut` (phase, illumination) | present | `swecl.cpp:4119` |

Heliacal events (first and last visibility of planets, first lunar crescent, the "Lunar Six") are
central to Babylonian practice. There are two ways to get them:

- **Add upstream `swehel.c` (SE 2.10.03), renamed to `.cpp`.** It uses only the exported API and
  `swephlib`. About half a day, plus a license check: it is under the same Swiss Ephemeris license
  as the files already in the repo.
- **Write our own arcus-visionis rule** (Schoch/Neugebauer style). About 2-3 days.

### 1.3 `sefstars.txt` (1,602 lines)

`grep -n -i "babylon\|normal\|ziqpu"` finds nothing. Eta Piscium is listed as `Al Pherg ,etPsc`
(line 1199) and Alcyone as `Alcyone ,etTau` (line 1385). Of the 32 Normal Stars (Sachs' list), 31
exist under their Bayer designations. Two of them have suffixes: `al-2Lib` and `be-1Sco`.
`thCnc` (theta Cancri) is missing because the file holds stars brighter than magnitude 5. A Normal
Star layer therefore needs either a project star file (a copy of `sefstars.txt` plus one record from
SIMBAD) or a hard-coded fallback for theta Cnc. There are no ziqpu-star entries. ziqpu stars are
defined by culmination, are off the ecliptic and are not standard star catalogue names, so they
would be a separate table keyed by Bayer id.

### 1.4 Ephemeris range (`src/range.cpp`)

```
 -322-06-11 Moon    flag MOSEPH ... SwissEph file 'seplm06.se1' not found ... using Moshier eph.
 1799-12-31 Moon    flag MOSEPH ... 'sepl_12.se1' not found
 1800-01-01 Moon    flag SWIEPH
 2030-12-31 Moon    flag SWIEPH
 2400-01-02 Moon    flag SWIEPH
```

All modern births (1900-2030) are on the `.se1` files. Ancient dates (an Alexander-era
demonstration chart) fall back to the Moshier formulas. `jyotish.py:70`
(`assert pos["Moon"][3] & 2`) would reject them.

## 2. Astrolog 7.80 and Babylonian charts

### 2.1 Babylonian support

- **`-s`.** `astrolog.cpp:2396-2401` parses `-s` through `RParseSz(pmOffset)`, which checks the
  name table `rgZodiacOffset` (`data.cpp:411-415`): Fagan-Bradley, Lahiri, Deluce, Raman, Usha-Shasi,
  Krishnamurti, Djwhal Khul, Yukteshwar, J.N. Bhasin, Galactic Center. **No Babylonian name;
  `-s Babylon` is not accepted.**
- **How sidereal works.** SE runs in Fagan/Bradley mode (`calc.cpp:2541`,
  `swe_set_sid_mode(!us.fSidereal2 ? SE_SIDM_FAGAN_BRADLEY : SE_SIDBIT_SSY_PLANE ...)`), and the
  offset is added (`calc.cpp:2651`). The offsets that reproduce each SE mode (`src/offs.cpp`; the
  offset is FB minus the mode):

  | mode | 1900 | 1950 | 1990 | 2030 |
  |---|---|---|---|---|
  | Kugler 1 | +1.206650 | +1.206655 | +1.206659 | +1.206663 |
  | Kugler 3 | -1.043350 | | -1.043341 | -1.043337 |
  | **Huber** | +0.006650 | +0.006655 | **+0.006659** | +0.006663 |
  | eta Psc | +0.217762 | | +0.217771 | +0.217776 |
  | Ald 15 Tau | -0.018634 | | -0.018625 | -0.018621 |
  | Britton | +0.124539 | | +0.124546 | +0.124550 |
  | Lahiri | +0.883208 | | +0.883208 | +0.883208 (equals Astrolog's own table value) |

- **Other Babylonian traces.** The only "Chaldean" item is Chaldean decans (`ddChaldea`,
  `astrolog.h:937`), which is a Hellenistic rulership scheme.
- **Stars and constellations.** `-XF` draws the modern constellations. `-U` adds Astrolog's 50
  built-in stars. `-XU` draws every star in `sefstars.txt`. `-YRU0 "<list>"` restricts the extra stars
  to a list (`calc.cpp:2973-2977`, separators `,` and `;`). `-YU <obj> <name>` re-points a star object
  to a `sefstars.txt` entry.
- **Sphere framing.** `-YXe` aligns the sphere to the ecliptic (`xscreen.cpp:1983`, used in
  `WireSphereLocal` `xdevice.cpp:2241-2247`). `-YRZ 1 1 1 1` sets all four angle restrictions, so
  `fNoHorizon` is true (`xdevice.cpp:2310`). `-XC` (`gs.fHouseExtra`) drops the 3D houses and, with
  them, the horizon (`xdevice.cpp:2328`).

### 2.2 Renders (headless build exactly as `render.sh` does)

```
bash modules/visualizer/astrofait/render.sh - $S/aw      # builds $S/aw/build/astrolog, all renders ok, 6.8 s
cd $S/aw/build
CH="-qa 1 1 1990 12:00 8W 122.3W 47.6N -s 0.006659 -c 14"; B7="-R0 Sun Moon Mercury Venus Mars Jupiter Saturn"
./astrolog $CH $B7 Ascendant Midheaven
```

Text chart (Huber frame):
`Sun 16Sag33, Moon 13Aqu10 (+1:51), Merc 0Cap57 R, Venu 11Cap34 R, Mars 15Sco38, Jupi 10Gem30 R, Satu 21Sag05, Asce 23Pis36, Midh 13Sag35`.
This is identical to my SE program with mode 12 (section 4).

| Output (in `$S/bab/`) | Switches | Result |
|---|---|---|
| `bab_asc.dw` | `$CH $B7 Ascendant Midheaven -XX -X3` | 9,685 segments |
| `bab_7.dw` | `$CH $B7 -XX -X3` (Babylonian: no Asc) | 9,618 segments |
| `bab_sphere.png` | `$CH $B7 -XX -X -Xbw -Xw 800 800` | ok |
| `bab_sphere_out.png`, `bab_sphere_constel.png` | `-XX0`, `-XX -XF` | ok |
| `bab_normalstars.dw/.png` | `$CH $B7 -XU -YRU0 "etPsc;beAri;...;deCap" -XX -X3` | 9,711 segments: 93 more, 31 stars × 3-segment `WireSpot`, colour `GrayN <brightness>`. Stars are too faint to see in the bitmap. |
| `do_plain` | `-qa 1 1 1990 12:00 0 0E 0N ...` (date-only placeholder) | 9,618 segments; horizon, meridian and houses of a fictitious place |
| `do_nohz` | + `-YRZ 1 1 1 1` | 8,500; prime vertical and direction letters gone, horizon and houses still drawn |
| `do_nohz_nohouse` | + `-XC` | 3,964; only the zodiac, sign labels and bodies |
| `do_ecl.png` | + `-YXe` | ecliptic as the equator of the picture, no horizon, no houses |

`-qd 1 1 1990` ("noon on date") silently takes the default zone and location from `astrolog.as:6-8`
(8W, Seattle). A date-only chart through Astrolog would therefore inherit Seattle unless a
placeholder place is passed explicitly.

### 2.3 `dw2json.py` on these wireframes

```
python3 dw2json.py bab_asc.dw bab_asc.json --lat 47.6 --objects Sun Moon Mercury Venus Mars Jupiter Saturn Asc MC \
   --lon Sun=256.5568 Moon=313.1715 Mercury=270.9663 Venus=281.5789 Mars=225.6374 Jupiter=70.5067 Saturn=261.0997 Asc=353.6118
```

| Case | Result |
|---|---|
| time+place, Asc and MC drawn | works. asc azimuth 79.38, yaw -10.62; errors -0.010..+0.021°; Sun β +0.00, Moon +1.87, Venus +1.99 |
| time+place, 7 bodies only | runs, but **the ecliptic fit is tilted**: with only one on-ecliptic body (Sun), `dw2json.py:203-207` falls back to all bodies and fits from Moon+Mars. The Sun then reads β **-0.94°** and longitude errors reach 0.037°. Yaw 0, asc_azimuth null. |
| date-only placeholder | same tilt (Sun β -0.75) |
| `-YRZ 1 1 1 1` | `note: direction label runs: 0 (expected 6)` |
| `-YRZ ... -XC` / `-YXe` | **crash**: `dw2json.py:101 zr = sorted(... if s[0] == "White")[150]`, `IndexError` (no White horizon) |
| `-XU -YRU0` stars | no error; the 31 star spots become 62 spurious "glyph runs" and are lost |

### 2.4 What the converter and page assume, and what a date-only chart means

A date-only Babylonian chart has no horizon, meridian, houses, ascendant or MC. The sky frame
(which half of the sphere is up, and the rotation about the pole) depends on time and place. What
remains well defined is the ecliptic with the planets at their longitudes and latitudes, the
equator and poles in ecliptic coordinates (from the obliquity), and the stars. Astrolog can only
draw it for a fictitious time and place: `-YXe` makes it ecliptic-up, but the turn about the ecliptic
pole is still set by the fake MC (`cp0.lonMC` in `WireSphereLocal`).

The prototype assumes:

- the White horizon is first in the file (`dw2json.py:101`);
- an Asc marker sets the yaw (`:165-176`, `armillary.html:149`, which hard-codes `354.4883` and
  "Lagna (Meena)");
- Asc, Sun or nodes give the ecliptic fit (`:203`);
- there are 24 house labels and 6 direction labels (`:280-291`);
- the pole comes from the latitude in the horizon frame (`:316-321`);
- everything with y < 0 is below the horizon and dimmed (`armillary.html:76,84,187,200,211`);
- the ground is the dusk blue of a day birth (`:173`);
- the HUD names the 1990 Lahiri chart (`:221-222`).

**Conclusion:** use route (c) for Babylonian (and for every date-only chart). Keep Astrolog as the
oracle.

## 3. The armillary modification (proposal)

### 3.1 Pipeline

1. **Engine driver.** Add a `bab` command to `modules/jyotish/drv.cpp`, or a sibling driver. It
   prints JSON for the 7 bodies with lon, lat and speed, and the lon at both ends of the birth window.
   It also prints the obliquity, the ayanamsa, the Normal Stars (`swe_fixstar2_ut`), the Moon's
   illumination, the previous and next eclipses and, when a place is given, RAMC, Asc and MC. The
   prototype is `src/babdrv.cpp` (46 lines).
2. **Generator `babsphere.py`.** Builds the sphere JSON from the driver output (prototype,
   143 lines). It computes the ecliptic basis `{pole, lon0, lon90}` for the frame, then all geometry
   from it, using the page's own `eclPoint` formula.

   | `frame_known` | When | Basis |
   |---|---|---|
   | `full` | date, time and place | the true horizon frame from the RAMC and latitude. Formula as `jyotish.py:35-44`, mapped to x = -cos(alt)cos(az), y = sin(alt), z = -cos(alt)sin(az). **No yaw**: no lagna in this tradition, so compass directions stay true. |
   | `place` | date and place, no time | horizon frame at a conventional local noon. The page runs the diurnal turn continuously, which shows that the hour is not known. |
   | `date` | date only | **ecliptic-up**: ecliptic north pole = +y; the Sun's longitude at the east point (-z), where the lagna glow sat, behind the soul. No horizon. |

   Groups: `zodiac` (1° segments with sign tags, 5/10° ticks, ±12° boundary ticks), `equator`,
   `path_anu_enlil` and `path_anu_ea` (declination ±17°, small circles built from the celestial
   pole), and `horizon` and `spokes` only when a place is known.
3. **Page.** A tradition mode in `armillary.html`, below.

### 3.2 New JSON fields (the prototype emits all of these)

```
tradition      "babylonian" | "jyotish" (absent = jyotish)
frame_known    "full" | "place" | "date"
sid_mode, ayanamsa_deg                       12, 24.5973
objects[]      + god ("Šamaš"...), lon, lat, sign, deg_in_sign, sign_uncertain (window crosses a boundary)
moon_range     {lon_lo, lon_hi, signs:[9,10], arc:[[x,y,z] x49]}   (null when the time is known)
normal_stars[] {id:"alSco", name:"Antares,alSco", gloss:"Breast of the Scorpion", lon, lat, mag, pos} | {id:"thCnc", missing:true}
paths          {enlil:[17,90], anu:[-17,17], ea:[-90,-17], approximate:true}
sign_names[]   {akk:"LÚ.ḪUN.GÁ", gloss:"Hired Man"} x12
celestial_pole null in the "date" frame (the page's diurnal turn then does nothing); celestial_pole_vec always
place          {lat, lon, asc, mc, ramc}     only when known
```

The existing fields (`vertices`, `groups`, `objects[].pos`, `ecliptic`, `labels`,
`align_yaw_deg`, `colours`) are kept, so the page needs no new loader.

### 3.3 `armillary.html` change list (line numbers of the tracked file)

| Line(s) | Now | Change |
|---|---|---|
| 5, 19-23 | title and comment: Astrolog sphere, Jyotish | mention traditions and the `n`/`p` keys |
| 25 | `SRC` default | unchanged; `?src=` already selects the file |
| 27-28 | `SIGN_HEX`, Sanskrit `SIGN_NAME` | add `AKK_SIGN` (or read `data.sign_names`); optional tradition palette |
| 29-39 | `GRAHA` with Sanskrit names | add `GOD` = Šamaš, Sîn, Nabû, Ištar, Nergal, Marduk, Ninurta. Optional second line with the logograms used in the horoscopes (MUL.BABBAR, Dele-bat, GU4.UD, GENNA, AN) |
| 44 | `state` | add `stars`, `paths` toggles |
| 76, 84 | shaders dim `aPos.y < 0` | keep, but drive `uDim` = 1.0 when `frame_known == "date"` (y < 0 is then ecliptic south, not below ground) |
| 112-115, 124 | `styles` has no entry for unknown groups; `hex(...styles[g.name])` throws on `equator`/`path_*` | add styles for `equator`, `path_anu_enlil`, `path_anu_ea` and a default |
| 130-133 | 27 nakshatra ticks, ±8° band | ticks only if not Babylonian; band edges kept (the Moon's path) |
| 134 (after) | | build `lineSets.moonRange` from `moon_range.arc` |
| 148-150 | Asc glow with hard-coded `354.4883` and "Lagna (Meena)"; MC | skip both in Babylonian mode. Fix the hard-coded longitude for Jyotish too (use `longitude_check` or a new `lagna_lon`) |
| 151-155 | graha discs and labels | label with `GOD[name]`, adding " ?" when `sign_uncertain` |
| 157 | Sanskrit sign labels | `AKK_SIGN[k]` |
| 158 | direction labels | only present when a horizon exists (generator omits them in `date`) |
| 159 (before) | | Normal Stars as small points from `normal_stars`, labels toggled by `n` |
| 172-173 | dusk-blue ground (day birth) | night ground in `date` frame; day/night from Sun altitude when known |
| 180-181 | diurnal turn about `celestial_pole` | auto-on for `place`; no-op for `date` (pole null) |
| 187, 200, 211 | `uDim` 0.35, label `below` test | conditional on `frame_known` |
| 189-191 | draw order | prepend `equator`, `path_*`; draw `moonRange` |
| 220-222 | HUD hard-codes the 1990 Lahiri chart and lagna yaw | build from `data.source`, `frame_known`, `sid_mode` |
| 226-228 | keys | `n` Normal Star labels, `p` Paths |
| 239-240 | after `fetch` | set `BAB = data.tradition === "babylonian"`, `FRAME = data.frame_known` |

This is implemented in `$S/page/armillary_bab.html` (diff: `$S/page/armillary_bab.diff`, 42 changed
lines). Screenshots, taken with headless Chrome (`google-chrome --headless=new --use-angle=swiftshader
--enable-unsafe-swiftshader --virtual-time-budget=4000`, page served on 127.0.0.1):

- `shot_date.png`: an ecliptic ring with the Akkadian signs and the gods. Šamaš is behind the soul, Sîn
  is shown with "?" and the Moon's 28° arc.
- `shot_place.png`: the noon frame, turning.
- `shot_full.png`: the true horizon. N, E, S and W are true compass directions; Šamaš is 19.4° up in
  the south.
- `shot_jyotish_regression.png`: `sphere.sample.json` looks as before.

Problem seen: with 31 star labels the screen is crowded. Default the labels to hover-only, or to
magnitude < 2.

### 3.4 `dw2json.py` change list (if Astrolog stays a source or an oracle for Babylonian)

| Line(s) | Change |
|---|---|
| 35-36, 274-277 | `--tradition`: sign names from a table (Akkadian or Sanskrit) |
| 101 | radius from the median norm of all on-sphere endpoints (or of the first DkBlue run), not from the White horizon. Fixes the `-XC`/`-YXe` crash |
| 116-124 | horizon, spokes and prime vertical optional; already tolerated, but the phase logic should not assume White first |
| 125-149 | detect `WireSpot` triples (3 orthogonal segments of length 2 around one centre, colour `GrayN n`) as `stars` with brightness; names come from a `--stars` list in the same order as the file |
| 157-176 | Babylonian: never align to Asc (`--no-align` implied) |
| 195-238 | **fit the ecliptic from the zodiac circle itself.** `WireChartSphere` draws the ecliptic first in the DkBlue group, starting at lon 0 of the chart's own zodiac (`xdevice.cpp:2436-2455`). The main-line endpoints give lon0 (i = 0) and lon90 (i = 90) exactly, with no `--lon` and no Asc. Keep `--lon` only as the check |
| 280-291 | house and direction labels optional, without notes in Babylonian mode |
| 298-313 | write `tradition`, `frame_known`, `stars` |
| 316-321 | in an `-YXe` frame the celestial pole is the ecliptic point (90 - aya, 90 - eps), not the latitude formula |

`render.sh:25-26,44,56-59` (the Lahiri chart, the nodes in `GRAHAS`, hard-coded longitudes) would
gain a Babylonian variant with `-s 0.006659` and no nodes.

### 3.5 Effort

| Item | Estimate |
|---|---|
| Driver `bab` mode and Python wrapper (window logic: local day / UTC+14..UTC-12), tests with stub fixtures like `modules/jyotish/stub` | 1.5-2 days |
| `babsphere.py` productionised (prototype exists), tests: generator vs Astrolog wireframe ≤ 0.03° | 1 day |
| `armillary.html` tradition mode (prototype exists), label de-cluttering, palette | 1 day |
| `dw2json.py` fixes in 3.4 | 0.5-1 day |
| Heliacal: add upstream `swehel.c` (0.5 d) or own arcus visionis (2-3 d) | 0.5-3 days |
| theta Cnc record and Normal Star names (Akkadian forms from Hunger & Pingree / Jones) | 0.5 day plus research |
| **Total** | **about 5-8 days** |

## 4. Feasibility: the example birth 1990-01-01 12:00 PST, 47.6N 122.3W

```
cd $S && ./babyl /home/user/MatrixConformity/modules/astrofait 12 1990 1 1 20 47.6 -122.3 -8   # out_babyl_huber.txt
```

### 4.1 Positions (Babylonian/Huber, ayanamsa 24.5973; all SWIEPH)

| Body | God | Position | Sign | lon | lat |
|---|---|---|---|---|---|
| Sun | Šamaš | 16°33' | PA.BIL.SAG | 256.5568 | 0.000 |
| Moon | Sîn | 13°10' | GU "Great One" | 313.1715 | +1.858 |
| Mercury | Nabû | 0°57' R | SUḪUR.MÁŠ "Goat-fish" | 270.9663 | +0.735 |
| Venus | Ištar | 11°34' R | SUḪUR.MÁŠ | 281.5789 | +1.983 |
| Mars | Nergal | 15°38' | GÍR.TAB "Scorpion" | 225.6374 | -0.037 |
| Jupiter | Marduk | 10°30' R | MAŠ.TAB.BA "Twins" | 70.5067 | -0.116 |
| Saturn | Ninurta | 21°05' | PA.BIL.SAG | 261.0997 | +0.293 |

Sensitivity to the choice of Babylonian ayanamsa (`out_mode*.txt`):

- Mercury is 0°45'-2°09' Cap under every mode except **Kugler 3, which puts it at 29°54' Sgr**.
- All other bodies keep their sign under all seven modes.
- Lahiri reproduces the documented engine values (Sun 17Sag26 ... Saturn 21Sag58), which validates
  the setup.

### 4.2 Moon over the day (time unknown)

- **Place known**, local civil day 08:00 UT to 08:00 UT: the Moon runs **6°25' to 19°57' GU**.
  One sign; no other body changes sign.
- **Date only**, the civil date anywhere on Earth, 1989-12-31 10:00 UT to 1990-01-02 12:00 UT (50 h):
  the Moon runs **24°11' SUḪUR.MÁŠ to 22°14' GU**, entering GU at **1989-12-31 20:29 UT**. The Moon's
  sign is therefore **ambiguous: Goat-fish or Great One**. It is GU for any time zone east of
  UTC+3:31 only before 20:29 UT on the 31st. No other body changes sign.

### 4.3 Lunar phase and eclipses

- **Phase:** elongation 56.6° (waxing), illuminated fraction 0.226 (Astrolog's telescope chart also
  says 23 %).
- **New moons:** previous conjunction 1989-12-28 03:20 UT, Moon age 4.69 d; next 1990-01-26 19:20 UT.
- **Eclipses:**

  | Eclipse | Maximum | Type | Moon's position |
  |---|---|---|---|
  | Previous lunar | 1989-08-17 03:08 UT | total, umbral magnitude 1.599 | 29°37' SUḪUR.MÁŠ |
  | **Next lunar** | **1990-02-09 19:11 UT** | total, umbral magnitude 1.075 | 26°08' ALLA "Crab" |
  | Previous solar (global) | 1989-08-31 | partial | |
  | Next solar (global) | 1990-01-26 19:30 UT | annular | |

- **At Seattle:** sunrise 15:57 UT, upper transit 20:13 UT, sunset 00:29 UT; Sun altitude 19.41° at
  the birth (a day birth). Moonrise 18:30 UT, moonset 05:58 UT.

### 4.4 Normal Stars in the Huber frame, 1990-01-01 20:00 UT

| # | Star | Gloss | Position | lon | lat |
|---|---|---|---|---|---|
| 1 | eta Psc | Cord of the Fishes | 2°05' LÚ.ḪUN.GÁ | 2.0839 | +5.38 |
| 2 | beta Ari | Front of the Hired Man | 9°14' LÚ.ḪUN.GÁ | 9.2386 | +8.49 |
| 3 | alpha Ari | Rear of the Hired Man | 12°55' LÚ.ḪUN.GÁ | 12.9312 | +9.97 |
| 4 | eta Tau | Bristle | 5°15' MUL | 35.2631 | +4.05 |
| 5 | alpha Tau | Jaw of the Bull | 15°03' MUL | 45.0604 | -5.47 |
| 6 | beta Tau | Northern horn | 27°50' MUL | 57.8468 | +5.38 |
| 7 | zeta Tau | Southern horn | 0°03' MAŠ | 60.0565 | -2.20 |
| 8 | eta Gem | Front of the Twins' feet | 8°42' MAŠ | 68.7084 | -0.89 |
| 9 | mu Gem | Rear of the Twins' feet | 10°34' MAŠ | 70.5738 | -0.82 |
| 10 | gamma Gem | near the Shepherd | 14°22' MAŠ | 74.3768 | -6.74 |
| 11 | alpha Gem | Front Twin | 25°30' MAŠ | 85.5127 | +10.10 |
| 12 | beta Gem | Rear Twin | 28°29' MAŠ | 88.4893 | +6.68 |
| 13 | eta Cnc | Front of the Crab, north | 10°40' ALLA | 100.6794 | +1.57 |
| 14 | **theta Cnc** | Front of the Crab, south | **not in sefstars.txt** | | |
| 15 | gamma Cnc | Rear of the Crab, north | 12°48' ALLA | 102.8102 | +3.19 |
| 16 | delta Cnc | Rear of the Crab, south | 13°59' ALLA | 103.9934 | +0.08 |
| 17 | epsilon Leo | Head of the Lion | 25°58' ALLA | 115.9757 | +9.71 |
| 18 | alpha Leo | The King | 5°05' UR.GU.LA | 125.1000 | +0.46 |
| 19 | rho Leo | 4 cubits behind the King | 11°39' UR.GU.LA | 131.6586 | +0.15 |
| 20 | theta Leo | Rump of the Lion | 18°41' UR.GU.LA | 138.6920 | +9.67 |
| 21 | beta Vir | in front of the Furrow | 2°25' AB.SÍN | 152.4298 | +0.69 |
| 22 | gamma Vir | | 15°24' AB.SÍN | 165.4095 | +2.79 |
| 23 | alpha Vir | Bright star of the Furrow | 29°06' AB.SÍN | 179.1066 | -2.05 |
| 24 | alpha-2 Lib | Southern Scales | 20°20' ZI.BA.AN.NA | 200.3460 | +0.33 |
| 25 | beta Lib | Northern Scales | 24°38' ZI.BA.AN.NA | 204.6346 | +8.50 |
| 26 | delta Sco | Scorpion's head, middle | 7°49' GÍR.TAB | 217.8331 | -1.99 |
| 27 | beta-1 Sco | Scorpion's head, upper | 8°27' GÍR.TAB | 218.4518 | +1.01 |
| 28 | alpha Sco | Breast of the Scorpion | 15°01' GÍR.TAB | 225.0238 | -4.57 |
| 29 | theta Oph | | 26°39' GÍR.TAB | 236.6558 | -1.84 |
| 30 | beta Cap | Horn of the Goat-fish | 9°18' SUḪUR.MÁŠ | 279.3083 | +4.59 |
| 31 | gamma Cap | Front of the Goat-fish | 27°03' SUḪUR.MÁŠ | 297.0522 | -2.56 |
| 32 | delta Cap | Rear of the Goat-fish | 28°48' SUḪUR.MÁŠ | 298.8041 | -2.60 |

The glosses are working English renderings; the Akkadian forms still need sourcing. Two
Diaries-style passages can be computed from these numbers:

- **Jupiter and mu Gem:** Jupiter is 0.07° behind mu Gem in longitude and 0.70° north of it,
  "about 7 fingers above the rear star of the Twins' feet".
- **Mars and Antares:** Mars is 0.61° past Antares and 4.5° north, "about 2 cubits above the Breast
  of the Scorpion".

These assume 1 cubit ≈ 2.4° and 24 fingers = 1 cubit, which is approximate.

### 4.5 Generator check

```
./babdrv $E 12 2447893.333333 2447893.333333 2447893.333333 47.6 -122.3 > pos_full.json
./babdrv $E 12 2447893.333333 2447892.833333 2447893.833333 47.6 -122.3 > pos_place.json
./babdrv $E 12 2447893.0     2447891.916667 2447894.0                  > pos_date.json
python3 src/babsphere.py pos_full.json sphere_bab_full.json      # Sun altitude 19.37 (19.41 with refraction)
```

Against Astrolog's `bab_7.dw` converted with `--no-align` geometry, the angular difference per body
is between 0.002° (Sun) and 0.025° (Jupiter), which is the wireframe's integer-grid limit. Moon
ranges: place [306.43, 319.97] → sign 10 only; date [294.19, 322.24] → signs [9, 10], so
`sign_uncertain` is true for the Moon only.

## 5. Findings table

| Question | Finding |
|---|---|
| Babylonian SE modes | 9, 10, 11, 12, 13, 14, 38. 1990 spread 23.40-25.65°; 323 BCE values -8.73..-6.48° |
| `swehel` | absent; heliacal functions declared, not defined (link error) |
| rise/transit, eclipses, fixstar2, pheno | present and working |
| Normal Stars in `sefstars.txt` | 31/32 by Bayer id; theta Cnc missing (mag 5.35); no Babylonian names, no ziqpu entries |
| `.se1` range | 1800-2400 CE; earlier dates fall back to Moshier |
| Astrolog Babylonian names | none; `-s 0.006659` equals Huber (constant to 1e-5° over 1900-2030) |
| Astrolog sphere without frame | `-YXe -YRZ 1 1 1 1 -XC` gives an ecliptic-up, horizonless sphere; rotation still set by the fake MC |
| `dw2json.py` | works with Asc; tilted fit without Asc; crash without horizon (line 101); star spots lost |
| Date-only Moon | Cap/Aqr ambiguous for this date; the place-known day is Aqr only |
| Route (c) generator | prototype works for full, place and date frames; ≤ 0.025° from Astrolog |

## 6. Risks

1. **Which Babylonian zero point.** The modes differ by up to 2.25°, enough to move a body across a
   sign boundary (Mercury here under Kugler 3). The engine should store `sid_mode` and could record
   the distance of each body to the nearest boundary.
2. **Date-only uncertainty.** The Moon moves 13-15° a day. Over a 50-hour window (any time zone)
   it often spans two signs; a place-known day spans one more often. Planets rarely change sign
   within a day, but Mercury and Venus at boundaries can. The data carries this as `moon_range` and
   `sign_uncertain`.
3. **Conventions in the picture.** "Sun at the east point" (date frame) and "local noon" (place
   frame) are layout conventions, not observed sky. If a later Jyotish reading arrives, the frame
   switches to `full` and the lagna styling returns.
4. **Missing heliacal code** limits month-day, first-crescent and planetary-phase statements until
   `swehel.c` is added or written.
5. **Star catalogue gaps:** theta Cnc is missing, and the Akkadian names of the Normal Stars are not
   in any file.
6. **Astrolog pitfalls:** `-qd` uses the configured default place (Seattle, `astrolog.as:8`).
   `-RZ` is not the switch; it is `-YRZ`. `-XC` is needed to drop the horizon, and that breaks
   `dw2json.py:101`.
7. **Paths of Anu, Enlil and Ea** as ±17° declination bands are an approximation. MUL.APIN defines
   them by rising points on the horizon. The JSON carries `paths.approximate`.
8. **Ancient demonstration dates** (323 BCE) run on Moshier, not on files, and `jyotish.py:70`
   would assert. `.se1` files for that era (`seplm06`, `semom06`) would be needed for file-grade
   precision.
9. **Licensing:** adding `swehel.c` uses the same Swiss Ephemeris license as the sources already in
   `modules/astrofait`; worth confirming before copying.

## 7. Scratch artefacts (all under `/tmp/claude-0/s/367308345312/scratchpad/astro/`)

- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/aya.cpp`: ayanamsa table (binary `/tmp/claude-0/s/367308345312/scratchpad/astro/aya`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/offs.cpp`: Astrolog `-s` offsets per mode (binary `.../astro/offs`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/babyl.cpp`: positions, windows, phase, eclipses, rise/set, Normal Stars (binary `.../astro/babyl`; outputs `/tmp/claude-0/s/367308345312/scratchpad/astro/out_babyl_huber.txt`, `/tmp/claude-0/s/367308345312/scratchpad/astro/out_mode{9,10,11,12,13,14,38,1}.txt`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/babdrv.cpp`: JSON driver (binary `.../astro/babdrv`; outputs `/tmp/claude-0/s/367308345312/scratchpad/astro/pos_{full,place,date}.json`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/babsphere.py`: route (c) generator (outputs `/tmp/claude-0/s/367308345312/scratchpad/astro/sphere_bab_{full,place,date}.json`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/src/range.cpp`, `/tmp/claude-0/s/367308345312/scratchpad/astro/src/hel.cpp`: ephemeris range and heliacal link test
- `/tmp/claude-0/s/367308345312/scratchpad/astro/aw/build/astrolog`: headless Astrolog; `/tmp/claude-0/s/367308345312/scratchpad/astro/aw/out/` holds render.sh's standard renders
- `/tmp/claude-0/s/367308345312/scratchpad/astro/bab/`: Babylonian Astrolog wireframes, PNGs and dw2json outputs (`bab_*.dw/.json/.png`, `do_*.dw/.png`)
- `/tmp/claude-0/s/367308345312/scratchpad/astro/page/armillary_bab.html`, `/tmp/claude-0/s/367308345312/scratchpad/astro/page/armillary_bab.diff`, and `/tmp/claude-0/s/367308345312/scratchpad/astro/page/shot_{date,place,full,jyotish_regression}.png`
