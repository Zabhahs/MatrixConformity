# Index: Jyotish engine and the PASF knowledgebase builder

Scope: `modules/jyotish/` (`jyotish.py`, `drv.cpp`, `build.sh`, `stub/astrolog.h`, `.gitignore`),
`docs/modules/jyotish.md`, and `tools/pasf_kb.py`.

Labels used below:

- **[code]** implemented in code (file:line given).
- **[docs only]** stated in a document, with no code behind it.
- **[run]** observed when the code was built and run for this index (2026-12-10).
- **[inferred]** read from the code but not exercised.

---

# Part A: Jyotish engine (`modules/jyotish/`)

## A1. What it does

A command-line Python script (`modules/jyotish/jyotish.py`) turns a birth date, local clock time,
IANA time zone and latitude/longitude into a sidereal (Lahiri) chart: nine grahas plus the derived
mean Ketu and the ascendant, each with sign, degree, nakshatra and pada. From the Moon's nakshatra
it builds the Vimshottari Mahadasha list and the Antardashas and Pratyantardashas running on an
"as-of" date. It scans Saturn's sidereal longitude day by day to report Sade Sati phases, Dhaiya,
merged Sade Sati cycles and the Saturn status on the as-of date. Planet positions come from a small
C++ driver (`modules/jyotish/drv.cpp`) compiled against the Swiss Ephemeris sources in the kept as a system module
AstroFAIT (`modules/astrofait/`). The result is printed as a summary and optionally written as JSON, including a
flat `profile` block of `jyotish.*` dimensions.

## A2. Build and runtime dependencies

| Item | What it is | Where |
|---|---|---|
| AstroFAIT (`modules/astrofait/`) | Kept as a system module in this repo, copied from `zabhahs/astrofait` commit `b28a3ab` and maintained here (Astrolog 7.80, which bundles the Swiss Ephemeris C sources as `swe*.cpp`/`swe*.h` and the `.se1` data files). `build.sh` and `--ephe` default to it; `.devcontainer/post-create.sh` builds from it (`docs/ALPHA-QA.md`). A path can still be passed to override. | `modules/jyotish/build.sh:3,5`; `modules/jyotish/jyotish.py:3,15`; `docs/modules/jyotish.md:6-7` |
| `build.sh` | Creates `modules/jyotish/build/`, copies `$ASTROFAIT/swe*.cpp` and `swe*.h` into it, copies `stub/astrolog.h` and `drv.cpp`, then `g++ -O -w -fpermissive -o drv drv.cpp swecl.cpp swedate.cpp swehouse.cpp swejpl.cpp swemmoon.cpp swemplan.cpp sweph.cpp swephlib.cpp -lm -ldl`. | `modules/jyotish/build.sh:4-14` |
| `stub/astrolog.h` | Replacement for Astrolog's own `astrolog.h`: AstroFAIT's Swiss Ephemeris files `#include "astrolog.h"` and compile only under `#ifdef SWISS` (e.g. `swecl.cpp:61-62`, `swehouse.cpp:60-61` in AstroFAIT). The stub includes `stdio.h`, `stdlib.h`, `math.h` and defines `SWISS`, so the ephemeris builds without the rest of Astrolog. | `modules/jyotish/stub/astrolog.h:1-7` |
| `drv.cpp` | Native driver ("drv"). Two commands: `drv EPHEPATH pos JDUT LAT LON` prints one line per point, `NAME LON LAT SPEED RETFLAG` (sidereal longitude, ecliptic latitude, longitude speed, return flag), then the angles as `NAME VALUE 0 0 0`: `Asc`, `MC`, `RAMC`, `Obliquity`, `Ayanamsa`; `drv EPHEPATH sat JD0 JD1 STEP` prints `jd lon` for Saturn at each step. `jyotish.py` refuses a driver that prints the old 4-column format (`name lon speed retflag`) and asks for a rebuild. | `modules/jyotish/drv.cpp:1-5,28-53` |
| `.gitignore` | `build/` (the build directory with copied sources and the binary is not committed). | `modules/jyotish/.gitignore:1` |
| Python | Standard library only: `argparse`, `json`, `os`, `subprocess`, `datetime`, `zoneinfo` (needs the system tz database or the `tzdata` package). | `modules/jyotish/jyotish.py:10-12` |
| Python to native call | `run(*a)` executes `[--drv, --ephe, *args]` with `subprocess.run(..., capture_output=True, text=True, check=True)` and parses stdout. No library binding; one process per call (one `pos` call, one `sat` call per chart). | `modules/jyotish/jyotish.py:42,47,82` |

Ephemeris data coverage [run]: the kept as a system module AstroFAIT holds `sepl_18.se1`, `semo_18.se1`,
`seas_18.se1` (the 1800-2399 file set) plus a few asteroid files. A birth in 1790 failed with
`AssertionError: not using Swiss ephemeris files` (`modules/jyotish/jyotish.py:49`); a `sat` scan
starting before 1800 failed in the driver with `ERR not using Swiss ephemeris files ... 'sepl_12.se1'
not found` (`modules/jyotish/drv.cpp:51`).

### Build and run results [run]

Done in `/tmp/claude-0/s/067666732709/scratchpad/` (module copied there; nothing built in the repo).

1. At the time of this run AstroFAIT was cloned from github.com/zabhahs/astrofait (now kept as a system module; same commit).
   Checked-out commit `b28a3ab9fbac34fd68c851e61da79cf430d92f58` (2025-06-20). Its README states it is
   an unmodified copy of Astrolog 7.80 `ast78src.zip`.
2. `./build.sh <astrofait>` succeeded in about 4 s with the system `g++`; produced `build/drv`
   (about 549 KB). No warnings shown (`-w`).
3. `python3 jyotish.py --ephe <astrofait> --name A --local "1990-01-01 12:00" --tz America/Los_Angeles
   --lat 47.6 --lon -122.3 --asof 2026-12-10 --out a.json` ran in about 0.24 s. Printed output:

```
A 1990-01-01 12:00 America/Los_Angeles | Lahiri ayanamsa 23.7174
 lagna Meena | moon Kumbha Shatabhisha | balance at birth Rahu 8.035y
   Sun       Dhanu 17°26'       PurvaAshadha pada 2
   Moon      Kumbha 14°02'      Shatabhisha pada 3
   Mars      Vrischika 16°30'   Anuradha pada 4
   Mercury   Makara 01°50'      UttaraAshadha pada 2 R
   Jupiter   Mithuna 11°22'     Ardra pada 2 R
   Venus     Makara 12°27'      Shravana pada 1 R
   Saturn    Dhanu 21°58'       PurvaAshadha pada 3
   RahuMean  Makara 24°41'      Dhanishta pada 1
   RahuTrue  Makara 23°09'      Shravana pada 4
   Asc       Meena 24°29'       Revati pada 3
   KetuMean  Karka 24°41'       Ashlesha pada 3
 running: Saturn–Mars–Saturn as of 2026-12-10 ['2026-12-04', '2027-02-06']
 sade sati cycles: [('1990-03-21', '1998-04-17'), ('2020-01-24', '2028-02-23'), ('2049-03-06', '2057-04-07'), ('2079-01-14', None)] | saturn now: setting (2nd)
```

Raw driver output for the same instant (`drv <ephe> pos 2447893.333333 47.6 -122.3`; recorded in
`modules/jyotish/stub/fixtures.json`): each planet line carries return flag `65858` (Swiss
ephemeris bit 2 set, sidereal bit 65536 set), e.g. `Moon 314.048053 1.858208 13.536763 65858`,
then `Asc 354.488273 0 0 0`, `MC 254.462314 0 0 0`, `RAMC 278.907895 0 0 0`,
`Obliquity 23.442370 0 0 0`, `Ayanamsa 23.717438 0 0 0`.

## A3. Inputs

All inputs are command-line flags (`modules/jyotish/jyotish.py:14-24`).

| Flag | Required | Type / format | Default | Meaning | Line |
|---|---|---|---|---|---|
| `--ephe` | yes | path | none | Directory with the Swiss Ephemeris `.se1` files (default `modules/astrofait`). Passed to the driver as `EPHEPATH` and to `swe_set_ephe_path`. | `jyotish.py:15`, `drv.cpp:25` |
| `--drv` | no | path | `<dir of jyotish.py>/build/drv` | Driver binary. | `jyotish.py:16` |
| `--name` | no | string | `"native"` | Label copied into the output. | `jyotish.py:17` |
| `--local` | yes | `"YYYY-MM-DD HH:MM"` | none | Birth date and local clock time (minute resolution, no seconds). | `jyotish.py:18,110` |
| `--tz` | yes | IANA zone name | none | Time zone of the birth place. Fixed-offset zones such as `Etc/GMT+4` are accepted. | `jyotish.py:19,110` |
| `--lat` | yes | float, degrees | none | Latitude (north positive by Swiss Ephemeris convention). | `jyotish.py:20` |
| `--lon` | yes | float, degrees | none | Longitude, east positive. | `jyotish.py:21` |
| `--asof` | no | ISO date or datetime, optional UTC offset | now (UTC) | Date the running periods and Saturn status are read for. | `jyotish.py:22,27` |
| `--out` | no | path | none | Write the full result as JSON (indent 1). | `jyotish.py:23,128-129` |

No place-name geocoding exists in code: the caller supplies `--tz`, `--lat`, `--lon` directly.
[docs only] `docs/OBJECTIVE.md:76` specifies "birth date, time and place (geocoded to lat/long and
timezone)".

### Validation rules [code]

| Rule | Behaviour | Line |
|---|---|---|
| `--asof` must parse with `datetime.fromisoformat` | argparse error (exit 2) "is not an ISO date". | `jyotish.py:26-29` |
| `--asof` with an offset | converted to naive UTC. A date or datetime with no offset is used as-is and treated as UTC (date only = 00:00 UTC). | `jyotish.py:30-31` |
| `--asof` default | `datetime.now(timezone.utc)`, then converted to naive UTC. | `jyotish.py:27,30-31` |
| `--local` must match `%Y-%m-%d %H:%M` | argparse error "must be \"YYYY-MM-DD HH:MM\"". | `jyotish.py:110-112` |
| `--tz` must load in `ZoneInfo` | argparse error "is not an IANA time zone" (for non-`ValueError` exceptions). | `jyotish.py:113-114` |
| Local time inside a DST gap | Detected by comparing `fold=0` and `fold=1` offsets and round-tripping through UTC; error "does not exist ... (clocks were moved forward)", suggesting an `Etc/GMT±N` zone. | `jyotish.py:116-123` |
| Local time inside a DST overlap | Error "occurs twice ... give --tz as the fixed offset that was in force", listing both offsets. | `jyotish.py:124-125` |
| As-of before birth | `SystemExit` "as-of date ... is before the birth". | `jyotish.py:60-61` |
| Driver used Moshier fallback instead of `.se1` files (for the Moon) | `AssertionError: not using Swiss ephemeris files`. | `jyotish.py:49` |
| Driver: argument count / command word | usage message, exit 2. | `drv.cpp:21` |
| Driver: non-numeric JD/lat/lon/step | "ERR non-numeric argument", exit 2. | `drv.cpp:14-17,22-24` |
| Driver: `swe_calc_ut` error | "ERR ..." exit 1 (Python raises `CalledProcessError` via `check=True`). | `drv.cpp:34,50`, `jyotish.py:42` |
| Driver: house calc failure | "ERR houses failed", exit 1. | `drv.cpp:38` |
| Driver `sat`: step must be positive | "ERR STEP must be positive", exit 2. | `drv.cpp:47` |
| Driver `sat`: each sample must come from `.se1` files | "ERR not using Swiss ephemeris files at JD ...", exit 1. | `drv.cpp:51` |

Not validated: latitude/longitude ranges (`--lat 400 --lon 999` ran to completion [run]), polar
latitudes (`--lat 89.9` returned an ascendant [run]).

All error messages above were reproduced [run] except the driver's `houses failed` and
`swe_calc_ut` error branches.

## A4. Computation flow

All in `modules/jyotish/jyotish.py` unless noted.

1. **Parse flags and as-of date** (`jyotish.py:14-31`). `NOW` becomes naive UTC.
2. **Local time to UTC** (`jyotish.py:110-126`). `ZoneInfo(--tz)` attached to the naive local time;
   DST gap and overlap rejected (`:116-125`); `utc` = naive UTC datetime (`:126`). Historical offsets
   come from the tz database: before standard time `zoneinfo` returns local mean time (e.g.
   `America/Los_Angeles` in 1850 gives UTC-07:52:58 [run]).
3. **Julian Day** (`jyotish.py:32-34`). `jd(dt) = 2451545.0 + (dt - 2000-01-01 12:00) / 86400 s`; this
   is a UT Julian Day passed to `swe_calc_ut`, which applies ΔT internally. `dt(j)` is the inverse.
   JD is formatted to 6 decimals for `pos` (`:47`) and 2 decimals for `sat` (`:82`).
4. **Ephemeris call `pos`** (`drv.cpp:28-44`).
   - Ephemeris path: `swe_set_ephe_path(argv[1])` (`drv.cpp:25`).
   - **Ayanamsa:** `swe_set_sid_mode(SE_SIDM_LAHIRI, 0, 0)` (`drv.cpp:26`). Hard-coded; no flag.
   - Flags `SEFLG_SWIEPH | SEFLG_SIDEREAL | SEFLG_SPEED` (`drv.cpp:27`). Geocentric, apparent,
     sidereal ecliptic longitude and ecliptic latitude.
   - Bodies: Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, `SE_MEAN_NODE` (RahuMean),
     `SE_TRUE_NODE` (RahuTrue) (`drv.cpp:30-31`), printed as `NAME LON LAT SPEED RETFLAG` (`drv.cpp:35`).
   - **Angles / house system:** `swe_houses_ex(jd, SEFLG_SIDEREAL, lat, lon, 'W', cusps, ascmc)`
     (`drv.cpp:38`). `'W'` = whole-sign houses. `ascmc[0]` (sidereal ascendant), `ascmc[1]` (sidereal
     MC) and `ascmc[2]` (RAMC) are printed as `Asc`, `MC`, `RAMC` (`drv.cpp:39-41`); the cusps array
     is discarded. None of the three depends on the house system letter.
   - True obliquity from `swe_calc_ut(jd, SE_ECL_NUT, ...)` printed as `Obliquity` (`drv.cpp:42-43`);
     `swe_get_ayanamsa_ut(jd)` printed as `Ayanamsa` (`drv.cpp:44`). Every angle line has the form
     `NAME VALUE 0 0 0`.
   - `jyotish.py` reads the five columns, pops the angles, and writes MC, RAMC and the obliquity into
     `frame` and the latitudes into `ecliptic_lat` (docs/modules/jyotish.md, Frame outputs).
5. **Ephemeris check** (`jyotish.py:49`): bit 2 (`SEFLG_SWIEPH`) of the Moon's return flag must be set.
6. **Ketu** (`jyotish.py:50`): `KetuMean = (RahuMean + 180) % 360`, speed 0. No true Ketu.
7. **Ayanamsa value** (`jyotish.py:51`): popped from positions, rounded to 4 decimals.
8. **Per-point table** (`jyotish.py:52-54`) for Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn,
   RahuMean, RahuTrue, Asc, KetuMean:
   - `lon` rounded to 4 decimals.
   - `sign_pos` via `fmt` (`:41`): sign = `lon // 30`; degrees and arcminutes **truncated** (not rounded).
   - **Nakshatra:** `NAKS[int(lon // (360/27))]` (13°20' spans, Ashwini at 0°) (`:36-38,52`).
   - **Pada:** `int((lon % (360/27)) // (360/108)) + 1` (3°20' spans) (`:53`).
   - **Retrograde:** `speed < 0`, forced false for RahuMean, RahuTrue, KetuMean, Asc (`:53`).
9. **Moon, lagna, janma nakshatra** (`jyotish.py:55-57`): `moon_sign = SIGNS[moon // 30]`,
   `lagna = SIGNS[Asc // 30]` (whole-sign lagna), `nk` = Moon nakshatra index, `f` = fraction of the
   nakshatra traversed.
10. **Vimshottari Mahadasha** (`jyotish.py:39,57-71`).
    - Lord sequence and years `SEQ` (`:39`): Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18,
      Jupiter 16, Saturn 19, Mercury 17. Starting lord index `i0 = nk % 9` (`:57`).
    - Virtual start of the birth Mahadasha: `utc - f * years * YR` days (`:58`), `YR = 365.25` (`:40`).
    - Balance at birth string: `(1 - f) * years`, 3 decimals, suffix `y` (`:59`).
    - Loop: at least 9 Mahadashas, continuing while the running end `t <= NOW` so that the as-of date
      is covered past the 120-year cycle (`:63-65`).
    - Output list clips the first start to the birth date: `start = max(s, utc)` (`:71`).
11. **Antardasha / Pratyantardasha** (`jyotish.py:66-74`).
    - `subs(pi, s, total_days)` splits a period into 9 parts starting with its own lord, each
      `total_days * lord_years / 120` (`:66-70`).
    - Running Mahadasha: the one with `start <= NOW < end` (`:72`); its Antardashas from
      `md_years * YR` days (`:72`); running Antardasha (`:73`); its Pratyantardashas from the
      Antardasha's actual length in days (`:73`); running Pratyantardasha (`:74`).
    - `current` block and the two sub-lists (`:75-78`).
12. **Saturn transit scan (Sade Sati and Dhaiya)** (`jyotish.py:79-98`; `drv.cpp:45-53`).
    - Natal Moon sign index `m`; scan from `jd(birth)` to `max(jd(birth) + 90*YR, jd(NOW) + 5*YR)`
      (`:81`).
    - Driver `sat` with step `1` day (`:82`), printing `jd` (2 decimals) and Saturn sidereal
      longitude (5 decimals) (`drv.cpp:48-52`).
    - Phase map by Saturn's sign relative to `m` (`:83`): 12th = `rising (12th)`, 1st = `peak (1st)`,
      2nd = `setting (2nd)`, 4th = `dhaiya (4th)`, 8th = `dhaiya (8th)`.
    - Segmentation (`:84-91`): a new segment each time the phase changes; end date = first sample
      outside the phase. Each retrograde re-entry is its own segment. A segment still open at scan end
      keeps `end: null`.
    - **Sade Sati cycles** (`:92-96`): non-Dhaiya segments, joined when the gap from the previous
      cycle's end is `< 400` days.
    - **Saturn status now** (`:97-98`): the segment with `start <= as_of_date < end` (string
      comparison of ISO dates); `"none"` if no segment matches.
13. **Profile block** (`jyotish.py:100-107`), then return (`:108`).
14. **Output** (`jyotish.py:128-135`): JSON to `--out` if given; summary to stdout.

## A5. Output

### Structure [code] `jyotish.py:45-107`, confirmed by [run]

| Key | Type | Units / values | Line |
|---|---|---|---|
| `name` | str | `--name` | `:45` |
| `birth_local` | str | `"<--local> <--tz>"` | `:45,127` |
| `birth_utc` | str | ISO datetime, naive UTC | `:45` |
| `lat`, `lon` | float | degrees as given | `:45` |
| `ayanamsa` | str | always `"Lahiri"` | `:45` |
| `ayanamsa_deg` | float | degrees, 4 decimals | `:51` |
| `positions` | dict of 11 points (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, RahuMean, RahuTrue, Asc, KetuMean) | each `{lon: float deg 0-360 4 dp, sign_pos: str "Sign DD°MM'", nakshatra: str, pada: int 1-4, retro: bool}` | `:52-54` |
| `moon_sign`, `lagna`, `janma_nakshatra` | str | Sanskrit sign / nakshatra names from `SIGNS`, `NAKS` | `:56-57` |
| `dasha_balance_at_birth` | str | `"<Lord> <years 3 dp>y"` | `:59` |
| `mahadashas` | list of `{lord, start, end}` | dates `YYYY-MM-DD`; 9 or more | `:71` |
| `current` | dict | `as_of` (date), `mahadasha`, `antardasha`, `pratyantardasha` (lord names), `label` (`"MD–AD–PD"`, en dash), `pratyantardasha_window` (`[start, end]`) | `:75-76` |
| `antardashas_in_current_md` | list of 9 `{lord, start, end}` | dates | `:77` |
| `pratyantardashas_in_current_ad` | list of 9 `{lord, start, end}` | dates | `:78` |
| `saturn_transits` | list of `{phase, start, end}` | phase strings from `:83`; `end` may be `null` | `:91` |
| `sade_sati_cycles` | list of `{start, end}` | `end` may be `null` | `:96` |
| `saturn_status_now` | str | a phase string or `"none"` | `:98` |
| `profile` | dict | see below | `:100-107` |

Example, abridged from the real run above (lists cut to 2-4 entries, `positions` cut to four points):

```json
{"name": "A", "birth_local": "1990-01-01 12:00 America/Los_Angeles", "birth_utc": "1990-01-01T20:00:00",
 "lat": 47.6, "lon": -122.3, "ayanamsa": "Lahiri", "ayanamsa_deg": 23.7174,
 "positions": {
  "Sun": {"lon": 257.4334, "sign_pos": "Dhanu 17°26'", "nakshatra": "PurvaAshadha", "pada": 2, "retro": false},
  "Moon": {"lon": 314.0481, "sign_pos": "Kumbha 14°02'", "nakshatra": "Shatabhisha", "pada": 3, "retro": false},
  "Asc": {"lon": 354.4883, "sign_pos": "Meena 24°29'", "nakshatra": "Revati", "pada": 3, "retro": false},
  "KetuMean": {"lon": 114.6966, "sign_pos": "Karka 24°41'", "nakshatra": "Ashlesha", "pada": 3, "retro": false}},
 "moon_sign": "Kumbha", "lagna": "Meena", "janma_nakshatra": "Shatabhisha",
 "dasha_balance_at_birth": "Rahu 8.035y",
 "mahadashas": [{"lord": "Rahu", "start": "1990-01-01", "end": "1998-01-14"},
                {"lord": "Jupiter", "start": "1998-01-14", "end": "2014-01-14"},
                {"lord": "Saturn", "start": "2014-01-14", "end": "2033-01-14"}],
 "current": {"as_of": "2026-12-10", "mahadasha": "Saturn", "antardasha": "Mars", "pratyantardasha": "Saturn",
             "label": "Saturn–Mars–Saturn", "pratyantardasha_window": ["2026-12-04", "2027-02-06"]},
 "antardashas_in_current_md": [{"lord": "Saturn", "start": "2014-01-14", "end": "2017-01-17"},
                               {"lord": "Mercury", "start": "2017-01-17", "end": "2019-09-27"}],
 "pratyantardashas_in_current_ad": [{"lord": "Mars", "start": "2026-07-19", "end": "2026-08-11"},
                                    {"lord": "Rahu", "start": "2026-08-11", "end": "2026-10-11"}],
 "saturn_transits": [{"phase": "rising (12th)", "start": "1990-03-21", "end": "1990-06-20"},
                     {"phase": "rising (12th)", "start": "1990-12-14", "end": "1993-03-05"},
                     {"phase": "peak (1st)", "start": "1993-03-05", "end": "1993-10-15"}],
 "sade_sati_cycles": [{"start": "1990-03-21", "end": "1998-04-17"}, {"start": "2020-01-24", "end": "2028-02-23"},
                      {"start": "2049-03-06", "end": "2057-04-07"}, {"start": "2079-01-14", "end": null}],
 "saturn_status_now": "setting (2nd)",
 "profile": {"jyotish.lagna": "Meena", "jyotish.moon_sign": "Kumbha", "jyotish.janma_nakshatra": "Shatabhisha",
             "jyotish.positions.Moon": {"lon": 314.0481, "sign_pos": "Kumbha 14°02'", "nakshatra": "Shatabhisha", "pada": 3, "retro": false},
             "jyotish.mahadasha": "Saturn", "jyotish.antardasha": "Mars", "jyotish.pratyantardasha": "Saturn",
             "jyotish.sade_sati_phase": "setting (2nd)", "jyotish.dhaiya": "none"}}
```

The full run had 9 Mahadashas, 33 `saturn_transits` segments, 4 Sade Sati cycles and 19 profile keys.

### Profile keys [code] `jyotish.py:100-107`

`jyotish.lagna`, `jyotish.moon_sign`, `jyotish.janma_nakshatra`, `jyotish.positions.<point>` (11 keys,
each the full position dict), `jyotish.mahadasha`, `jyotish.antardasha`, `jyotish.pratyantardasha`,
`jyotish.sade_sati_phase` (`rising (12th)` / `peak (1st)` / `setting (2nd)` / `none`),
`jyotish.dhaiya` (`dhaiya (4th)` / `dhaiya (8th)` / `none`). This matches the table in
`docs/modules/jyotish.md:90-104`.

### Consumers of the profile keys [docs only]

No code in the repo reads the engine's JSON or `profile` keys (searched `*.py`, `*.js`, `*.ts`; the
only hit is `jyotish.py` itself). Declared consumers in documents:

| Consumer | Keys | Where |
|---|---|---|
| Borderline composite, feed `jyotish.dasha` (timing window) | `jyotish.mahadasha`, `jyotish.antardasha`, `jyotish.pratyantardasha` | `docs/modules/borderline.md:175` |
| Borderline composite, feed `jyotish.sade_sati` (timing window) | `jyotish.sade_sati_phase` | `docs/modules/borderline.md:176` |
| Visualizer, base colour / palette | current Mahadasha lord, Moon nakshatra, lagna | `docs/OBJECTIVE.md:257` |
| Visualizer, colour shifting | Antardasha and Pratyantardasha transitions, Sade Sati phase | `docs/OBJECTIVE.md:258` |
| Write-up | current dasha and Sade Sati context | `docs/OBJECTIVE.md:274-276` |
| Universal profile namespace | `jyotish.*` | `docs/OBJECTIVE.md:242` |

`jyotish.dhaiya`, `jyotish.positions.*` and `jyotish.janma_nakshatra` beyond the palette row have no
named consumer in the documents.

## A6. Tuning points for accuracy

| Name | File:line | Current value | Effect of changing it | Failure mode it guards against |
|---|---|---|---|---|
| Ayanamsa mode | `drv.cpp:26` | `SE_SIDM_LAHIRI` (Swiss constant 1), `t0=0, ayan_t0=0` | Shifts every sidereal longitude by the ayanamsa difference (Raman, KP, True Chitra etc. differ by minutes to over a degree), which moves signs, nakshatras, padas, the dasha balance and every dasha date, and Saturn ingress dates. | Using a tropical or other-school zodiac. |
| Ayanamsa label | `jyotish.py:45,130` | `"Lahiri"` (string literal) | Must be changed together with `drv.cpp:26`; it is not derived from the driver. | Mislabelled output. |
| Ephemeris flags | `drv.cpp:27` | `SEFLG_SWIEPH \| SEFLG_SIDEREAL \| SEFLG_SPEED` | Adding e.g. `SEFLG_TRUEPOS`/`SEFLG_TOPOCTR` would change apparent/topocentric positions (Moon by up to about 1° topocentric). Speed is needed for `retro`. | Moshier fallback is caught separately (`jyotish.py:49`, `drv.cpp:51`). |
| Ephemeris path / data files | `jyotish.py:15`, `drv.cpp:25` | AstroFAIT dir; `sepl_18`, `semo_18`, `seas_18` (1800-2399) [run] | Adding other `.se1` ranges extends the usable date range. | Silent use of the lower-precision Moshier ephemeris. |
| Swiss Ephemeris check | `jyotish.py:49` | Moon flag bit 2 | Only the Moon is checked in `pos`. | Moshier positions accepted silently. |
| Bodies list | `drv.cpp:30-31` | 7 grahas + mean node + true node | Adding bodies extends `positions` and `profile`. | — |
| Node for Ketu | `jyotish.py:50` | Ketu from `RahuMean` + 180°, speed 0 | Using the true node would move Ketu by up to about 1.5°. Dashas do not use node positions. | — |
| House system letter | `drv.cpp:38` | `'W'` whole sign | `ascmc[0..2]` (Asc, MC, RAMC) are used, none of which depends on the letter, so changing the letter does not change any output. | Houses failure at extreme latitudes for quadrant systems (not reached with `'W'`). |
| Ascendant frame | `drv.cpp:38` | `SEFLG_SIDEREAL` | Removing it gives a tropical ascendant. | — |
| J2000 epoch and JD formula | `jyotish.py:32-34` | `datetime(2000,1,1,12)` = JD 2451545.0 | Changing it breaks every JD. Python datetimes ignore leap seconds; input is UT. | — |
| JD precision passed to `pos` | `jyotish.py:47` | `%.6f` (about 0.09 s) | Lower precision moves the Moon by about 0.5″/s. | — |
| JD precision passed to `sat` | `jyotish.py:82` | `%.2f` (about 14 min) | Negligible for Saturn. | — |
| Birth time resolution | `jyotish.py:110` | minutes (`%H:%M`) | Allowing seconds refines the Moon (about 0.5′ per minute) and the ascendant (about 15′ per minute of time). | — |
| Sign and nakshatra name lists | `jyotish.py:35-38` | 12 signs, 27 nakshatras, Ashwini at 0° | Order defines the index-to-name mapping. | — |
| Nakshatra span | `jyotish.py:52,55` | `360/27` = 13°20' | — | — |
| Pada span | `jyotish.py:53` | `360/108` = 3°20' | — | — |
| `sign_pos` rounding | `jyotish.py:41` | degrees and minutes truncated (floor) | Rounding would show e.g. 17°27' instead of 17°26' near a minute boundary. Nakshatra/pada use full precision, not the truncated text. | — |
| `lon` and `ayanamsa_deg` rounding | `jyotish.py:52,51` | 4 decimals (about 0.36″) | Display precision only. | — |
| Retro exclusions | `jyotish.py:53` | RahuMean, RahuTrue, KetuMean, Asc never retro | Nodes are always shown direct. | Mean node speed is always negative; would mark Rahu retro. |
| Dasha sequence and years | `jyotish.py:39` | Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17 (sum 120) | Defines Vimshottari; changing years changes all dates. | — |
| Starting lord rule | `jyotish.py:57` | `nk % 9` | — | — |
| Year length `YR` | `jyotish.py:40` | `365.25` days | A 360-day (savana) or 365.2422/365.2564 year moves dasha boundaries by days to weeks (`docs/modules/jyotish.md:51-52`); also scales the Saturn scan length (`:81`). | — |
| Antardasha / Pratyantardasha proportion | `jyotish.py:69` | `total_days * years / 120` | — | — |
| Antardasha base length | `jyotish.py:72` | `md_years * YR` | Uses the full Mahadasha length from its virtual start, so the birth Mahadasha's sub-periods begin before birth. | — |
| Pratyantardasha base length | `jyotish.py:73` | actual Antardasha length in days | — | — |
| Mahadasha count rule | `jyotish.py:64` | `k < 9 or t <= NOW` | Lists more than 9 when the as-of date lies past the first cycle. | `StopIteration` on `next(...)` at `:72` for as-of dates past the listed Mahadashas [inferred; commit bc0d1e2 is titled "fix ... dasha cycle wrap"]. Run with birth 1905 and as-of 2150 succeeded [run]. |
| First Mahadasha clip | `jyotish.py:71` | `max(s, utc)` | Shows birth date rather than the virtual start. | — |
| Balance display | `jyotish.py:59` | 3 decimals of a year (about 8.8 h) | — | — |
| Saturn scan length | `jyotish.py:81` | `max(birth + 90*YR, as_of + 5*YR)` | Longer scans give more future cycles (the last cycle may be cut, `end: null`). | Open segment holding the as-of date (would read "none"). |
| Saturn scan step | `jyotish.py:82` | `1` day | Ingress dates are accurate to within one sample (one day); a smaller step refines dates at the cost of more driver output lines (about 33,000 lines per 90 years at 1 day). | — |
| Phase map | `jyotish.py:83` | 12th/1st/2nd = Sade Sati; 4th/8th = Dhaiya | Adding/removing houses changes what is reported. | — |
| Cycle merge gap | `jyotish.py:94` | `< 400` days | Larger joins more; smaller splits a cycle at retrograde gaps. | Retrograde exits splitting one Sade Sati into several cycles. |
| Saturn status date resolution | `jyotish.py:97` | date strings (day) | Dasha selection uses full datetime (`:72-74`); Saturn status uses the date only. | — |
| `--asof` default and timezone handling | `jyotish.py:27,30-31` | now UTC; naive input treated as UTC | A date-only as-of means 00:00 UTC, so in UTC+ zones it can be the previous local day. | — |
| DST handling | `jyotish.py:116-125` | reject gap/overlap | — | Wrong UTC by one hour at DST transitions. |
| Driver binary default | `jyotish.py:16` | `<module>/build/drv` | — | — |
| Compiler flags | `build.sh:12` | `-O -w -fpermissive` | `-O2`/`-O3` speed only; `-w` hides all warnings. | AstroFAIT C sources compiled as C++. |

## A7. Known gaps and edge cases

- **Ayanamsa not configurable.** Hard-coded Lahiri (`drv.cpp:26`, `jyotish.py:45`). [docs only]
  `docs/OBJECTIVE.md:78` specifies "Lahiri ayanamsa by default, configurable".
- **No geocoding.** Lat/lon/tz must be supplied (`jyotish.py:19-21`). [docs only] `docs/OBJECTIVE.md:76`.
- **Houses not output.** Whole-sign cusps are computed and discarded (`drv.cpp:37-38`); `docs/modules/jyotish.md:18`
  says "Lagna (ascendant), with whole-sign houses", which the code realises only as `lagna = sign of Asc`
  (`jyotish.py:56`). No graha-in-house placement is output.
- **"Mean node is used for the dashas"** (`docs/modules/jyotish.md:16-17`): the dasha computation uses only
  the Moon (`jyotish.py:55-58`); the node choice affects only the reported Rahu/Ketu positions and Ketu
  (`jyotish.py:50`).
- **Date range limited by data files.** Births before 1800 fail (`jyotish.py:49`) [run]. A scan that runs past
  2399 (birth after about 2309, or an as-of after about 2394) would hit `drv.cpp:51` and raise
  `CalledProcessError` [inferred].
- **Only the Moon's flag is checked in `pos`** (`jyotish.py:49`); other bodies are not individually checked
  [inferred: in practice they use the same file set].
- **Sub-periods of the birth Mahadasha start before birth.** With an as-of inside the birth Mahadasha,
  `antardashas_in_current_md` lists pre-birth Antardashas (e.g. Rahu 1980-01-15 to 1982-09-27 for a 1990
  birth) [run]; only `mahadashas[0].start` is clipped (`jyotish.py:71` versus `:77`).
- **Last Sade Sati cycle may be open.** `end: null` when the scan ends inside a cycle (`jyotish.py:88-89,96`)
  [run: `2079-01-14, None`].
- **Saturn status reads "none" for an open segment** (`jyotish.py:97` requires `end`); the `+5*YR` scan margin
  (`:81`) keeps the as-of segment closed [code comment `:80`].
- **Sade Sati at birth.** If Saturn is already in a phase sign at birth, that segment starts at the birth date
  (scan start), not the true ingress (`jyotish.py:81,89`) [inferred].
- **Ingress date precision ±1 day**, and dependence on the birth time of day (the sampling grid starts at
  `jd(birth)`): two runs with different birth times gave `2028-02-23` and `2028-02-24` for the same cycle end
  [run].
- **Latitude/longitude not range-checked** (`jyotish.py:20-21`); `--lat 400` produced a result [run].
- **Malformed `--tz` reported as a `--local` error.** A key that makes `ZoneInfo` raise `ValueError`
  (e.g. `/abs/x`) is reported as `--local ... must be "YYYY-MM-DD HH:MM"` because both parses share one
  `try` (`jyotish.py:110-112`) [run].
- **Pre-standard-time births** use local mean time from the tz database (`jyotish.py:110,126`) [run:
  LA 1850 = UTC-07:52:58]. No option for a custom offset other than `Etc/GMT±N` whole hours.
- **Missing driver binary** gives a raw `FileNotFoundError` (`jyotish.py:42`) [run]; a wrong `--ephe` gives the
  `AssertionError` at `jyotish.py:49` [run].
- **`--out` file is opened without a context manager** (`jyotish.py:129`) [inferred: relies on interpreter exit
  to flush].
- **Docs vs code: Sade Sati scan description** (`docs/modules/jyotish.md:64-67`) matches `jyotish.py:81-96`.
  The Dasha description (`docs/modules/jyotish.md:23-52`) matches `jyotish.py:39,57-74`.

---

# Part B: `tools/pasf_kb.py` (PASF knowledgebase builder)

## B1. What it does

Converts a local, already-downloaded mirror of www.pasf.org into a text-only knowledgebase: one
Markdown file per HTML page, PDF or the PASQ questionnaire script, plus a `README.md` index table.
It does no network access; the mirror must exist beforehand.

## B2. Dependencies and invocation

- Invocation: `python3 tools/pasf_kb.py /path/to/mirror/www.pasf.org knowledgebase/pasf`
  (`tools/pasf_kb.py:3,9`). Two positional args, no flags, no `argparse`; missing args raise `IndexError`.
- Python: `beautifulsoup4` (`:7`). External programs: `pandoc` (`:67`), `pdftotext` (`:75`), and for
  scanned PDFs `pdftoppm` and `tesseract` (`:80,82`) (`:4`).
- Sources and how they are obtained: the script reads only the local mirror directory (`:97`). How the
  mirror is made is not stated in code or docs. The renaming rules for `*.php.html` and `*.htm.html` /
  `*.html.html` (`:19-20,60-61,124-125`) match the file names a mirroring tool produces when it appends
  `.html` to non-`.html` pages (e.g. `wget --adjust-extension`) [inferred]. Members-area pages are
  password-protected (`docs/modules/pas.md:316-319`), so they are not in a public mirror [inferred].
- Output location: the second argument. `knowledgebase/` does not exist in the repo at present.

## B3. Processing flow [code]

1. Walk the mirror with `os.walk`; files within each directory sorted (`:96-99`).
2. Per file, by relative path:
   - `pasq/pasq.js`: parse the JS arrays `ques[i]`, `opta[i]`, `optb[i]` by regex into a numbered list of
     items with options (a)/(b) (`:86-93,101-103`).
   - Skip paths matching `SKIP`: `forgotpassword`, `logfunc*`, and `.css .js .gif .jpg .jpeg .png .ico .mp3 .txt`
     (`:11,104-105`).
   - `.htm`/`.html`: `clean_html` (`:24-63`) then `to_markdown` (`:66-71`).
     - Drops `script, style, noscript, form, iframe` (`:27-28`), `ul.mu` and `div.w3-sidebar` (`:29-30`).
     - Navigation heuristic: any `td/div/ul/table/p` with at least 5 links whose link text is over 75% of its
       text is removed (`:32-40`).
     - Layout tables (any cell over 600 characters, or 3 or fewer cells) are turned into `div`s (`:42-47`).
     - Strips presentational attributes (`:48-50`), images (`:51-52`); `blockquote` becomes `div` (`:53-54`).
     - Empty links removed; relative links rewritten to absolute `https://www.pasf.org/...` with the
       mirror's `.html` suffixes undone (`:55-62`).
     - Pandoc `html` to `gfm-raw_html`, `--wrap=none`; strips `<!-- -->`, trailing spaces, 3+ blank lines (`:67-71`).
   - `.pdf`: `pdftotext -layout`; if the text has more than 200 characters it is used and wrapped in a code fence
     (`:75-77,112`); otherwise each page is rendered with `pdftoppm -r 300 -gray -png` and OCR'd with
     `tesseract`, and the note "OCR of a scanned document" is added to the header (`:78-83,128`).
   - Anything else: ignored (`:113-114`).
3. Bodies under 40 characters are dropped (`:115-116`).
4. De-duplication by SHA-1 of the body: the first file seen wins (`:117-120`).
5. Title: HTML `<title>`; else first Markdown heading; else the relative path (`:26,121-123`). PDF title = file name (`:111`).
6. Write `<OUT>/<rel with .php.html→.php and .htm(l).html→.htm(l)>.md` with header
   `# <title>` / `Source: <url>` / `---` (`:124-130`).
7. Write `<OUT>/README.md`: table `File | Title | Source`, sorted by file name (`:132-136`). Print
   `<n> files, <KB> KB of text` (`:137`).

## B4. Output

```
<OUT>/README.md                       index table
<OUT>/<page>.php.md, <page>.htm.md     HTML pages, Markdown
<OUT>/pasfj/<name>.pdf.md             PDFs (text layer in a code fence, or OCR text)
<OUT>/pasq/pasq.js.md                 PASQ questions with (a)/(b) options
```

Each file: `# <title>\n\nSource: <https://www.pasf.org/...>[ (OCR of a scanned document)]\n\n---\n\n<body>`.

## B5. Tunables

| Name | File:line | Current value | Effect |
|---|---|---|---|
| `BASE` | `pasf_kb.py:10` | `https://www.pasf.org/` | Prefix for source URLs and rewritten links. |
| `SKIP` | `pasf_kb.py:11` | regex above | Which mirror files are ignored. |
| Removed tags/selectors | `pasf_kb.py:27,29` | `script style noscript form iframe`; `ul.mu, div.w3-sidebar` | Site-specific chrome removal. |
| Nav-block thresholds | `pasf_kb.py:36,39` | ≥ 5 links, link-text ratio > 0.75 | Higher ratio keeps more link lists (e.g. reference lists); lower removes more. |
| Layout-table thresholds | `pasf_kb.py:44` | cell > 600 chars or ≤ 3 cells | Which tables are flattened versus kept as Markdown tables. |
| Pandoc target | `pasf_kb.py:67` | `gfm-raw_html --wrap=none` | Markdown flavour. |
| Text-layer threshold | `pasf_kb.py:76` | 200 characters | Below it, the PDF is OCR'd. |
| OCR resolution / colour | `pasf_kb.py:80` | 300 dpi, grey | OCR quality versus time. |
| Tesseract language | `pasf_kb.py:82` | tesseract default (no `-l`) | OCR language model. |
| Minimum body | `pasf_kb.py:115` | 40 characters | Drops near-empty pages. |
| De-dup key | `pasf_kb.py:117` | SHA-1 of body | Exact duplicates only. |

## B6. Relation to `docs/modules/pas.md`

- `docs/modules/pas.md` cites pasf.org URLs directly as its sources (`pas.md:5-7` model1.php, wechsler.php,
  input.php; `:53` pasfj/waisr.pdf; `:120,288` cases.php; `:138,263` wechsler.htm; `:249` the PASQ;
  `:260` pasfj/approach.pdf; `:311` pasfj/xyz.pdf). In the builder's output these would be
  `model1.php.md`, `wechsler.php.md`, `input.php.md`, `cases.php.md`, `wechsler.htm.md`, `pasfj/waisr.pdf.md`,
  `pasfj/approach.pdf.md`, `pasfj/xyz.pdf.md` and `pasq/pasq.js.md` [inferred from the naming code at `:124-125`].
- `pas.md` does not reference `knowledgebase/` or `pasf_kb.py`, and no code reads the knowledgebase output.
- [docs only] `docs/OBJECTIVE.md:70-72` specifies scraping and indexing model1.php and sibling pages "into a local
  reference corpus for the interpretation engine"; `docs/OBJECTIVE.md:283` lists it as development phase 3.
  The indexing for an interpretation engine is not implemented; the builder produces files and a README table.
- `pas.md:316-319` lists the members' area (NL2001, `/pascalc/`) as not in hand; the builder has no login support.

## B7. Known gaps and edge cases

- `run()` does not check exit status (`pasf_kb.py:14-15`): if `pandoc` or `pdftotext` fail, the body is empty and
  the file is dropped silently by the 40-character rule (`:115`) [inferred]. If a binary is missing entirely,
  `subprocess.run` raises `FileNotFoundError` and the run stops [inferred]; `tesseract` is not installed in this
  environment, so a scanned PDF would stop the run here.
- De-dup winner depends on walk order; directories from `os.walk` are not sorted (`:97`), so which of two
  identical pages is kept can vary by filesystem [inferred]. Within one directory, files are sorted (`:98`):
  in a fixture run, `copy.php.html` was kept and `model1.php.html` (identical body) dropped [run].
- The decomposed-tag check at `:33` relies on `Tag.decomposed` (present in the installed bs4 4.15.0).
- `.txt` files are skipped (`:11`).
- Output is overwritten in place; stale files from an earlier run are not removed [inferred].

### Fixture run [run]

A three-file synthetic mirror (two identical `.php.html` pages with a sidebar and a 5-link nav list, a
`pasq/pasq.js`, a `.css`) produced `README.md`, `copy.php.md` and `pasq/pasq.js.md`, printing
`2 files, 0 KB of text`. The sidebar and nav list were removed; the relative link `wechsler.htm.html` was
rewritten to `https://www.pasf.org/wechsler.htm`; escaped quotes in `pasq.js` were unescaped. No run against
the real site mirror was made.
